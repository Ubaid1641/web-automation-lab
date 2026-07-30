"""Error handler with retry logic for the resilient web automation bot.
Implements exponential backoff (2s, 4s, 8s) for server errors.
CRITICAL: On 500/503 error, reloads page before retry (don't retry on broken page).
Uses explicit waits, no time.sleep().
"""
from bot.reporting import get_logger, take_screenshot

logger = get_logger()


def retry_on_server_error(func, *args, **kwargs):
    """
    Wrap a function with retry logic for server errors.
    
    Args:
        func: The function to execute (should be a callable that may raise exceptions)
        *args: Positional arguments to pass to func
        **kwargs: Keyword arguments to pass to func
    
    Returns:
        The result of func if successful
    
    Raises:
        The last exception if all retries fail
    """
    max_retries = 3
    base_delay = 2  # seconds
    
    # Extract page object for screenshots and reloads
    page = kwargs.get('page') if 'page' in kwargs else (args[0] if args else None)
    
    for attempt in range(1, max_retries + 1):
        try:
            logger.debug(f"Executing function (attempt {attempt}/{max_retries})")
            return func(*args, **kwargs)
            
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
                
                # Use Playwright's wait_for_timeout instead of time.sleep
                # This is the sync API equivalent
                if page:
                    page.wait_for_timeout(delay * 1000)  # wait_for_timeout takes milliseconds
                else:
                    # Fallback if no page context available
                    import time
                    time.sleep(delay)
                    
            else:
                logger.critical("Max retries (3) reached. Raising exception.")
                raise
