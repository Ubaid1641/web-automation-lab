"""Error handler with retry logic for the resilient web automation bot.
Implements exponential backoff (2s, 4s, 8s) for server errors.
CRITICAL: On 500/503 error, reloads page before retry (don't retry on broken page).
Uses time.sleep() for sync retry loop delays.
"""
import time
from bot.reporting import get_logger, take_screenshot

logger = get_logger()


def retry_on_server_error(func, page=None):
    """
    Wrap a function with retry logic for server errors.
    
    Args:
        func: The function to execute (should be a callable that may raise exceptions)
        page: Optional Playwright page object for reloads and screenshots
    
    Returns:
        The result of func if successful
    
    Raises:
        The last exception if all retries fail
    
    Note:
        The wrapped function should NOT take 'page' as an argument.
        Instead, it should access 'page' from the outer scope where retry_on_server_error is called.
        The 'page' parameter here is ONLY used internally for page.reload() and take_screenshot().
    """
    max_retries = 3
    base_delay = 2  # seconds
    
    for attempt in range(1, max_retries + 1):
        try:
            logger.debug(f"Executing function (attempt {attempt}/{max_retries})")
            return func()
            
        except Exception as e:
            error_msg = str(e)
            is_server_error = "500" in error_msg or "503" in error_msg or "Internal Server Error" in error_msg
            
            logger.error(f"Attempt {attempt}/{max_retries} failed: {e}")
            
            if attempt < max_retries:
                # Calculate exponential backoff delay: 2s, 4s, 8s
                delay = base_delay * (2 ** (attempt - 1))
                logger.info(f"Server error detected. Waiting {delay}s before retry...")
                
                # Take screenshot for debugging
                if page:
                    try:
                        take_screenshot(page, f"error_retry_attempt_{attempt}")
                    except Exception as shot_err:
                        logger.warning(f"Could not take screenshot: {shot_err}")
                
                # CRITICAL: Reload page before retrying on server errors
                # Don't retry on the same broken page
                if page and is_server_error:
                    logger.info("Reloading page after server error...")
                    try:
                        page.reload(wait_until="domcontentloaded", timeout=30000)
                    except Exception as reload_err:
                        logger.warning(f"Page reload failed: {reload_err}")
                
                # Use time.sleep for the delay (acceptable in sync retry loop)
                time.sleep(delay)
                    
            else:
                logger.critical("Max retries (3) reached. Raising exception.")
                raise
