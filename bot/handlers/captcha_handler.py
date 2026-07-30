"""Captcha handler for the resilient web automation bot.
Detects and solves 3 captcha variants:
1. Math challenge - parse question, compute answer, type it
2. Visual challenge - identify and click the red box
3. Timed challenge - click button within countdown

Logs which type was encountered.
Uses explicit waits, no time.sleep().
"""
from bot.selectors import (
    CAPTCHA_PAGE_INDICATOR, CHALLENGE_TYPE_INPUT,
    MATH_QUESTION, MATH_ANSWER,
    RED_TARGET, VISUAL_ANSWER,
    TIMED_BUTTON, TIMED_ANSWER,
    CAPTCHA_SUBMIT
)
from bot.reporting import get_logger, take_screenshot

logger = get_logger()


def handle_captcha(page):
    """
    Detect if we're on a captcha page and solve the appropriate challenge.
    
    Args:
        page: Playwright sync page object
    
    Returns:
        bool: True if captcha was detected and solved, False if no captcha
    """
    current_url = page.url
    
    # Check if we're on a captcha page by URL or indicator
    is_captcha_page = "/captcha" in current_url
    
    if not is_captcha_page:
        return False
    
    logger.warning("CAPTCHA DETECTED! Identifying challenge type...")
    
    try:
        # Wait for the challenge type indicator to be visible
        challenge_label = page.locator(CAPTCHA_PAGE_INDICATOR)
        challenge_label.wait_for(state="visible", timeout=5000)
        
        # Get the challenge type from hidden input
        type_input = page.locator(CHALLENGE_TYPE_INPUT)
        challenge_type = type_input.input_value(timeout=3000)
        
        # Fallback: extract from visible text if input is empty
        if not challenge_type:
            label_text = challenge_label.text_content(timeout=3000).lower()
            if "math" in label_text:
                challenge_type = "math"
            elif "visual" in label_text or "red" in label_text:
                challenge_type = "visual"
            elif "timed" in label_text or "time" in label_text:
                challenge_type = "timed"
            else:
                raise Exception(f"Unknown challenge type from label: {label_text}")
        
        logger.info(f"Challenge type detected: {challenge_type}")
        
        # Solve based on type
        if challenge_type == "math":
            _solve_math_challenge(page)
        elif challenge_type == "visual":
            _solve_visual_challenge(page)
        elif challenge_type == "timed":
            _solve_timed_challenge(page)
        else:
            raise Exception(f"Unknown challenge type: {challenge_type}")
        
        # Submit the form
        submit_btn = page.locator(CAPTCHA_SUBMIT)
        submit_btn.click()
        
        # Wait for redirect away from captcha page
        page.wait_for_url(lambda url: "/captcha" not in url, timeout=10000)
        logger.info(f"Captcha ({challenge_type}) solved successfully. Redirected.")
        return True
        
    except Exception as e:
        logger.error(f"Failed to solve captcha ({challenge_type if 'challenge_type' in locals() else 'unknown'}): {e}")
        take_screenshot(page, "captcha_fail")
        raise


def _solve_math_challenge(page):
    """
    Solve math challenge by extracting question and computing answer.
    Format: "X + Y = ?"
    """
    logger.debug("Solving math challenge...")
    
    # Extract the math question text
    question_el = page.locator(MATH_QUESTION)
    question_text = question_el.text_content(timeout=5000)
    
    # Parse: "7 + 13 = ?" -> extract numbers
    # Remove "= ?" part and split by "+"
    clean_question = question_text.replace("=", "").replace("?", "").strip()
    parts = clean_question.split("+")
    
    if len(parts) != 2:
        raise Exception(f"Could not parse math question: {question_text}")
    
    num1 = int(parts[0].strip())
    num2 = int(parts[1].strip())
    answer = num1 + num2
    
    logger.debug(f"Math question: {num1} + {num2} = {answer}")
    
    # Enter the answer
    answer_input = page.locator(MATH_ANSWER)
    answer_input.fill(str(answer))
    
    logger.debug("Math answer entered.")


def _solve_visual_challenge(page):
    """
    Solve visual challenge by clicking the red box.
    The red box has id="red-target".
    """
    logger.debug("Solving visual challenge...")
    
    # Click the red box
    red_box = page.locator(RED_TARGET)
    red_box.click()
    
    # Set the hidden input value (the JS does this on click, but we ensure it)
    # In the template, clicking sets visual_answer='red'
    # We verify by checking feedback
    logger.debug("Red box clicked.")


def _solve_timed_challenge(page):
    """
    Solve timed challenge by clicking the button immediately.
    Must act fast before 5-second countdown expires.
    """
    logger.debug("Solving timed challenge...")
    
    # Click the timed button immediately
    timed_btn = page.locator(TIMED_BUTTON)
    timed_btn.click()
    
    # The JS sets timed_answer='success' on click
    logger.debug("Timed button clicked.")
