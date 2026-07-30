"""
Handler for newsletter and other popups.
"""
import logging
from playwright.sync_api import Page

logger = logging.getLogger(__name__)

def dismiss_popups(page: Page) -> bool:
    """
    Checks if a newsletter popup is visible and dismisses it.
    
    Args:
        page: The Playwright page object.
        
    Returns:
        True if a popup was dismissed, False otherwise.
    """
    from bot.selectors import Selectors
    
    try:
        # Check if popup is visible
        popup = page.query_selector(Selectors.NEWSLETTER_POPUP)
        
        if popup and popup.is_visible():
            logger.info("Newsletter popup detected. Dismissing...")
            
            close_btn = page.query_selector(Selectors.CLOSE_POPUP)
            if close_btn:
                close_btn.click()
                logger.info("Popup dismissed.")
                return True
            else:
                logger.warning("Popup found but close button missing.")
                return False
        else:
            logger.debug("No popup found.")
            return False
            
    except Exception as e:
        logger.error(f"Error dismissing popup: {e}")
        return False
