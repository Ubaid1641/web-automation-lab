import logging

from bot import reporting
from bot.selectors import SELECTORS


def handle_blocked_clicks(page):
    """Remove the sticky ad that intercepts clicks (scenario 8).

    Returns True only when an ad was actually present — callers use this
    return value as the *detection* signal for an intercepted click.
    """
    ad = page.locator(SELECTORS["sticky_ad"])
    if ad.count() == 0 or not ad.is_visible():
        return False

    reporting.disruption("blocked_clicks", "Sticky ad overlaying clickable elements", url=page.url)

    try:
        close_btn = page.locator(SELECTORS["close_sticky_ad"])
        if close_btn.count() > 0 and close_btn.is_visible():
            close_btn.click(timeout=2000)
            ad.wait_for(state="hidden", timeout=3000)
            reporting.event("RECOVERY", "Sticky ad closed via its own button")
            return True
    except Exception:
        pass  # fall through to the JS hammer

    try:
        page.evaluate("document.getElementById('sticky-ad')?.remove()")
        reporting.event("RECOVERY", "Sticky ad removed via JavaScript fallback")
        return True
    except Exception as exc:
        reporting.screenshot(page, "sticky_ad_stuck")
        logging.error(f"Could not remove sticky ad: {exc}")
        return False