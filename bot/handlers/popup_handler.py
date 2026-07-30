"""Popup handler for the resilient web automation bot.
Handles newsletter popup that appears over an overlay.
Uses explicit waits, no time.sleep().
"""
from bot.selectors import NEWSLETTER_POPUP, CLOSE_POPUP, POPUP_OVERLAY
from bot.reporting import get_logger

logger = get_logger()


def dismiss_popups(page):
    """
    Detect and dismiss newsletter/modals before interactions.
    The popup has structure:
      <div id="newsletter-popup-overlay">
        <div id="newsletter-popup">
          <button id="close-popup">Close</button>
        </div>
      </div>
    
    Uses explicit waits, no time.sleep().
    """
    try:
        # Check if popup overlay is visible (the outer container)
        overlay = page.locator("#newsletter-popup-overlay")
        
        if not overlay.is_visible(timeout=2000):
            logger.debug("No popup detected.")
            return False
        
        logger.info("Popup detected. Attempting to dismiss...")
        
        # Try to find close button inside the popup
        close_btn = page.locator(CLOSE_POPUP)
        
        if close_btn.is_visible(timeout=1000):
            logger.info("Close button found. Clicking...")
            close_btn.click()
        else:
            # Fallback: click the overlay to dismiss
            logger.info("Close button not found. Clicking overlay...")
            overlay.click()
        
        # Wait for popup/overlay to disappear
        overlay.wait_for(state="hidden", timeout=5000)
        logger.info("Popup dismissed successfully.")
        return True
            
    except Exception as e:
        logger.warning(f"Popup handler encountered issue (non-fatal): {e}")
        return False
