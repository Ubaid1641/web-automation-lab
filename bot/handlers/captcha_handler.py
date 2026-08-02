import logging
from bot.selectors import SELECTORS

def handle_captcha(page):
    try:
        captcha_header = page.locator(SELECTORS["captcha_page"])
        if captcha_header.is_visible(timeout=2000):
            logging.info("Captcha gate detected. Solving...")
            
            # Extract the hidden math values
            num1 = int(page.locator("input[name='num1']").get_attribute("value"))
            num2 = int(page.locator("input[name='num2']").get_attribute("value"))
            answer = num1 + num2
            
            logging.info(f"Solving captcha: {num1} + {num2} = {answer}")
            
            page.locator(SELECTORS["captcha_input"]).fill(str(answer))
            page.locator(SELECTORS["captcha_submit"]).click()
            
            # Wait for the redirect to the actual destination
            page.wait_for_load_state("networkidle", timeout=10000)
            logging.info("Captcha solved and passed.")
            return True
    except Exception as e:
        logging.error(f"Error handling captcha: {e}")
    return False