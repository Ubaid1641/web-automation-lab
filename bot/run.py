"""
Main entry point for the Resilient Web Automation Bot.
Orchestrates the workflow: navigate, handle disruptions, scrape data.
"""
import json
import logging
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Import local modules
from bot.reporting import setup_logging, log_action, take_screenshot
from bot.selectors import Selectors
from bot.handlers.cookie_handler import handle_cookies
from bot.handlers.popup_handler import dismiss_popups
from bot.handlers.captcha_handler import handle_captcha
from bot.handlers.error_handler import retry_on_server_error, check_page_health

# Configuration
BASE_URL = "http://localhost:5000"
OUTPUT_DIR = Path("runs")
OUTPUT_FILE = OUTPUT_DIR / "cars.json"


def main():
    """Main execution function for the resilient web automation bot."""
    
    # 1. Setup logging
    setup_logging()
    log_action("=" * 50)
    log_action("BOT STARTED")
    log_action("=" * 50)

    # Ensure output directory exists
    OUTPUT_DIR.mkdir(exist_ok=True)

    # Metrics for summary
    metrics = {
        "total_items_processed": 0,
        "disruptions_encountered": 0,
        "total_retries": 0,
        "success": True,
        "errors": []
    }

    all_cars = []
    browser = None

    try:
        with sync_playwright() as p:
            # 2. Initialize Playwright
            log_action("Launching Chromium browser...")
            browser = p.chromium.launch(
                headless=False,  # Visible for debugging
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                    "--no-sandbox"
                ]
            )
            
            context = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
            page = context.new_page()

            # 3. Navigate to site
            log_action(f"Navigating to {BASE_URL}")
            try:
                page.goto(BASE_URL, wait_until="networkidle", timeout=30000)
                take_screenshot(page, "00_initial_load")
            except Exception as e:
                log_action(f"CRITICAL: Initial navigation failed: {e}")
                metrics["success"] = False
                metrics["errors"].append(str(e))
                return

            # 4. Handle cookies immediately after load
            log_action("Checking for cookie banner...")
            if handle_cookies(page):
                log_action("Cookie banner handled.")
                metrics["disruptions_encountered"] += 1
                take_screenshot(page, "01_cookies_handled")
            else:
                log_action("No cookie banner found.")

            # 5. Collect all car URLs through pagination
            log_action("Starting URL collection phase...")
            car_urls = collect_all_car_urls(page, metrics)
            log_action(f"Collected {len(car_urls)} unique car URLs.")
            take_screenshot(page, "02_urls_collected")

            if not car_urls:
                log_action("WARNING: No car URLs found. Exiting.")
                metrics["success"] = False
            else:
                # 6. Visit each car detail page and extract data
                log_action("Starting detail page extraction phase...")
                all_cars = extract_car_details(page, car_urls, metrics)

            # 7. Save results
            log_action(f"Saving results to {OUTPUT_FILE}...")
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(all_cars, f, indent=4)
            log_action("Results saved successfully.")

            # 8. Print run summary
            print_summary(metrics, len(all_cars))

    except Exception as e:
        log_action(f"FATAL ERROR in main execution: {e}")
        metrics["success"] = False
        metrics["errors"].append(str(e))
        if browser:
            try:
                take_screenshot(page, "fatal_error")
            except:
                pass
    finally:
        log_action("Closing browser...")
        if browser:
            browser.close()
        log_action("Bot execution finished.")


def collect_all_car_urls(page, metrics):
    """
    Navigates through pagination, collects all car detail URLs.
    Handles popups and server errors during navigation.
    """
    urls = set()
    current_page = 1
    
    while True:
        log_action(f"Processing listing page {current_page}")
        
        # Dismiss popups before interacting
        if dismiss_popups(page):
            log_action("Popup dismissed on listing page.")
            metrics["disruptions_encountered"] += 1

        # Wait for car links to appear
        try:
            page.wait_for_selector(Selectors.CAR_LINK, timeout=10000)
        except PlaywrightTimeout:
            log_action(f"No car links found on page {current_page}. Stopping pagination.")
            break

        # Extract URLs from current page
        links = page.query_selector_all(Selectors.CAR_LINK)
        log_action(f"Found {len(links)} cars on page {current_page}")
        
        for link in links:
            href = link.get_attribute("href")
            if href:
                full_url = href if href.startswith("http") else f"{BASE_URL}{href}"
                urls.add(full_url)
                metrics["total_items_processed"] += 1

        # Check for 'Next' button
        next_btn = page.query_selector(Selectors.NEXT_BUTTON)
        
        if next_btn and next_btn.is_visible():
            log_action("Navigating to next page...")
            
            def click_next():
                next_btn.click()
                page.wait_for_load_state("networkidle")
                # Check for captcha immediately after nav
                if handle_captcha(page):
                    metrics["disruptions_encountered"] += 1
            
            try:
                click_next()
                current_page += 1
                take_screenshot(page, f"page_{current_page}_loaded")
            except Exception as e:
                log_action(f"Error clicking next: {e}. Retrying once...")
                try:
                    page.reload(wait_until="networkidle")
                    if handle_captcha(page):
                        metrics["disruptions_encountered"] += 1
                    click_next()
                    current_page += 1
                except:
                    log_action("Failed to advance pagination after retry.")
                    break
        else:
            log_action("No 'Next' button found. Pagination complete.")
            break
            
    return list(urls)


def extract_car_details(page, urls, metrics):
    """
    Iterates through URLs, extracts data, handles disruptions per page.
    """
    extracted_data = []
    
    for index, url in enumerate(urls):
        log_action(f"[{index+1}/{len(urls)}] Visiting: {url}")
        
        car_data = None
        max_retries = 3
        attempt = 0
        success = False
        
        while attempt < max_retries:
            try:
                # Navigate to detail page
                page.goto(url, wait_until="domcontentloaded", timeout=15000)
                
                # Check for Captcha immediately after navigation
                if handle_captcha(page):
                    metrics["disruptions_encountered"] += 1
                    log_action("Captcha handled during detail visit.")
                
                # Dismiss Popups before any action
                if dismiss_popups(page):
                    metrics["disruptions_encountered"] += 1
                    log_action("Popup dismissed during detail visit.")

                # Wait for detail container to ensure page is ready
                try:
                    page.wait_for_selector(Selectors.CAR_DETAIL_CONTAINER, timeout=10000)
                except PlaywrightTimeout:
                    # Fallback: try waiting for price element
                    page.wait_for_selector(Selectors.PRICE, timeout=5000)

                # Extract Data
                car_data = {
                    "url": url,
                    "make": safe_get_text(page, Selectors.MAKE),
                    "model": safe_get_text(page, Selectors.MODEL),
                    "year": safe_get_text(page, Selectors.YEAR),
                    "price": safe_get_text(page, Selectors.PRICE),
                    "mileage": safe_get_text(page, Selectors.MILEAGE),
                    "description": safe_get_text(page, Selectors.DESCRIPTION),
                    "scraped_at": datetime.now().isoformat()
                }
                
                log_action(f"Extracted: {car_data['make']} {car_data['model']} ({car_data['year']})")
                take_screenshot(page, f"detail_{index+1}")
                success = True
                break  # Exit retry loop on success
                
            except Exception as e:
                attempt += 1
                metrics["total_retries"] += 1
                log_action(f"Attempt {attempt} failed for {url}: {e}")
                
                if attempt < max_retries:
                    delay = 2 ** attempt  # 2, 4, 8 seconds
                    log_action(f"Waiting {delay}s and reloading page...")
                    page.wait_for_timeout(delay * 1000)
                    page.reload(wait_until="domcontentloaded")
                    if handle_captcha(page):
                        metrics["disruptions_encountered"] += 1
                else:
                    log_action(f"Max retries reached for {url}. Skipping.")
                    metrics["errors"].append(f"Failed to scrape {url}")
                    take_screenshot(page, f"fail_detail_{index+1}")
        
        if success and car_data:
            extracted_data.append(car_data)
                
    return extracted_data


def safe_get_text(page, selector):
    """Helper to safely get text without crashing if selector missing."""
    try:
        el = page.query_selector(selector)
        if el:
            return el.inner_text().strip()
        return None
    except:
        return None


def print_summary(metrics, items_saved):
    """Prints the final run summary."""
    print("\n" + "=" * 50)
    print("RUN SUMMARY")
    print("=" * 50)
    print(f"Total Items Processed (Discovered): {metrics['total_items_processed']}")
    print(f"Total Items Successfully Saved:   {items_saved}")
    print(f"Disruptions Encountered:          {metrics['disruptions_encountered']}")
    print(f"Total Retries Performed:          {metrics['total_retries']}")
    print(f"Status:                           {'SUCCESS' if metrics['success'] and items_saved > 0 else 'FAILED/PARTIAL'}")
    if metrics['errors']:
        print("Errors Logged:")
        for err in metrics['errors'][:5]:
            print(f"  - {err}")
    print("=" * 50)
    log_action("Summary printed.")


if __name__ == "__main__":
    main()
