import logging
from bot.selectors import SELECTORS

def handle_popup(page):
    """Handle newsletter popup. Called multiple times per workflow."""
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            overlay = page.locator(SELECTORS["popup_overlay"])
            if overlay.is_visible(timeout=1000):
                logging.info(f"Newsletter popup detected (attempt {attempt + 1}). Closing...")
                overlay.locator(SELECTORS["close_popup_btn"]).click()
                # Wait briefly for it to disappear
                page.wait_for_timeout(500)
                
                # Verify it's gone
                if not overlay.is_visible(timeout=1000):
                    logging.info("Popup successfully dismissed.")
                    return True
                else:
                    logging.warning("Popup still visible after close attempt.")
        except Exception as e:
            logging.debug(f"Popup check attempt {attempt + 1} failed: {e}")
            continue
    
    logging.warning("Popup could not be dismissed after multiple attempts.")
    return False