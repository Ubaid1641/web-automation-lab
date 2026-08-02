import logging
from bot.selectors import SELECTORS

def handle_redirect(page):
    try:
        promo_header = page.locator(SELECTORS["promo_header"])
        if promo_header.is_visible(timeout=2000):
            logging.info("Redirected to promo page. Navigating back to target...")
            page.locator(SELECTORS["proceed_link"]).click()
            page.wait_for_load_state("networkidle", timeout=10000)
            return True
    except Exception:
        pass
    return False