"""Handler for cookie consent banner."""

from bot.reporting import get_logger

logger = get_logger()


async def handle_cookies(page):
    """
    Check if the cookie banner is visible and accept cookies.
    Should be called immediately after the initial page load.
    """
    try:
        cookie_banner = page.locator("#cookie-banner")
        if await cookie_banner.is_visible():
            logger.info("Cookie banner detected, accepting cookies...")
            accept_button = page.locator("#accept-cookies")
            await accept_button.click()
            # Wait for the banner to disappear
            await cookie_banner.wait_for(state="hidden", timeout=5000)
            logger.info("Cookies accepted.")
    except Exception as e:
        logger.debug(f"No cookie banner or error occurred: {e}")
