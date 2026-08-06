import logging

from bot import reporting
from bot.selectors import SELECTORS


def handle_popup(page):
    """Dismiss the newsletter popup if (and only if) it is actually present.

    count()/is_visible() are instant — no 1-second polling — so calling this
    on every page is cheap. And 'no popup present' is NOT logged as a failure.
    """
    overlay = page.locator(SELECTORS["popup_overlay"])
    if overlay.count() == 0 or not overlay.is_visible():
        return False

    reporting.disruption("random_popup", "Newsletter popup is blocking the page", url=page.url)

    for attempt in range(1, 4):
        try:
            overlay.locator(SELECTORS["close_popup_btn"]).click(timeout=3000)
            overlay.wait_for(state="hidden", timeout=3000)
            reporting.event("RECOVERY", f"Popup dismissed (attempt {attempt})")
            return True
        except Exception:
            logging.warning(f"Popup close attempt {attempt} did not work")

    try:  # last resort: remove it from the DOM ourselves
        page.evaluate("document.getElementById('newsletter-popup-overlay')?.remove()")
        reporting.event("RECOVERY", "Popup removed via JavaScript fallback")
        return True
    except Exception as exc:
        reporting.screenshot(page, "popup_stuck")
        logging.error(f"Popup could not be dismissed: {exc}")
        return False