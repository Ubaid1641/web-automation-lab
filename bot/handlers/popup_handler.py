import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from page_selectors import NEWSLETTER_POPUP, CLOSE_POPUP
from reporting import logger


def dismiss_popups(page):
    """Check for newsletter popup and close it if visible."""
    try:
        popup = page.locator(NEWSLETTER_POPUP)
        if popup.is_visible():
            logger.info("Newsletter popup detected, closing it")
            page.locator(CLOSE_POPUP).click()
            popup.wait_for(state="hidden", timeout=5000)
            logger.info("Newsletter popup closed successfully")
    except Exception as e:
        logger.warning(f"Error while trying to dismiss popups: {e}")

