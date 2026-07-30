from bot.selectors import Selectors
from bot.reporting import get_logger

logger = get_logger()

async def dismiss_popups(page):
    try:
        locator = page.locator(Selectors.NEWSLETTER_POPUP)
        if await locator.is_visible(timeout=2000):
            logger.info("Newsletter popup found. Closing...")
            await locator.locator(Selectors.CLOSE_POPUP).click()
            await locator.wait_for(state="hidden", timeout=5000)
            logger.info("Popup closed.")
        else:
            logger.debug("No newsletter popup detected.")
    except Exception as e:
        logger.warning(f"Popup handler issue (non-fatal): {e}")