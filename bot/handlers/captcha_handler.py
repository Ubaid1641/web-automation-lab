import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from page_selectors import CAPTCHA_CHECK, CAPTCHA_SUBMIT
from reporting import logger


def handle_captcha(page):
    """Handle simulated captcha if present."""
    current_url = page.url
    on_captcha_page = "/captcha" in current_url
    captcha_visible = False

    try:
        if page.locator(CAPTCHA_CHECK).count() > 0:
            captcha_visible = page.locator(CAPTCHA_CHECK).is_visible()
    except Exception:
        pass

    if on_captcha_page or captcha_visible:
        logger.info("Captcha detected, solving it")
        try:
            # Click the checkbox
            checkbox = page.locator(CAPTCHA_CHECK)
            checkbox.wait_for(state="visible", timeout=5000)
            checkbox.click()
            logger.info("Captcha checkbox clicked")

            # Submit the captcha and wait for navigation
            submit_btn = page.locator(CAPTCHA_SUBMIT)
            with page.expect_navigation(timeout=10000):
                submit_btn.click()
            logger.info("Captcha submitted and redirected back successfully")
        except Exception as e:
            logger.error(f"Failed to solve captcha: {e}")
            raise
