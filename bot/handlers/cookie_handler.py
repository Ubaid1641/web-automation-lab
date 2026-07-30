"""Cookie banner handler for the resilient web automation bot.
Handles the fixed cookie banner at bottom of page.
Uses explicit waits, no time.sleep().
"""
from bot.selectors import COOKIE_BANNER, ACCEPT_COOKIES
from bot.reporting import get_logger

logger = get_logger()


def handle_cookies(page):
    """
    Detect and accept cookie banners on page load.
    Banner structure:
      <div id="cookie-banner">
        <p>Cookie banner text here</p>
        <button id="accept-cookies">Accept</button>
      </div>
    
    Uses explicit waits, no time.sleep().
    """
    try:
        # Check if cookie banner is visible
        cookie_banner = page.locator(COOKIE_BANNER)
        
        if cookie_banner.is_visible(timeout=1000):
            logger.info("Cookie banner detected. Accepting...")
            
            # Click accept button
            accept_btn = page.locator(ACCEPT_COOKIES)
            accept_btn.click()
            
            # Wait for banner to disappear
            cookie_banner.wait_for(state="hidden", timeout=5000)
            logger.info("Cookie banner accepted and dismissed.")
            return True
        else:
            logger.debug("No cookie banner detected.")
            return False
            
    except Exception as e:
        logger.warning(f"Cookie handler encountered issue (non-fatal): {e}")
        return False
