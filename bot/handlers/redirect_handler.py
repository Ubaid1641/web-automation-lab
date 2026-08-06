import logging

from playwright.sync_api import TimeoutError as PlaywrightTimeout

from bot import reporting
from bot.selectors import SELECTORS


def handle_redirect(page):
    """Detect the promo interstitial and click through to the real target."""
    header = page.locator(SELECTORS["promo_header"])
    if header.count() == 0 or not header.is_visible():
        return False

    reporting.disruption("redirect", "Landed on promo page instead of target", url=page.url)
    try:
        page.locator(SELECTORS["proceed_link"]).click(timeout=4000)
        # Verify by URL, not by hope (and never wait on networkidle — it can hang).
        page.wait_for_url(lambda url: "/promo" not in url, timeout=8000)
        page.wait_for_load_state("domcontentloaded", timeout=8000)
        reporting.event("RECOVERY", f"Left promo page, now at {page.url}")
        return True
    except PlaywrightTimeout:
        reporting.screenshot(page, "redirect_stuck")
        logging.warning("Could not leave promo page by clicking; caller will re-navigate")
        return False