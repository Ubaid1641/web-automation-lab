# AI Development Log

**Tools Used:** 
- **Weeks 1-2:** Trae AI (primary IDE assistant)
- **Weeks 3-4:** Qwen Coder (used after exhausting Trae credits, and for cross-verifying complex Playwright logic)

*Note: Using two different models allowed me to cross-verify generated logic, catch hallucinations, and avoid vendor lock-in during critical debugging phases.*

---

## Week 1: Planning & Sandbox Architecture

### Entry 1: Planning the Architecture
**Goal:** Turn the project brief into a concrete technical plan before writing code.
**How I used AI:** Used Trae AI to interview me about my tech stack choices and outline the project structure.
**What worked:** The AI successfully generated the initial `PLANNING.md`, outlining the Flask skeleton, the `chaos.json` config format, and the folder structure.
**What I changed:** I had to strictly enforce the "no CSS" rule. The AI kept trying to suggest Bootstrap or Tailwind for the sandbox. I rejected this to adhere to the brief's "ugly and working beats pretty and late" mandate.
**Lesson:** AI defaults to "best practices" for production web dev (like adding CSS frameworks). For a test rig, you must explicitly constrain the AI to prioritize speed and simplicity over aesthetics.

### Entry 2: Implementing the Chaos Engine & Pagination
**Goal:** Build the Flask routes and the chaos middleware.
**How I used AI:** Prompted Trae to write the Flask routes and the logic to read `chaos.json` and inject disruptions.
**What worked:** The Jinja2 template loops and basic routing were generated perfectly.
**What I changed:** I had to manually verify that the pagination URLs preserved the `?search=` query parameter. The AI initially generated pagination links that wiped out the search filter when clicking "Next".
**Lesson:** AI often forgets to carry over secondary state (like search queries) when generating pagination logic. Always test edge cases manually.

---

## Week 2: Baseline Bot & First Recoveries

### Entry 3: The 500 Error Retry Decorator
**Goal:** Create a retry mechanism for 500 Internal Server Errors.
**Prompt to AI:** "Write a Python decorator that retries a Playwright `page.goto` function if it hits a 500 error, using exponential backoff."
**What AI got right:** It generated a clean decorator with a `while` loop and `time.sleep()`.
**What AI got wrong:** The AI assumed `page.goto()` throws an exception on a 500 error. It doesn't; Playwright just loads the error page as a successful navigation. The bot silently failed and found 0 cars.
**What I changed:** I updated the code to capture the `response` object from `page.goto()`, check `response.status >= 500`, and raise an exception manually so the decorator could catch it.
**Lesson:** Browser automation tools treat HTTP 5xx pages as "successful" page loads. I must always verify the HTTP status code explicitly.

### Entry 4: Fixing Non-Functional Sandbox Buttons
**Goal:** Debug why the popup close button wasn't working.
**What happened:** Neither manual clicks nor Playwright's `.click()` could dismiss the newsletter popup. 
**What AI got wrong:** The AI suggested using `force=True` in Playwright to click through the issue, or writing complex coordinate-based clicking logic.
**What I changed:** I inspected the sandbox HTML and realized the AI had generated a purely decorative button with no JavaScript event listener. I added `addEventListener('click')` to `base.html` to make the button actually functional.
**Lesson:** When debugging bot failures, always verify the target website actually works manually first. A broken button can't be clicked by anyone - human or bot.

### Entry 5: Handling DOM Drift with CSS Fallback Chains
**Goal:** Make selectors resilient to DOM changes (Scenario 7).
**Prompt to AI:** "How do I make Playwright selectors resilient to DOM changes?"
**What AI got right:** It suggested using multiple selectors with fallback logic.
**What AI got wrong:** It suggested writing complex JavaScript to detect which layout was present, or writing `try/except` blocks for every single locator.
**What I changed:** I used Playwright's native CSS selector grouping: `"#car-title, .alt-title"`. Playwright automatically tries the first selector, and if it fails, tries the second. 
**Lesson:** Playwright has built-in support for selector fallbacks via comma-separated CSS selectors. Don't over-engineer solutions when the framework provides them natively.

### Entry 6: Preventing Test Hangs (`networkidle` vs `domcontentloaded`)
**Goal:** Fix tests that were hanging indefinitely.
**What happened:** My scenario tests would randomly freeze for 30+ seconds and eventually time out.
**What AI got wrong:** The AI heavily relied on `wait_for_load_state("networkidle")` in its generated handlers.
**What I changed:** I replaced `networkidle` with `domcontentloaded`. `networkidle` waits for ALL network activity to stop, which hangs forever if a popup or tracking pixel keeps a connection open. I also added `pytest-timeout` as a safety net.
**Lesson:** `networkidle` is a classic AI hallucination/bad habit in automation. "Wait for the state you need" (like DOM ready) is vastly superior to "wait for the network to be quiet".

### Entry 7: Realistic Chaos Probabilities
**Goal:** Make chaos realistic so the bot can actually complete workflows.
**What happened:** With all scenarios at 100% probability, the bot was fighting for its life and couldn't scrape a single car.
**What AI got wrong:** The AI initially suggested just lowering all probabilities to a flat 10%.
**What I changed:** I set realistic probabilities based on real-world scenarios: cookie banners (80% - they are everywhere), popups (15%), server errors (10%). This allows the bot to complete workflows while still being properly tested.
**Lesson:** Testing should be realistic, not extreme. 100% failure rates don't reflect real-world conditions and make it impossible to verify the bot actually works.

---

## Week 3: Full Scenario Coverage & The Gauntlet

### Entry 8: Log Analysis of a Failing Run (The Captcha Bug)
**Goal:** Figure out why a run saved 15/20 items.
**How I used AI:** Pasted the full bot log and asked for a timeline analysis of the failures instead of guessing.
**What worked:** The AI spotted that every extraction failure came exactly 30s after "Captcha solved and passed" -- a pattern I had read past. That led to the `next_url` bug in the captcha POST.
**What I changed:** I verified the diagnosis in the sandbox code myself before applying any fix. The AI's first suggested fix touched the bot only, but the root cause was in the sandbox reading the query string instead of the form body.
**Lesson:** Paste complete evidence (full logs), and treat the AI's diagnosis as a hypothesis to verify, not a conclusion.

### Entry 9: The Silent False Positive (Pagination 500 Error)
**Goal:** Understand why an "all scenarios" run reported PASS 10/10 when the dataset has 20 items.
**How I used AI:** I pasted the run log and said "the summary says success but this is wrong -- find where it stopped and why."
**Result:** Page 3 had loaded a 500 error page. Playwright's `.click()` on the "Next" button doesn't surface HTTP status, so the bot saw 0 links on the error page and assumed the listing ended.
**Fix:** Navigate via the Next-button `href` through my retrying `safe_goto` instead of clicking.
**Lesson:** A bot's own success report is a claim, not proof. Completeness must be checked against the source of truth (expected item count).

### Entry 10: Tests That Cannot Fail
**Goal:** Make scenario tests meaningful.
**What went wrong:** The AI-drafted tests asserted `len(results) > 0`. Furthermore, the sandbox read `chaos.json` once at import -- so rewritten test configs never reached the running server. The tests passed with chaos effectively off.
**Fix:** Config is now re-read per request in the sandbox; assertions now check `len(results) == expected_total`.
**Lesson:** A green test proves nothing until you've confirmed it can go red. AI loves writing weak assertions that pass even when the code is broken.

### Entry 11: Waits Instead of Sleeps
**Goal:** Stop random 30s hangs in the popup handler.
**What the AI got wrong:** Early generated handlers used `time.sleep()` and polling loops with fixed 1-second sleeps.
**Fix:** Replaced with explicit locator waits (`wait_for(state="hidden")`), `domcontentloaded`, and `wait_for_url` for post-navigation verification.
**Lesson:** Check generated wait logic against the Playwright docs; "wait for the state you need" beats any sleep. Fixed sleeps are a massive red flag in AI-generated automation code.

---

## Week 4: Stretch, Polish & Original Contributions

### Entry 12: The Tool Switch & Cross-Verification
**Goal:** Maintain momentum after exhausting my Trae AI premium credits.
**How I used AI:** I switched to Qwen Coder for the final weeks. I used it to cross-verify the complex recovery loop logic I had designed.
**What worked:** Having a second AI model review the code caught a subtle edge case in the URL path comparison logic that Trae had missed. 
**What I changed:** I merged the best parts of both AIs' suggestions, but ultimately wrote the final `recover_to()` loop myself to ensure I could explain every line in the final evaluation.
**Lesson:** Relying on a single AI vendor creates blind spots. Cross-verifying critical logic with a different model (or just stepping away and reading it yourself) is essential for robust architecture.

### Entry 13: Inventing the Run Analysis Dashboard (Original Contribution)
**Goal:** Make the bot's structured logs (`events.jsonl`) easily digestible for humans.
**How I used AI:** I realized that reading raw JSON logs to debug the gauntlet was tedious. I directed the AI to build a read-only Flask dashboard that parses the `runs/` directory.
**What the AI got right:** It quickly scaffolded the Flask routes and the Jinja2 templates to render the tables.
**What I changed:** I had to design the actual UI/UX and the data visualization strategy. I told the AI to group the disruptions by scenario and render a visual timeline of the `DISRUPTION` -> `RECOVERY` -> `EXTRACT_OK` events. 
**Lesson:** AI is a great code generator, but it lacks product intuition. Identifying that "raw logs are hard to read" and designing a dashboard to solve it was a purely human product decision that elevated the project from a script to a professional tool.

### Entry 14: Hardening the Captcha Engine (Variable Challenges)
**Goal:** Make the simulated captcha actually test the bot's DOM parsing logic, rather than just basic addition.
**How I used AI:** The AI initially generated a trivial `num1 + num2` captcha. I pushed back, stating that real captchas are harder and the bot should be tested against different challenge types.
**What I changed:** I directed the AI to build a variable engine supporting addition, subtraction, multiplication, and a "click the colored box" challenge. I also enforced that the server must verify the answer via a hidden token, preventing the bot from just bypassing the form.
**Lesson:** Don't accept the AI's first, simplest implementation. Pushing the AI to build a more complex, realistic simulation resulted in a much stronger test of the bot's resilience.