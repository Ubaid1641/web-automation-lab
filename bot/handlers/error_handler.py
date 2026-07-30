"""
Handler for server errors with retry logic and exponential backoff.
"""
import logging
import time
from functools import wraps
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout

logger = logging.getLogger(__name__)

def retry_on_server_error(max_retries=3, base_delay=2):
    """
    Decorator that retries a function when server errors occur.
    Implements exponential backoff and reloads the page before each retry.
    
    Args:
        max_retries: Maximum number of retry attempts (default: 3)
        base_delay: Base delay in seconds for exponential backoff (default: 2)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Find the page object in arguments
            page = None
            for arg in args:
                if hasattr(arg, 'wait_for_selector'):
                    page = arg
                    break
            
            if page is None:
                raise ValueError("No page object found in function arguments")
            
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    logger.info(f"Executing {func.__name__} (attempt {attempt + 1}/{max_retries + 1})")
                    result = func(*args, **kwargs)
                    return result
                    
                except Exception as e:
                    last_exception = e
                    error_msg = str(e).lower()
                    
                    # Check if this looks like a server error or network issue
                    is_server_error = (
                        '500' in error_msg or
                        'server error' in error_msg or
                        'timeout' in error_msg or
                        'failed' in error_msg or
                        'net::' in error_msg or
                        'connection refused' in error_msg or
                        'aborted' in error_msg
                    )
                    
                    if is_server_error and attempt < max_retries:
                        logger.warning(f"Server error detected on attempt {attempt + 1}: {str(e)}")
                        
                        # Calculate exponential backoff delay
                        delay = base_delay * (2 ** attempt)
                        logger.info(f"Waiting {delay}s before retry (exponential backoff)...")
                        
                        # Use Playwright's wait instead of time.sleep where possible
                        # but for simple delays, time.sleep is acceptable per the pattern
                        time.sleep(delay)
                        
                        # CRITICAL FIX: Reload the page to get a fresh state
                        logger.info("Reloading page to clear error state...")
                        try:
                            page.reload(wait_until="domcontentloaded", timeout=15000)
                        except Exception as reload_err:
                            logger.warning(f"Reload encountered issue: {reload_err}")
                        
                        # Brief pause for page stabilization
                        time.sleep(1)
                        
                        # Check for captcha after reload
                        from bot.handlers.captcha_handler import handle_captcha
                        if handle_captcha(page):
                            logger.info("Captcha handled during retry recovery")
                            
                    else:
                        # Not a server error or max retries reached
                        if not is_server_error:
                            logger.error(f"Non-retryable error in {func.__name__}: {e}")
                        else:
                            logger.error(f"Max retries ({max_retries}) reached for {func.__name__}. Final error: {e}")
                        
                        # Take screenshot on final failure
                        try:
                            from bot.reporting import take_screenshot
                            take_screenshot(page, f"error_{func.__name__}_attempt_{attempt+1}")
                        except:
                            pass
                        
                        # Re-raise the exception
                        raise last_exception
            
            # Should not reach here, but just in case
            raise last_exception
        
        return wrapper
    return decorator


def check_page_health(page: Page) -> bool:
    """
    Check if the current page appears healthy (not an error page).
    
    Args:
        page: The Playwright page object.
        
    Returns:
        True if page appears healthy, False otherwise.
    """
    try:
        title = page.title().lower()
        url = page.url.lower()
        
        # Check for error indicators in title or URL
        if 'error' in title or '500' in title or 'server error' in title:
            return False
        
        if 'error' in url or '500' in url:
            return False
        
        # Try to find main content that should exist on valid pages
        try:
            # Look for common structural elements
            has_content = (
                page.query_selector('main') is not None or
                page.query_selector('nav') is not None or
                page.query_selector('.car-listing') is not None or
                page.query_selector('#car-details') is not None
            )
            return has_content
        except:
            return False
            
    except Exception as e:
        logger.error(f"Error checking page health: {e}")
        return False
