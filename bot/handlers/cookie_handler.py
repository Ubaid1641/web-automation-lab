import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from page_selectors import COOKIE_BANNER, ACCEPT_COOKIES
from reporting import logger


def handle_cookies(page):
    """Accept cookie banner if visible and wait for it to disappear."""
    try:
        banner = page.locator(COOKIE_BANNER)
        if banner.is_visible():
            logger.info("Cookie banner detected, accepting cookies")
            page.locator(ACCEPT_COOKIES).click()
            banner.wait_for(state="hidden", timeout=5000)
            logger.info("Cookie banner accepted and dismissed")
    except Exception as e:
        logger.warning(f"Error while handling cookie banner: {e}")
