from bot.selectors import Selectors
from bot.reporting import get_logger

logger = get_logger()

async def handle_cookies(page):
    try:
        locator = page.locator(Selectors.COOKIE_BANNER)
        if await locator.is_visible(timeout=2000):
            logger.info("Cookie banner found. Accepting...")
            await locator.locator(Selectors.ACCEPT_COOKIES).click()
            await locator.wait_for(state="hidden", timeout=5000)
            logger.info("Cookies accepted.")
        else:
            logger.debug("No cookie banner detected.")
    except Exception as e:
        logger.warning(f"Cookie handler issue (non-fatal): {e}")