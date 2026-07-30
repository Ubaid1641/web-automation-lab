"""
Handler for cookie consent banners.
"""
import logging
from playwright.sync_api import Page, TimeoutError

logger = logging.getLogger(__name__)

def handle_cookies(page: Page) -> bool:
    """
    Checks for a cookie banner and accepts cookies if found.
    
    Args:
        page: The Playwright page object.
        
    Returns:
        True if cookie banner was handled, False otherwise.
    """
    from bot.selectors import Selectors
    
    try:
        # Check if cookie banner is visible with a short timeout
        cookie_banner = page.query_selector(Selectors.COOKIE_BANNER)
        
        if cookie_banner and cookie_banner.is_visible():
            logger.info("Cookie banner detected. Accepting cookies...")
            
            accept_btn = page.query_selector(Selectors.ACCEPT_COOKIES)
            if accept_btn:
                accept_btn.click()
                # Wait for banner to disappear
                try:
                    page.wait_for_selector(Selectors.COOKIE_BANNER, state="hidden", timeout=5000)
                    logger.info("Cookies accepted, banner dismissed.")
                    return True
                except TimeoutError:
                    logger.warning("Cookie banner did not disappear, but accept was clicked.")
                    return True
            else:
                logger.warning("Cookie banner found but accept button missing.")
                return False
        else:
            logger.debug("No cookie banner found.")
            return False
            
    except Exception as e:
        logger.error(f"Error handling cookies: {e}")
        return False
