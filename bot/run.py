import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

from bot.reporting import setup_logging, get_logger, take_screenshot
from bot.selectors import Selectors
from bot.handlers.cookie_handler import handle_cookies
from bot.handlers.popup_handler import dismiss_popups
from bot.handlers.captcha_handler import handle_captcha
from bot.handlers.error_handler import retry_on_server_error

logger = setup_logging()
RUNS_DIR = Path("runs")

async def extract_car_data(page):
    """Extract car details from the detail page."""
    try:
        # Wait for main content to be ready
        await page.wait_for_selector(Selectors.CAR_TITLE, timeout=5000)
        
        # Helper to safely get text
        async def get_text(selector):
            try:
                return await page.locator(selector).inner_text()
            except:
                return "N/A"

        data = {
            "url": page.url,
            "title": await get_text(Selectors.CAR_TITLE),
            "price": await get_text(Selectors.CAR_PRICE),
            "mileage": await get_text(Selectors.CAR_MILEAGE),
            "condition": await get_text(Selectors.CAR_CONDITION),
            "description": await get_text(Selectors.CAR_DESCRIPTION),
        }
        logger.info(f"Extracted data for: {data['title']}")
        return data
    except Exception as e:
        logger.error(f"Failed to extract car data: {e}")
        await take_screenshot(page, "extract_error")
        return None

async def run_async():
    logger.info("=== BOT STARTING ===")
    
    browser = None
    try:
        async with async_playwright() as p:
            logger.info("Launching Chromium (Headful)...")
            # slow_mo helps visualize what's happening and reduces race conditions
            browser = await p.chromium.launch(headless=False, slow_mo=50)
            context = await browser.new_context()
            page = await context.new_page()
            
            base_url = "http://localhost:5000"
            all_cars = []
            page_count = 1
            
            # --- Initial Load ---
            logger.info(f"Navigating to {base_url}")
            await page.goto(base_url, wait_until="domcontentloaded", timeout=15000)
            logger.info("Initial load successful.")
            
            # Handle Cookies immediately
            await handle_cookies(page)
            
            # Check for Captcha immediately
            await handle_captcha(page)
            
            current_list_url = base_url

            while True:
                logger.info(f"--- Processing Page {page_count} ---")
                
                # Dismiss popups before interacting
                await dismiss_popups(page)
                
                # Extract links from current page
                car_links = await page.locator(Selectors.CAR_LINK).all()
                logger.info(f"Found {len(car_links)} cars on this page.")
                
                if not car_links:
                    logger.warning("No car links found. Stopping pagination.")
                    break

                # Visit each car on this page
                for i, link in enumerate(car_links):
                    try:
                        href = await link.get_attribute("href")
                        if not href:
                            continue
                        
                        full_url = href if href.startswith("http") else f"{base_url}{href}"
                        logger.info(f"[{i+1}/{len(car_links)}] Visiting: {full_url}")
                        
                        # Define navigation logic inside loop to capture correct URL
                        async def goto_car():
                            await page.goto(full_url, wait_until="domcontentloaded", timeout=10000)
                        
                        # Navigate with retry
                        await retry_on_server_error(goto_car)
                        
                        # Post-navigation checks
                        await handle_captcha(page)
                        await dismiss_popups(page)
                        
                        # Extract data
                        car_data = await extract_car_data(page)
                        if car_data:
                            all_cars.append(car_data)
                        
                        # Navigate back to listing
                        logger.debug("Returning to list...")
                        async def go_back():
                            await page.goto(current_list_url, wait_until="domcontentloaded", timeout=10000)
                            
                        await retry_on_server_error(go_back)
                        await handle_captcha(page)
                        await dismiss_popups(page)
                        
                    except Exception as e:
                        logger.error(f"Error processing car link: {e}")
                        await take_screenshot(page, "car_link_error")
                        # Try to recover by going back anyway
                        try:
                            await page.goto(current_list_url, wait_until="domcontentloaded")
                        except:
                            logger.critical("Lost connection to list page. Aborting.")
                            return

                # --- Pagination Logic ---
                next_btn = page.locator(Selectors.NEXT_PAGE)
                if await next_btn.is_visible():
                    logger.info("Next page found. Clicking...")
                    
                    async def click_next():
                        await next_btn.click()
                        await page.wait_for_load_state("domcontentloaded")
                    
                    try:
                        await retry_on_server_error(click_next)
                        
                        await handle_captcha(page)
                        await dismiss_popups(page)
                        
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
        output_file = RUNS_DIR / "cars.json"
        try:
            with open(output_file, "w") as f:
                json.dump(all_cars, f, indent=2)
            logger.info(f"=== SUCCESS: Saved {len(all_cars)} cars to {output_file} ===")
        except Exception as e:
            logger.error(f"Failed to save JSON: {e}")
        
        if browser:
            await browser.close()
            logger.info("Browser closed.")

def run():
    try:
        asyncio.run(run_async())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")
    except Exception as e:
        logger.critical(f"Bot crashed: {e}")

if __name__ == "__main__":
    run()