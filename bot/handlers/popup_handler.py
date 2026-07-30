"""Handler for dismissing popups like the newsletter modal."""

from bot.reporting import get_logger

logger = get_logger()


async def dismiss_popups(page):
    """
    Check if the newsletter popup is visible and dismiss it.
    Should be called before every major action.
    """
    try:
        # Check if the popup overlay is visible
        popup = page.locator("#newsletter-popup")
        if await popup.is_visible():
            logger.info("Newsletter popup detected, dismissing...")
            close_button = page.locator("#close-popup")
            await close_button.click()
            # Wait for the popup to disappear
            await popup.wait_for(state="hidden", timeout=5000)
            logger.info("Newsletter popup dismissed.")
    except Exception as e:
        # If popup isn't there or timeout, just continue
        logger.debug(f"No popup to dismiss or error occurred: {e}")
