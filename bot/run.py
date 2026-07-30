import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from page_selectors import CAR_LINK, BACK_TO_LISTINGS, CAR_LIST
from reporting import logger, take_screenshot
from handlers.popup_handler import dismiss_popups
from handlers.cookie_handler import handle_cookies
from handlers.captcha_handler import handle_captcha
from handlers.error_handler import retry_on_server_error


def _validate_page_response(page, expected_selector, error_selector):
    """Validate page loaded correctly."""
    if error_selector:
        if page.locator(error_selector).count() > 0:
            logger.warning(f"Error selector {error_selector} found on page")


def go_back_to_listings(page):
    """Go back to listings page, handle popups."""
    dismiss_popups(page)
    
    def navigate_back():
        page.wait_for_selector(BACK_TO_LISTINGS)
        page.click(BACK_TO_LISTINGS)
        page.wait_for_load_state("domcontentloaded")
    
    retry_on_server_error(page, navigate_back)
    
    _validate_page_response(page, None, CAR_LIST)
    handle_captcha(page)
    page.wait_for_selector(CAR_LIST)


def run_bot():
    """Main bot execution."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # Navigate to the sandbox site
        base_url = "http://localhost:5000"
        
        # Initial page load with cookie handling
        def initial_navigation():
            page.goto(base_url)
            page.wait_for_load_state("networkidle")
        
        retry_on_server_error(page, initial_navigation)
        
        # Handle cookies immediately after initial load
        handle_cookies(page)
        
        # Check for captcha after navigation
        handle_captcha(page)
        
        # Example: Click on car links with popup dismissal before each action
        car_links = page.locator(CAR_LINK)
        if car_links.count() > 0:
            dismiss_popups(page)
            car_links.first.click()
            
            # Check for captcha after navigation
            handle_captcha(page)
            
            # Go back to listings
            go_back_to_listings(page)
        
        browser.close()


if __name__ == "__main__":
    run_bot()
