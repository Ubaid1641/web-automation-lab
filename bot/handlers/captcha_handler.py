"""Handler for simulated captcha challenges."""

from bot.reporting import get_logger

logger = get_logger()


def handle_captcha(page):
    """
    Check if the captcha page is displayed and solve it.
    Should be called after every navigation.
    """
    try:
        # Check if we're on the captcha page by URL or by element presence
        current_url = page.url
        captcha_checkbox = page.locator("#captcha-check")
        
        if "/captcha" in current_url or captcha_checkbox.is_visible():
            logger.info("Captcha detected, solving...")
            
            # Click the checkbox
            captcha_checkbox.click()
            logger.debug("Checkbox clicked.")
            
            # Click the submit button
            submit_button = page.locator("#captcha-submit")
            submit_button.click()
            logger.debug("Submit button clicked.")
            
            # Wait for navigation away from captcha page
            page.wait_for_url(lambda url: "/captcha" not in url, timeout=10000)
            logger.info("Captcha solved, redirected back.")
    except Exception as e:
        logger.debug(f"No captcha detected or error occurred: {e}")
