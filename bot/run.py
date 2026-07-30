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


def _validate_page_response(page, expected_selector, error_selector=None):
    """Validate page loaded correctly by checking for expected and error selectors."""
    if error_selector:
        if page.locator(error_selector).count() > 0:
            logger.warning(f"Error selector {error_selector} found on page")
    if expected_selector:
        if page.locator(expected_selector).count() == 0:
            logger.warning(f"Expected selector {expected_selector} not found on page")


def go_back_to_listings(page, base_url):
    """
    Go back to listings page, handle popups before clicking.
    
    Args:
        page: Playwright page object
        base_url: Base URL to navigate back to if needed
    """
    # Dismiss any popups before clicking
    dismiss_popups(page)
    
    def navigate_back():
        """Navigate back action wrapped for retry."""
        page.wait_for_selector(BACK_TO_LISTINGS, timeout=10000)
        page.click(BACK_TO_LISTINGS)
        page.wait_for_load_state("domcontentloaded")
    
    # Wrap navigation in retry logic with target URL for recovery
    retry_on_server_error(page, navigate_back, target_url=base_url)
    
    # Validate we're back on the listings page
    _validate_page_response(page, CAR_LIST)
    
    # Check for captcha after navigation
    handle_captcha(page)
    
    # Wait for car list to be present
    page.wait_for_selector(CAR_LIST, timeout=10000)


def run_bot():
    """Main bot execution with resilience handlers."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # Navigate to the sandbox site
        base_url = "http://localhost:5000"
        
        # Initial page load wrapped in retry logic
        def initial_navigation():
            """Initial navigation to base URL."""
            page.goto(base_url, wait_until="domcontentloaded")
        
        retry_on_server_error(page, initial_navigation, target_url=base_url)
        
        # Handle cookies immediately after initial load
        handle_cookies(page)
        
        # Check for captcha after navigation
        handle_captcha(page)
        
        # Dismiss any popups that may have appeared
        dismiss_popups(page)
        
        # Example: Click on car links with popup dismissal before each action
        car_links = page.locator(CAR_LINK)
        if car_links.count() > 0:
            # Dismiss popups before clicking
            dismiss_popups(page)
            
            # Click first car link wrapped in retry logic
            def click_first_car():
                """Click first car link action."""
                car_links.first.click()
                page.wait_for_load_state("domcontentloaded")
            
            retry_on_server_error(page, click_first_car, target_url=base_url)
            
            # Check for captcha after navigation to detail page
            handle_captcha(page)
            
            # Dismiss any popups on detail page
            dismiss_popups(page)
            
            # Go back to listings
            go_back_to_listings(page, base_url)
        
        logger.info("Bot execution completed successfully")
        browser.close()


if __name__ == "__main__":
    run_bot()
