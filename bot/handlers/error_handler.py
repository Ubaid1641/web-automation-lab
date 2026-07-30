import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reporting import logger, take_screenshot


def retry_on_server_error(page, func, *args, max_retries=3, initial_delay=2, **kwargs):
    """
    Wrap navigation/actions with retry logic for server errors or timeouts.
    Uses exponential backoff: initial_delay, initial_delay*2, initial_delay*4 seconds.
    """
    retries = 0
    delay = initial_delay
    last_exception = None

    while retries <= max_retries:
        try:
            return func(*args, **kwargs)
        except Exception as e:
            last_exception = e
            logger.error(
                f"Attempt {retries + 1}/{max_retries + 1} failed with error: {type(e).__name__}: {e}"
            )
            take_screenshot(page, f"retry_attempt_{retries + 1}_error")
            # Reload the page before retrying to get a fresh state
            page.reload()
            page.wait_for_load_state("networkidle")  # Wait for page to be fully loaded
            logger.info(f"Waiting {delay}s before retry attempt {retries + 2}")
            page.wait_for_timeout(delay * 1000)
            delay *= 2
            retries += 1

    raise last_exception