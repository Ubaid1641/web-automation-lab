
---

## 2. `docs/AI_LOG.md` (Updated with Week 2 entries)

```markdown
# AI Usage Log

Running log of how AI assistants were used throughout the project.

---

## Week 1

### Entry 1 — Project Planning and Architecture
- **What I was trying to do:** Turn the internship brief into a concrete plan: folder structure, chaos-engine design, scenario list, bot architecture, and risks.
- **Tool used:** Chat assistant (web-based). Pasted the full brief and asked it to interview me about scope, propose the chaos-engine design, and brainstorm handling strategies.
- **What it got right:** Good folder structure suggestion matching the brief. Solid risk list (selector brittleness, timeout handling, race conditions).
- **What it got wrong:** Initially suggested using `time.sleep()` for waits. Corrected it to use Playwright explicit waits.
- **What I learned:** AI is excellent at structuring plans, but you must verify it follows framework best practices.

### Entry 2 — Generating Dummy Data and Flask Skeleton
- **What I was trying to do:** Generate 20 realistic used cars in JSON and build the Flask app with chaos engine.
- **Tool used:** Trae IDE AI. Asked it to generate `items.json` with specific fields (id, make, model, year, mileage, price, condition, description).
- **What it got right:** Data was realistic and well-structured. Flask skeleton was clean.
- **What it got wrong:** First version of `chaos.json` didn't support probabilities. Had to ask it to add `probability` and `random_seed` fields.
- **What I learned:** Be specific about the config structure upfront to avoid rework.

### Entry 3 — Building Templates and Pagination
- **What I was trying to do:** Create listing page with pagination and detail pages.
- **Tool used:** Trae IDE AI.
- **What it got right:** Pagination logic was correct (5 cars per page, Previous/Next links).
- **What it got wrong:** Initially added too much CSS. Told it to strip styling per the brief ("ugly and working beats pretty and late").
- **What I learned:** Explicitly constrain AI output: "No CSS. Pure HTML only."

---

## Week 2

### Entry 4 — Building the Baseline Playwright Bot
- **What I was trying to do:** Build the happy-path bot that scrapes all 20 cars with chaos disabled. Includes logging, screenshots, and run summary.
- **Tool used:** Trae IDE AI. Asked it to create `run.py`, `selectors.py`, and `reporting.py` separately (not one monolith).
- **What it got right:** Good structure. Centralized selectors. Proper logging to file and console.
- **What it got wrong:** First version mixed async and sync Playwright APIs, causing `RuntimeError`. Had to explicitly request "Playwright sync API only, no async."
- **What I learned:** Classic AI failure mode confirmed — mixed async/sync. Always specify the API type in prompts.

### Entry 5 — Building Resilience Handlers (Scenarios 1–4)
- **What I was trying to do:** Create handlers for popups, cookies, captcha, and 500 errors.
- **Tool used:** Trae IDE AI. Asked for one handler per file in `bot/handlers/`.
- **What it got right:** Handler structure was clean. Each handler checks visibility, acts, and verifies the element is gone.
- **What it got wrong:** The error handler's retry logic did NOT reload the page after a 500 error. It retried the same action on the broken error page, causing 30-second timeouts. Had to debug this myself by reading the logs.
- **What I learned:** AI-generated retry logic often forgets that the page state may be corrupted. Always ask "what happens if the page is in a broken state during retry?"

### Entry 6 — Debugging Silent Failures
- **What I was trying to do:** The bot printed "completed successfully" but extracted 0 cars. No errors shown.
- **Tool used:** Chat assistant + Trae. Pasted the full log output and asked "why does this show success but do nothing?"
- **What it got right:** Identified that the main loop had an early return due to a swallowed exception.
- **What it got wrong:** Suggested wrapping everything in a broad try/except, which would hide future bugs. Rewrote it to catch only specific Playwright exceptions and log everything else.
- **What I learned:** "Handlers that silently swallow every exception" is a real AI failure mode. Always catch specific exceptions, never bare `except:`.

---

## Key Learnings So Far

1. **Constrain AI output explicitly**: "sync API only", "no CSS", "catch only TimeoutError".
2. **Small tasks, not monoliths**: Asking for one handler at a time produces better code than "build the whole bot."
3. **Verify immediately**: Run the code after every AI-generated change. Don't stack unverified code.
4. **AI forgets state**: Retry logic must account for corrupted page state. Always ask "what edge cases does this miss?"