"""
Handler for CAPTCHA challenges.
"""
import logging
from playwright.sync_api import Page, TimeoutError

logger = logging.getLogger(__name__)

def handle_captcha(page: Page) -> bool:
    """
    Checks if a captcha is present (via URL or element) and attempts to solve it.
    
    Args:
        page: The Playwright page object.
        
    Returns:
        True if captcha was handled, False otherwise.
    """
    from bot.selectors import Selectors
    
    try:
        # Check if URL contains captcha indicator
        if "/captcha" in page.url.lower():
            logger.info("Captcha detected in URL. Attempting to solve...")
            return _solve_captcha(page)
        
        # Check if captcha element is visible
        captcha_element = page.query_selector(Selectors.CAPTCHA_CONTAINER)
        if captcha_element and captcha_element.is_visible():
            logger.info("Captcha element detected. Attempting to solve...")
            return _solve_captcha(page)
        
        logger.debug("No captcha detected.")
        return False
        
    except Exception as e:
        logger.error(f"Error handling captcha: {e}")
        return False


def _solve_captcha(page: Page) -> bool:
    """
    Internal function to perform the captcha solving steps.
    """
    from bot.selectors import Selectors
    
    try:
        # Click the checkbox
        checkbox = page.query_selector(Selectors.CAPTCHA_CHECKBOX)
        if checkbox:
            checkbox.click()
            logger.info("Captcha checkbox clicked.")
        else:
            logger.warning("Captcha checkbox not found.")
            return False
        
        # Wait a moment for any verification to complete
        page.wait_for_timeout(1000)
        
        # Click submit
        submit_btn = page.query_selector(Selectors.CAPTCHA_SUBMIT)
        if submit_btn:
            submit_btn.click()
            logger.info("Captcha submitted.")
            
            # Wait for redirect back (wait for captcha element to disappear)
            try:
                page.wait_for_selector(Selectors.CAPTCHA_CONTAINER, state="hidden", timeout=10000)
                logger.info("Captcha solved successfully, redirected.")
                return True
            except TimeoutError:
                logger.warning("Captcha submit clicked but no redirect detected yet.")
                return True
        else:
            logger.warning("Captcha submit button not found.")
            return False
            
    except Exception as e:
        logger.error(f"Error solving captcha: {e}")
        return False
