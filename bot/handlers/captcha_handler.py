import logging
import re

from playwright.sync_api import TimeoutError as PlaywrightTimeout

from bot import reporting
from bot.selectors import SELECTORS

OPS = {"add": lambda a, b: a + b,
       "sub": lambda a, b: a - b,
       "mul": lambda a, b: a * b}


def on_captcha_page(page):
    return page.locator(SELECTORS["captcha_page"]).count() > 0


def _solve_math(page):
    num1 = int(page.locator("input[name='num1']").input_value())
    num2 = int(page.locator("input[name='num2']").input_value())
    op = page.locator("input[name='op']").input_value() or "add"
    answer = OPS[op](num1, num2)
    page.locator(SELECTORS["captcha_math_input"]).fill(str(answer))
    page.locator(SELECTORS["captcha_submit"]).click()
    return f"{num1} {op} {num2} = {answer}"


def _solve_color(page):
    """Read the instruction like a human, click the box with the matching color."""
    instruction = page.locator(SELECTORS["captcha_color_instruction"]).inner_text()
    match = re.search(r"click the (\w+) box", instruction, re.IGNORECASE)
    if not match:
        raise ValueError(f"Could not parse color instruction: {instruction!r}")
    target = match.group(1).lower()
    page.locator(f"{SELECTORS['captcha_color_box']}[data-color='{target}']").click()
    return f"clicked the '{target}' box"


def handle_captcha(page, max_attempts=4):
    """Detect and pass the simulated captcha. True if one was present and solved."""
    if not on_captcha_page(page):
        return False
    reporting.disruption("captcha", "Captcha gate detected", url=page.url)

    for attempt in range(1, max_attempts + 1):
        try:
            if page.locator(SELECTORS["captcha_color_instruction"]).count() > 0:
                how = _solve_color(page)
            else:
                how = _solve_math(page)
            reporting.event("RECOVERY", f"Captcha attempt {attempt}: {how}")
        except Exception as exc:
            logging.error(f"Captcha solve error on attempt {attempt}: {exc}")
            reporting.screenshot(page, f"captcha_error_attempt{attempt}")
            continue

        try:
            # Success = we NAVIGATED AWAY from /captcha. Never trust the click alone.
            page.wait_for_url(lambda url: "/captcha" not in url, timeout=8000)
            page.wait_for_load_state("domcontentloaded", timeout=8000)
            reporting.event("RECOVERY", f"Captcha passed — back on {page.url}")
            return True
        except PlaywrightTimeout:
            err = page.locator(SELECTORS["captcha_error"])
            msg = err.inner_text() if err.count() > 0 else "no navigation after submit"
            logging.warning(f"Captcha attempt {attempt} failed: {msg}")
            reporting.screenshot(page, f"captcha_failed_attempt{attempt}")

    reporting.event("ERROR", "Captcha could not be solved after all attempts", level=logging.ERROR)
    return False