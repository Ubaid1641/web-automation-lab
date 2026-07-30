"""Handler for retrying actions on server errors."""

import asyncio
from playwright.async_api import Error as PlaywrightError
from bot.reporting import get_logger, take_screenshot

logger = get_logger()


async def retry_on_server_error(func, *args, **kwargs):
    """
    Wrap navigation actions with retry logic.
    If a Playwright Error or timeout occurs, log the error, take a screenshot,
    wait with exponential backoff (2s, 4s, 8s), and retry up to 3 times.
    """
    max_retries = 3
    base_delay = 2  # seconds
    
    for attempt in range(1, max_retries + 1):
        try:
            return await func(*args, **kwargs)
        except (PlaywrightError, asyncio.TimeoutError) as e:
            logger.error(f"Attempt {attempt} failed: {e}")
            
            # Take a screenshot for debugging
            screenshot_name = f"error_attempt_{attempt}"
            if len(args) > 0 and hasattr(args[0], 'screenshot'):
                # First arg is likely the page object
                page = args[0]
                take_screenshot(page, screenshot_name)
            
            if attempt < max_retries:
                delay = base_delay * (2 ** (attempt - 1))  # Exponential backoff: 2, 4, 8
                logger.warning(f"Retrying in {delay} seconds...")
                await asyncio.sleep(delay)
            else:
                logger.error("Max retries reached. Raising exception.")
                raise
        except Exception as e:
            # Re-raise non-retryable exceptions
            logger.error(f"Non-retryable error: {e}")
            raise
