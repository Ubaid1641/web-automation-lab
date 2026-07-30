import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reporting import logger, take_screenshot


def retry_on_server_error(page, func, *args, max_retries=3, initial_delay=2, target_url=None, **kwargs):
    """
    Wrap navigation/actions with retry logic for server errors or timeouts.
    Uses exponential backoff: initial_delay, initial_delay*2, initial_delay*4 seconds.
    
    Args:
        page: Playwright page object
        func: The function to execute (should perform navigation or action)
        *args: Arguments to pass to func
        max_retries: Maximum number of retry attempts (default: 3)
        initial_delay: Initial delay in seconds before first retry (default: 2)
        target_url: URL to navigate to if page.reload() fails
        **kwargs: Keyword arguments to pass to func
    
    Returns:
        The result of func if successful
    
    Raises:
        The last exception if all retries fail
    """
    retries = 0
    delay = initial_delay
    last_exception = None

    while retries <= max_retries:
        try:
            # Execute the function
            result = func(*args, **kwargs)
            
            # After successful execution, check for captcha
            from handlers.captcha_handler import handle_captcha
            handle_captcha(page)
            
            return result
            
        except Exception as e:
            last_exception = e
            logger.error(
                f"Attempt {retries + 1}/{max_retries + 1} failed with error: {type(e).__name__}: {e}"
            )
            
            # Take screenshot for debugging
            take_screenshot(page, f"retry_attempt_{retries + 1}_error")
            
            # If we have retries left, reload the page and wait before retrying
            if retries < max_retries:
                logger.info(f"Reloading page to recover from error...")
                try:
                    # Try to reload the page first
                    if target_url:
                        # Navigate to target URL for a fresh state
                        page.goto(target_url, wait_until="domcontentloaded", timeout=10000)
                    else:
                        # Reload current page
                        page.reload(wait_until="domcontentloaded", timeout=10000)
                    
                    logger.info(f"Page reloaded successfully")
                except Exception as reload_error:
                    logger.warning(f"Page reload failed: {reload_error}")
                    # If reload fails and we have a target URL, try navigating there
                    if target_url:
                        try:
                            page.goto(target_url, wait_until="domcontentloaded", timeout=10000)
                        except Exception:
                            pass
                
                # Exponential backoff wait
                logger.info(f"Waiting {delay}s before retry attempt {retries + 2} (exponential backoff)")
                page.wait_for_timeout(delay * 1000)
                
                # Double the delay for next iteration (exponential backoff: 2s, 4s, 8s)
                delay *= 2
                retries += 1
            else:
                # No more retries left
                logger.error(f"All {max_retries + 1} attempts failed. Giving up.")

    # Raise the last exception if we exhausted all retries
    raise last_exception