import logging
from bot.selectors import SELECTORS

def handle_blocked_clicks(page):
    """Handle sticky ad that blocks clicks."""
    try:
        sticky_ad = page.locator(SELECTORS["sticky_ad"])
        if sticky_ad.is_visible(timeout=1000):
            logging.info("Sticky ad detected blocking clicks. Attempting to close...")
            
            # Try clicking the close button first
            close_btn = page.locator("#close-sticky-ad")
            if close_btn.is_visible(timeout=1000):
                close_btn.click()
                page.wait_for_timeout(500)
                
                # Verify it's gone
                if not sticky_ad.is_visible(timeout=1000):
                    logging.info("Sticky ad closed via button.")
                    return True
            
            # If close button doesn't work or isn't there, remove via JS
            logging.info("Removing sticky ad via JavaScript...")
            page.evaluate("document.getElementById('sticky-ad').remove()")
            return True
    except Exception as e:
        logging.debug(f"No sticky ad found or error handling it: {e}")
    return False