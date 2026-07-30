"""
Main Entry Point for the Resilient Web Automation Bot.
Uses Playwright SYNC API only. No async/await. No time.sleep().
"""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

from bot.reporting import setup_logging, get_logger, take_screenshot, log_summary
from bot.selectors import CAR_LIST, NEXT_PAGE, CAR_LINK
from bot.handlers.cookie_handler import handle_cookies
from bot.handlers.popup_handler import dismiss_popups
from bot.handlers.captcha_handler import handle_captcha
from bot.handlers.error_handler import retry_on_server_error

# Initialize logging
logger = setup_logging()


def extract_car_data(page):
    """Extract data from the current car detail page."""
    try:
        # Wait for title to be present
        page.wait_for_selector("h1#car-title", timeout=5000)
        
        # Helper to safely get text from selector
        def get_text(selector):
            el = page.query_selector(selector)
            return el.inner_text().strip() if el else "N/A"
        
        data = {
            "url": page.url,
            "title": get_text("h1#car-title"),
            "price": get_text("p#car-price"),
            "mileage": get_text("p#car-mileage"),
            "condition": get_text("p#car-condition"),
            "description": get_text("p#car-description"),
            "status": "scraped"
        }
        
        logger.info(f"Extracted data for: {data['title']}")
        return data
        
    except Exception as e:
        logger.error(f"Failed to extract car data: {e}")
        take_screenshot(page, "extract_error")
        return None


def run_bot():
    """Main execution flow using Playwright sync API."""
    logger.info("=" * 50)
    logger.info("Starting Resilient Web Automation Bot")
    logger.info("=" * 50)
    
    runs_dir = Path("runs")
    runs_dir.mkdir(exist_ok=True)
    all_cars = []
    
    with sync_playwright() as p:
        # Launch browser (headless=False for visibility/debugging)
        browser = p.chromium.launch(headless=False, slow_mo=50)
        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()
        
        base_url = "http://localhost:5000"
        current_list_url = base_url
        
        try:
            # === Initial Navigation ===
            logger.info(f"Navigating to {base_url}")
            
            def _initial_load():
                page.goto(base_url, wait_until="domcontentloaded", timeout=30000)
                handle_cookies(page)
                if handle_captcha(page):
                    logger.info("Initial captcha gate cleared")
                    handle_cookies(page)
                    dismiss_popups(page)
                dismiss_popups(page)
                return True

            retry_on_server_error(_initial_load, page)
            
            # === Main Scraping Loop (Pagination) ===
            page_count = 1
            max_pages = 10
            
            while page_count <= max_pages:
                logger.info(f"--- Processing Page {page_count} ---")
                
                # Wait for car list container
                try:
                    page.wait_for_selector(CAR_LIST, timeout=10000)
                except PlaywrightTimeout:
                    logger.error(f"Car list container not found on page {page_count}")
                    take_screenshot(page, f"page_{page_count}_no_cars")
                    break
                
                # Dismiss any popups
                dismiss_popups(page)
                
                # Get all car cards, then find links inside them
                car_cards = page.locator(CAR_CARD).all()
                logger.info(f"Found {len(car_cards)} car cards on this page.")
                
                if not car_cards:
                    logger.warning("No car cards found. Stopping pagination.")
                    break
                
                # Visit each car
                for i, card in enumerate(car_cards):
                    try:
                        link = card.locator("a.car-link").first
                        href = link.get_attribute("href")
                        if not href:
                            continue
                        
                        full_url = href if href.startswith("http") else f"{base_url}{href}"
                        logger.info(f"[{i+1}/{len(car_cards)}] Visiting: {full_url}")
                        
                        # Navigate with retry logic
                        def goto_car():
                            page.goto(full_url, wait_until="domcontentloaded", timeout=15000)
                        
                        retry_on_server_error(goto_car, page)
                        
                        # Post-navigation checks
                        handle_captcha(page)
                        dismiss_popups(page)
                        
                        # Extract data
                        car_data = extract_car_data(page)
                        if car_data:
                            all_cars.append(car_data)
                        
                        # Navigate back to listing
                        logger.debug("Returning to list...")
                        
                        def go_back():
                            page.goto(current_list_url, wait_until="domcontentloaded", timeout=15000)
                        
                        retry_on_server_error(go_back, page)
                        handle_captcha(page)
                        dismiss_popups(page)
                        
                    except Exception as e:
                        logger.error(f"Error processing car link: {e}")
                        take_screenshot(page, "car_link_error")
                        # Try to recover
                        try:
                            page.goto(current_list_url, wait_until="domcontentloaded", timeout=10000)
                        except:
                            logger.critical("Lost connection to list page. Aborting.")
                            return

                # === Pagination Logic ===
                next_btn = page.locator(NEXT_PAGE)
                
                if next_btn.is_visible():
                    logger.info("Next page found. Clicking...")
                    
                    def click_next():
                        next_btn.click()
                        page.wait_for_load_state("domcontentloaded")
                    
                    try:
                        retry_on_server_error(click_next, page)
                        handle_captcha(page)
                        dismiss_popups(page)
                        current_list_url = page.url
                        page_count += 1
                    except Exception as e:
                        logger.error(f"Failed to click next page: {e}")
                        break
                else:
                    logger.info("No more pages.")
                    break

        except Exception as e:
            logger.critical(f"Critical error in main loop: {e}", exc_info=True)
        
        finally:
            # Save results
            output_file = runs_dir / "cars.json"
            try:
                with open(output_file, "w") as f:
                    json.dump(all_cars, f, indent=2)
                logger.info(f"=== SUCCESS: Saved {len(all_cars)} cars to {output_file} ===")
                log_summary(total_cars=len(all_cars), status="SUCCESS")
            except Exception as e:
                logger.error(f"Failed to save JSON: {e}")
            
            browser.close()
            logger.info("Browser closed.")


if __name__ == "__main__":
    run_bot()
