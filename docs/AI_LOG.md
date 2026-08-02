# AI Development Log

## Entry 1
How I used AI to plan the architecture and generate the initial Flask skeleton: Used Trae AI to outline the project structure, plan the chaos.json config format, and generate the initial Flask app skeleton with route definitions.

## Entry 2
How I used AI to implement the chaos engine and pagination, and one thing I had to correct or verify myself: Used Trae AI to implement the chaos engine logic and pagination system, but I had to manually verify that the pagination URLs preserved the search query parameter and that the chaos seed was properly set for reproducibility.

## Entry 3
 asked the AI to write a retry decorator for 500 errors. It worked for connection drops, but failed for actual 500 pages because Playwright's goto doesn't throw exceptions for HTTP 5xx status codes. I had to update the code to check response.status and raise an exception manually. Learned that browser automation tools treat error pages as 'successful' page loads

 ## Entry 4
 Discovered that the sandbox popup had no JavaScript click handler — the Close button was purely decorative. Neither manual clicks nor Playwright's .click() could dismiss it. Fixed by adding addEventListener to base.html. Learned that when debugging bot failures, always verify the target website actually works manually first.

 # AI Usage Log

## Entry 5: Building the 500 Error Retry Decorator
**Date:** 2026-08-02
**Goal:** Create a retry mechanism for 500 Internal Server Errors.
**Prompt to AI:** "Write a Python decorator that retries a Playwright page.goto function if it hits a 500 error, using exponential backoff."
**What AI got right:** It generated a clean decorator with a `while` loop and `time.sleep()`.
**What AI got wrong / Edge cases missed:** The AI assumed `page.goto()` throws an exception on a 500 error. It doesn't; it just loads the error page. The bot silently failed and found 0 cars.
**What I changed:** I had to manually update the code to capture the `response` object from `page.goto()`, check `response.status >= 500`, and raise an exception manually so the decorator could catch it.
**Lesson Learned:** Browser automation tools treat HTTP 5xx pages as "successful" page loads. I must always verify the HTTP status code explicitly.

## Entry 6: Handling DOM Drift with CSS Fallback Chains
**Date:** 2026-08-02
**Goal:** Make selectors resilient to DOM changes.
**Prompt to AI:** "How do I make Playwright selectors resilient to DOM changes?"
**What AI got right:** It suggested using multiple selectors with fallback logic.
**What AI got wrong:** It suggested writing complex JavaScript to detect which layout was present.
**What I changed:** I used Playwright's native CSS selector grouping: `"#car-title, .alt-title"`. Playwright automatically tries the first selector, and if it fails, tries the second. Much simpler and more maintainable.
**Lesson Learned:** Playwright has built-in support for selector fallbacks via comma-separated CSS selectors. Don't over-engineer solutions when the framework provides them.

## Entry 7: Fixing Non-Functional Buttons
**Date:** 2026-08-02
**Goal:** Debug why the popup close button wasn't working.
**Prompt to AI:** "The popup close button doesn't work when I click it."
**What AI got right:** It identified that the button had no JavaScript event listener.
**What AI got wrong:** Initially suggested using `force=True` in Playwright to click through the issue.
**What I changed:** I added `addEventListener('click')` to `base.html` to make the button actually functional. This fixed both manual testing and bot automation.
**Lesson Learned:** When debugging bot failures, always verify the target website actually works manually first. A broken button can't be clicked by anyone - human or bot.

## Entry 8: Preventing Test Hangs
**Date:** 2026-08-02
**Goal:** Fix tests that were hanging indefinitely.
**Prompt to AI:** "My pytest tests are hanging and never completing."
**What AI got right:** It identified that `wait_for_load_state("networkidle")` was causing hangs.
**What AI got wrong:** It suggested adding longer timeouts.
**What I changed:** I switched to `wait_for_load_state("domcontentloaded")` which is more appropriate for our use case. I also added `pytest-timeout` to prevent any test from hanging indefinitely.
**Lesson Learned:** `networkidle` waits for ALL network activity to stop, which can hang with popups or ads. `domcontentloaded` is usually sufficient and more reliable.

## Entry 9: Realistic Chaos Probabilities
**Date:** 2026-08-02
**Goal:** Make chaos realistic so the bot can actually complete workflows.
**Prompt to AI:** "My bot is fighting for its life and can't scrape anything."
**What AI got right:** It identified that 100% probabilities were too aggressive.
**What AI got wrong:** Initially suggested just lowering all probabilities to 10%.
**What I changed:** I set realistic probabilities based on real-world scenarios: cookie banners (80%), popups (15%), server errors (10%), etc. This allows the bot to complete workflows while still being properly tested.
**Lesson Learned:** Testing should be realistic, not extreme. 100% failure rates don't reflect real-world conditions and make it impossible to verify the bot actually works.
