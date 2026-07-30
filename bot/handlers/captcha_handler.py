from bot.selectors import Selectors
from bot.reporting import get_logger

logger = get_logger()


def handle_captcha(page):
    """
    Detect and solve one of 3 captcha types:
    1. Math question - solve the arithmetic
    2. Visual 'click the red box' - click the red element
    3. Timed challenge - click button within 5 seconds
    
    Logs which type was encountered.
    """
    current_url = page.url
    is_captcha_page = "/captcha" in current_url
    
    if not is_captcha_page:
        return False
    
    logger.warning("CAPTCHA DETECTED! Identifying challenge type...")
    
    try:
        # Wait for challenge type label to be visible
        challenge_type_label = page.locator("#challenge-type-label")
        challenge_type_label.wait_for(state="visible", timeout=5000)
        
        # Get the challenge type from the page text or hidden input
        challenge_type_input = page.locator("input[name='challenge_type']")
        challenge_type = challenge_type_input.input_value(timeout=3000)
        
        if not challenge_type:
            # Fallback: extract from visible text
            label_text = challenge_type_label.text_content(timeout=3000)
            if "math" in label_text.lower():
                challenge_type = "math"
            elif "visual" in label_text.lower() or "red" in label_text.lower():
                challenge_type = "visual"
            elif "timed" in label_text.lower() or "time" in label_text.lower():
                challenge_type = "timed"
            else:
                raise Exception(f"Unknown challenge type: {label_text}")
        
        logger.info(f"Challenge type detected: {challenge_type}")
        
        if challenge_type == "math":
            _solve_math_challenge(page)
        elif challenge_type == "visual":
            _solve_visual_challenge(page)
        elif challenge_type == "timed":
            _solve_timed_challenge(page)
        else:
            raise Exception(f"Unknown challenge type: {challenge_type}")
        
        # Submit the form
        submit_btn = page.locator("#submit-btn")
        submit_btn.click()
        
        # Wait for redirect away from captcha page
        page.wait_for_url(lambda url: "/captcha" not in url, timeout=10000)
        logger.info(f"Captcha ({challenge_type}) solved successfully. Redirected.")
        return True
        
    except Exception as e:
        logger.error(f"Failed to solve captcha ({challenge_type if 'challenge_type' in locals() else 'unknown'}): {e}")
        raise


def _solve_math_challenge(page):
    """Solve math challenge by extracting question and computing answer."""
    logger.debug("Solving math challenge...")
    
    # Extract the math question (e.g., "7 + 13 = ?")
    question_el = page.locator("#math-question")
    question_text = question_el.text_content(timeout=5000)
    
    # Parse the question (format: "num1 + num2 = ?")
    parts = question_text.replace("=", "").replace("?", "").strip().split("+")
    if len(parts) != 2:
        raise Exception(f"Could not parse math question: {question_text}")
    
    num1 = int(parts[0].strip())
    num2 = int(parts[1].strip())
    answer = num1 + num2
    
    logger.debug(f"Math question: {num1} + {num2} = {answer}")
    
    # Enter the answer
    answer_input = page.locator("#math-answer")
    answer_input.fill(str(answer))
    
    logger.debug("Math answer entered.")


def _solve_visual_challenge(page):
    """Solve visual challenge by clicking the red box."""
    logger.debug("Solving visual challenge...")
    
    # Click the red box
    red_box = page.locator("#red-target")
    red_box.click()
    
    # Verify feedback indicates success
    feedback = page.locator("#visual-feedback")
    feedback_text = feedback.text_content(timeout=3000)
    
    if "correct" not in feedback_text.lower():
        raise Exception(f"Visual challenge failed: {feedback_text}")
    
    logger.debug("Red box clicked successfully.")


def _solve_timed_challenge(page):
    """Solve timed challenge by clicking the button immediately."""
    logger.debug("Solving timed challenge...")
    
    # Click the timed button immediately
    timed_btn = page.locator("#timed-btn")
    timed_btn.click()
    
    # Verify feedback indicates success
    feedback = page.locator("#timed-feedback")
    feedback_text = feedback.text_content(timeout=3000)
    
    if "clicked" not in feedback_text.lower() and "success" not in feedback_text.lower():
        raise Exception(f"Timed challenge failed: {feedback_text}")
    
    logger.debug("Timed button clicked successfully.")