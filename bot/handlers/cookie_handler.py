import logging
from bot.selectors import SELECTORS

def handle_cookie_banner(page):
    try:
        banner = page.locator(SELECTORS["cookie_banner"])
        if banner.is_visible(timeout=2000):
            logging.info("Cookie banner detected. Accepting...")
            banner.locator(SELECTORS["accept_cookies_btn"]).click()
            banner.wait_for(state="hidden", timeout=5000)
            logging.info("Cookie banner dismissed.")
            return True
    except Exception:
        pass # Banner not present
    return False