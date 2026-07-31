from bot.selectors import Selectors
from bot.reporting import get_logger

logger = get_logger()

async def handle_captcha(page):
    current_url = page.url
    checkbox = page.locator(Selectors.CAPTCHA_CHECK)
    is_captcha_page = "/captcha" in current_url or await checkbox.is_visible(timeout=2000)
    
    if is_captcha_page:
        logger.warning("CAPTCHA DETECTED! Attempting to solve...")
        try:
            await checkbox.check()
            logger.debug("Checkbox clicked.")
            
            submit_btn = page.locator(Selectors.CAPTCHA_SUBMIT)
            await submit_btn.click()
            logger.debug("Submit button clicked.")
            
            await page.wait_for_url(lambda url: "/captcha" not in url, timeout=10000)
            logger.info("Captcha solved successfully. Redirected.")
            
        except Exception as e:
            logger.error(f"Failed to solve captcha: {e}")
            raise