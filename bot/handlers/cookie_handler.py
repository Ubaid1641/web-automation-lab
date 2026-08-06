import logging

from bot import reporting
from bot.selectors import SELECTORS


def handle_cookie_banner(page):
    banner = page.locator(SELECTORS["cookie_banner"])
    if banner.count() == 0 or not banner.is_visible():
        return False

    reporting.disruption("cookie_banner", "Cookie consent banner overlaying the page", url=page.url)
    try:
        banner.locator(SELECTORS["accept_cookies_btn"]).click(timeout=3000)
        banner.wait_for(state="hidden", timeout=4000)
        reporting.event("RECOVERY", "Cookie banner accepted and gone")
        return True
    except Exception:
        # The sandbox banner has no memory — it returns on every page load.
        # If it is still there we just continue; it is re-checked on every page.
        logging.warning("Cookie banner still visible after accept; continuing")
        return False