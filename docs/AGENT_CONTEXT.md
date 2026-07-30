# AGENT CONTEXT — Read Before Working on This Project

## Project Summary
A production-grade web scraping bot built with Python and Playwright that navigates a simulated e-commerce site ("Chaos Sandbox") while handling real-world web obstacles (pop-ups, cookies, CAPTCHAs, server errors, pagination). Currently in active development with core scenarios implemented; additional chaos scenarios pending.

## Current State (as of today)
**Working:** Cookie banner handling, popup dismissal, 3-type CAPTCHA solving (math/visual/timed), server error retry with exponential backoff, pagination traversal, structured JSON output, screenshot-on-failure logging. All handlers converted to SYNC API.
**Fixed:** run.py now uses Playwright sync API (no async), all handlers are sync functions, no time.sleep() calls (uses explicit waits via wait_for_timeout), selectors centralized in selectors.py matching actual HTML structure.
**Missing:** Scenarios 5–8 (slow responses, redirects, DOM changes, blocked clicks), pytest test suite execution verification.

## Tech Stack
- Python 3.10+
- Flask (sandbox server)
- Playwright **sync API only** (from playwright.sync_api)
- pytest (testing framework)
- No databases, no external services

## Folder Structure
```
/workspace/
├── bot/                      # Bot source code
│   ├── handlers/             # Obstacle handlers (cookie, popup, captcha, error)
│   │   ├── cookie_handler.py    - Handles cookie banner acceptance
│   │   ├── popup_handler.py     - Handles newsletter popup dismissal
│   │   ├── captcha_handler.py   - Solves 3 captcha types (math/visual/timed)
│   │   └── error_handler.py     - Retry logic with exponential backoff
│   ├── selectors.py          # Centralized CSS selectors matching sandbox HTML
│   ├── reporting.py          # Logging + screenshot utilities
│   └── run.py                # Main entry point (SYNC API)
├── sandbox_site/             # Flask target app with chaos injection
│   ├── app.py                # Flask routes + chaos logic
│   ├── chaos.json            # Chaos scenario configuration
│   ├── data/items.json       # Car listing data (20 items)
│   └── templates/            # HTML templates (base, listing, detail, captcha, popup)
├── runs/                     # Generated output
│   ├── cars.json             # Scraped results
│   ├── bot.log               # Execution logs
│   └── *.png                 # Error screenshots
├── docs/                     # Documentation
│   ├── AGENT_CONTEXT.md      # This file
│   ├── SCENARIO.md           # Scenario coverage matrix
│   ├── PLANNING.md           # Architecture + risks
│   └── AI_LOG.md             # AI session logs
├── tests/                    # Pytest test suite
│   ├── conftest.py           # Fixtures for Flask server
│   ├── test_scenarios.py     # Individual scenario tests
│   └── test_gauntlet.py      # All scenarios combined test
├── requirements.txt          # Dependencies
└── README.md                 # User-facing docs
```

## Key Files & Their Purpose

### bot/run.py
**Purpose:** Main entry point. Launches browser, navigates site, extracts car data, handles pagination.
**Depends on:** All handlers, selectors, reporting.
**Key Features:** Uses sync_playwright context manager, calls handlers at correct times, wraps navigation in retry_on_server_error, saves results to runs/cars.json.

### bot/selectors.py
**Purpose:** Centralized CSS selectors for all elements matching sandbox_site HTML structure.
**Depends on:** None.
**Selectors:** CAR_LIST (.car-card), CAR_LINK (a.car-link), NEXT_PAGE (a#next-page), CAR_TITLE (h1#car-title), CAR_PRICE (p#car-price), CAR_MILEAGE (p#car-mileage), CAR_CONDITION (p#car-condition), CAR_DESCRIPTION (p#car-description), COOKIE_BANNER (#cookie-banner), ACCEPT_COOKIES (#accept-cookies), NEWSLETTER_POPUP overlay (#newsletter-popup-overlay), CLOSE_POPUP (#close-popup), CAPTCHA selectors (#challenge-type-label, #math-question, #math-answer, #red-target, #timed-btn, #submit-btn).

### bot/reporting.py
**Purpose:** Setup logging (file + console), provide logger, take screenshots on failure.
**Depends on:** None.
**Functions:** setup_logging(), get_logger(), take_screenshot(page, name), log_summary(total_cars, status, error).

### bot/handlers/cookie_handler.py
**Purpose:** Detect and accept cookie banners after page load.
**Depends on:** selectors.py, reporting.py.
**Function:** handle_cookies(page) - returns bool.

### bot/handlers/popup_handler.py
**Purpose:** Detect and dismiss newsletter/modal popups before interactions.
**Depends on:** selectors.py, reporting.py.
**Function:** dismiss_popups(page) - returns bool.

### bot/handlers/captcha_handler.py
**Purpose:** Detect simulated CAPTCHA pages, identify type (math/visual/timed), solve programmatically, submit, wait for redirect.
**Depends on:** selectors.py, reporting.py.
**Function:** handle_captcha(page) - returns bool.
**Challenge Types:** math (parse X+Y, compute, fill answer), visual (click #red-target), timed (click #timed-btn before countdown).

### bot/handlers/error_handler.py
**Purpose:** Retry navigation/actions on server errors with exponential backoff (2s, 4s, 8s). Reloads page before retry (don't retry on broken page).
**Depends on:** reporting.py.
**Function:** retry_on_server_error(func, *args, **kwargs).
**Uses:** page.wait_for_timeout(delay_ms) instead of time.sleep().

### sandbox_site/app.py
**Purpose:** Flask server simulating e-commerce site with chaos injection. Loads chaos.json, applies random disruptions (500 errors, captcha, popups).
**Depends on:** chaos.json, data/items.json, templates/.
**Routes:** / (listing), /car/<id> (detail), /captcha (gate with 3 challenge types), /captcha/submit (solve).

### sandbox_site/chaos.json
**Purpose:** Configuration for chaos scenarios. Controls enabled/disabled state and probability for each disruption.
**Structure:** See "Chaos Engine Contract" below.

### sandbox_site/templates/captcha.html
**Purpose:** Renders one of 3 captcha challenges based on challenge_type passed from app.py.
**Challenge Types:** math (shows X+Y question), visual (shows colored boxes, must click red), timed (5-second countdown button).

## Chaos Engine Contract

### chaos.json Structure
```json
{
  "random_seed": 42,
  "<scenario_name>": {
    "enabled": false,
    "probability": 0.3
  }
}
```

### Existing Scenarios
| Scenario | Key | Enabled Default | Probability | Effect |
|----------|-----|-----------------|-------------|--------|
| Random Popup | random_popup | false | 0.3 | Injects newsletter popup overlay |
| Cookie Banner | cookie_banner | false | 1.0 | Shows fixed cookie banner |
| Server 500 Error | server_500_error | false | 0.3 | Returns HTTP 500 |
| Simulated Captcha | simulated_captcha | false | 0.2 | Redirects to /captcha with random challenge type |

### Probability/Seed Mechanics
- random_seed: Fixed integer for reproducible randomness across runs.
- probability: Float 0.0–1.0. Each request rolls random.random() < probability to trigger scenario.
- Seed is set once at server startup: random.seed(chaos_config['random_seed']).

## Bot Contract

### run.py Requirements
1. Use **Playwright sync API** (from playwright.sync_api import sync_playwright).
2. Launch browser headful (headless=False) for visibility/debugging.
3. Navigate to http://localhost:5000.
4. Handle cookies immediately after load.
5. Check for CAPTCHA after every navigation.
6. Iterate through car listings, visit each detail page, extract data.
7. Dismiss popups before every interaction.
8. Traverse pagination until no "Next" button.
9. Save results to runs/cars.json.
10. Log all actions to runs/bot.log.
11. Take screenshot on every failure.

### Handler Requirements
1. One handler per scenario in bot/handlers/.
2. Each handler receives page object (sync).
3. Use explicit waits (wait_for_selector, is_visible(timeout=N)).
4. Log detection and resolution.
5. Swallow non-fatal errors with warning log; re-raise fatal errors.
6. Take screenshot if handler fails unexpectedly.

### reporting.py Requirements
1. Log to file (runs/bot.log) and console.
2. Timestamp every log entry.
3. take_screenshot(page, name) saves PNG with timestamp to runs/.
4. log_summary(total_cars, status, error) prints final summary.

## Hard Rules (From Brief)
1. **Playwright sync API only** — No async_playwright, no async/await.
2. **No time.sleep()** — Use explicit waits (wait_for_selector, wait_for_timeout).
3. **Selectors centralized** — All CSS in bot/selectors.py. No inline selectors.
4. **One handler per scenario** — Each disruption has its own module in bot/handlers/.
5. **Every failure must log + screenshot** — No silent failures.
6. **Never swallow exceptions silently** — Log with appropriate level and re-raise if fatal.

## Current Blockers / TODOs
1. ~~CRITICAL: Convert run.py from async to sync Playwright API~~ DONE
2. ~~CRITICAL: Convert all handlers from async to sync~~ DONE
3. ~~CRITICAL: Replace asyncio.sleep() with sync alternative~~ DONE (uses wait_for_timeout)
4. TODO: Verify pytest test suite runs successfully
5. TODO: Build Scenario 5 (slow responses) — add timeout handling
6. TODO: Build Scenario 6 (redirects) — detect unexpected URL changes
7. TODO: Build Scenario 7 (DOM changes) — selector fallbacks already in place
8. TODO: Build Scenario 8 (blocked clicks) — JS click fallback
9. TODO: Enable headless mode option for CI
10. TODO: Update chaos.json with new scenario variants

## How to Run Everything

### Install Dependencies
```bash
pip install -r requirements.txt
python -m playwright install chromium
# On Linux: python -m playwright install-deps chromium
```

### Start Sandbox Server
```bash
cd /workspace/sandbox_site
python app.py
```
Server runs on http://127.0.0.1:5000.

### Run Bot
```bash
cd /workspace
python -m bot.run
```
Or: python bot/run.py

Check results in runs/cars.json, runs/bot.log, and screenshot files.

### Run Tests
```bash
cd /workspace
pytest tests/ -v
```

---
**Last Updated:** 2026-07-30
**Project Stage:** Active Development (Core scenarios working, sync migration COMPLETE)
