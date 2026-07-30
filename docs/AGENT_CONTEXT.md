# AGENT CONTEXT — Read Before Working on This Project

## Project Summary
A production-grade web scraping bot built with Python and Playwright that navigates a simulated e-commerce site ("Chaos Sandbox") while handling real-world web obstacles (pop-ups, cookies, CAPTCHAs, server errors, pagination). Currently in active development with core scenarios implemented; additional chaos scenarios pending.

## Current State (as of today)
**Working:** Cookie banner handling, popup dismissal, simulated CAPTCHA solving (3 types: math, visual red-box, timed countdown), server error retry with exponential backoff, pagination traversal, structured JSON output, screenshot-on-failure logging, pytest test suite (`test_scenarios.py`, `test_gauntlet.py`).  
**Broken/Critical Issues:** `run.py` uses async Playwright API but brief requires **sync API only**. Handlers are async but must be converted to sync. `time.sleep()` appears in error_handler (must use explicit waits).  
**Missing:** Scenarios 5–8 (slow responses, redirects, DOM changes, blocked clicks), selector fallbacks.

## Tech Stack
- Python 3.10+
- Flask (sandbox server)
- Playwright **sync API only** (no async)
- pytest (test suite implemented)
- No databases, no external services

## Folder Structure
```
/workspace/
├── bot/                      # Bot source code
│   ├── handlers/             # Obstacle handlers (cookie, popup, captcha, error)
│   │   ├── __init__.py       # Package marker
│   │   ├── cookie_handler.py # Accept cookie banners
│   │   ├── popup_handler.py  # Dismiss newsletter popups
│   │   ├── captcha_handler.py# Solve simulated CAPTCHAs
│   │   └── error_handler.py  # Retry on 500 errors
│   ├── selectors.py          # Centralized CSS selectors
│   ├── reporting.py          # Logging + screenshot utilities
│   └── run.py                # Main entry point (MUST convert to sync)
├── sandbox_site/             # Flask target app with chaos injection
│   ├── app.py                # Flask routes + chaos logic
│   ├── chaos.json            # Chaos scenario configuration
│   ├── data/items.json       # Car listing data (20 items)
│   └── templates/            # HTML templates (base, listing, detail, captcha, popup)
├── tests/                    # pytest test suite
│   ├── __init__.py           # Package marker
│   ├── test_scenarios.py     # Individual scenario tests (4 scenarios)
│   └── test_gauntlet.py      # All scenarios combined stress test
├── runs/                     # Generated output (gitignored)
│   ├── cars.json             # Scraped results
│   ├── bot.log               # Execution logs
│   ├── chaos_test.json       # Test-specific chaos config
│   └── *.png                 # Error screenshots
├── docs/                     # Documentation
│   ├── SCENARIO.md           # Scenario coverage matrix
│   ├── PLANNING.md           # Architecture + risks
│   ├── AI_LOG.md             # AI session logs
│   └── AGENT_CONTEXT.md      # This file
├── requirements.txt          # Dependencies
└── README.md                 # User-facing docs
```

## Key Files & Their Purpose

### bot/run.py
**Purpose:** Main entry point. Launches browser, navigates site, extracts car data, handles pagination.  
**Depends on:** All handlers, selectors, reporting.  
**Current Issue:** Uses `async_playwright` — MUST convert to sync `playwright.sync_api`.

### bot/selectors.py
**Purpose:** Centralized CSS selectors for all elements (car links, buttons, banners, captcha).  
**Depends on:** None.  
**Selectors:** CAR_LIST, CAR_LINK, NEXT_PAGE, CAR_TITLE, CAR_PRICE, CAR_MILEAGE, CAR_CONDITION, CAR_DESCRIPTION, COOKIE_BANNER, ACCEPT_COOKIES, NEWSLETTER_POPUP, CLOSE_POPUP, CAPTCHA_CHECK, CAPTCHA_SUBMIT.

### bot/reporting.py
**Purpose:** Setup logging (file + console), provide logger, take screenshots on failure.  
**Depends on:** None.  
**Functions:** `setup_logging()`, `get_logger()`, `take_screenshot(page, name)`.

### bot/handlers/cookie_handler.py
**Purpose:** Detect and accept cookie banners after page load.  
**Depends on:** selectors.py, reporting.py.  
**Function:** `handle_cookies(page)`.

### bot/handlers/popup_handler.py
**Purpose:** Detect and dismiss newsletter/modal popups before interactions.  
**Depends on:** selectors.py, reporting.py.  
**Function:** `dismiss_popups(page)`.

### bot/handlers/captcha_handler.py
**Purpose:** Detect simulated CAPTCHA pages, solve checkbox, submit, wait for redirect.  
**Depends on:** selectors.py, reporting.py.  
**Function:** `handle_captcha(page)`.

### bot/handlers/error_handler.py
**Purpose:** Retry navigation/actions on server errors with exponential backoff (2s, 4s, 8s).  
**Depends on:** reporting.py.  
**Function:** `retry_on_server_error(func, *args, **kwargs)`.  
**Current Issue:** Uses `asyncio.sleep()` — MUST replace with explicit waits or sync sleep alternative.

### tests/test_scenarios.py
**Purpose:** Individual scenario tests. Forces one scenario at probability 1.0, runs bot, asserts 20 cars in `cars.json`, verifies handler fired in log.
**Depends on:** pytest fixtures for Flask server, `sandbox_site/chaos_test.json`.
**Tests:** `TestPopupScenario`, `TestCookieScenario`, `TestCaptchaScenario`, `TestServerErrorScenario`.

### tests/test_gauntlet.py
**Purpose:** Stress test with all 4 scenarios enabled at 0.5 probability. Runs bot 3 times, asserts success each time.
**Depends on:** pytest fixtures for Flask server, `sandbox_site/chaos_test.json`.
**Tests:** `TestGauntlet.test_gauntlet_run_1`, `test_gauntlet_run_2`, `test_gauntlet_run_3`.

### tests/__init__.py
**Purpose:** Package marker (empty).

### sandbox_site/app.py
**Purpose:** Flask server simulating e-commerce site with chaos injection. Loads chaos.json, applies random disruptions (500 errors, captcha, popups).  
**Depends on:** chaos.json, data/items.json, templates/.  
**Routes:** `/` (listing), `/car/<id>` (detail), `/captcha` (gate), `/captcha/submit` (solve).

### sandbox_site/chaos.json
**Purpose:** Configuration for chaos scenarios. Controls enabled/disabled state and probability for each disruption.  
**Structure:** See "Chaos Engine Contract" below.

### sandbox_site/data/items.json
**Purpose:** 20 car listings with id, make, model, year, mileage, price, condition, description.

### sandbox_site/templates/*.html
**Purpose:** HTML templates rendered by Flask. base.html (layout), listing.html (car list + pagination), detail.html (car details), captcha.html (fake CAPTCHA), popup.html (newsletter modal).

## Chaos Engine Contract

### chaos.json Structure
```json
{
  "random_seed": 42,
  "<scenario_name>": {
    "enabled": false,
    "probability": 0.3,
    ...optional params
  }
}
```

### Existing Scenarios
| Scenario | Key | Enabled Default | Probability | Effect |
|----------|-----|-----------------|-------------|--------|
| Random Popup | `random_popup` | false | 0.3 | Injects `#newsletter-popup` |
| Cookie Banner | `cookie_banner` | false | 1.0 | Shows `#cookie-banner` |
| Server 500 Error | `server_500_error` | false | 0.3 | Returns HTTP 500 |
| Slow Response | `slow_response` | false | 0.2 | Delays response N seconds |
| Redirect | `redirect` | false | 0.2 | Redirects to random URL |
| DOM Changes | `dom_changes` | false | 0.2 | Alters element IDs/classes |
| Blocked Clicks | `blocked_clicks` | false | 0.2 | Prevents click events |
| Captcha (legacy) | `captcha` | false | 0.2 | Legacy captcha flag |
| Simulated Captcha | `simulated_captcha` | false | 0.2 | Redirects to `/captcha` with 3 challenge types (math, red-box, timed) |

### Probability/Seed Mechanics
- `random_seed`: Fixed integer for reproducible randomness across runs.
- `probability`: Float 0.0–1.0. Each request rolls `random.random() < probability` to trigger scenario.
- Seed is set once at server startup: `random.seed(chaos_config['random_seed'])`.

## Bot Contract

### run.py Requirements
1. Use **Playwright sync API** (`from playwright.sync_api import sync_playwright`).
2. Launch browser headful (for visibility/debugging).
3. Navigate to `http://localhost:5000`.
4. Handle cookies immediately after load.
5. Check for CAPTCHA after every navigation.
6. Iterate through car listings, visit each detail page, extract data.
7. Dismiss popups before every interaction.
8. Traverse pagination until no "Next" button.
9. Save results to `runs/cars.json`.
10. Log all actions to `runs/bot.log`.
11. Take screenshot on every failure.

### Handler Requirements
1. One handler per scenario in `bot/handlers/`.
2. Each handler receives `page` object.
3. Use explicit waits (`wait_for_selector`, `is_visible(timeout=N)`).
4. Log detection and resolution.
5. Swallow non-fatal errors with warning log; re-raise fatal errors.
6. Take screenshot if handler fails unexpectedly.

### reporting.py Requirements
1. Log to file (`runs/bot.log`) and console.
2. Timestamp every log entry.
3. `take_screenshot(page, name)` saves PNG with timestamp to `runs/`.
4. Log screenshot path on success.

## Hard Rules (From Brief)
1. **Playwright sync API only** — No `async_playwright`, no `async/await`.
2. **No `time.sleep()`** — Use explicit waits (`wait_for_selector`, `wait_for_load_state`).
3. **Selectors centralized** — All CSS/XPATH in `bot/selectors.py`. No inline selectors.
4. **One handler per scenario** — Each disruption has its own module in `bot/handlers/`.
5. **Every failure must log + screenshot** — No silent failures.
6. **Never swallow exceptions silently** — Log with appropriate level (warning/error/critical) and re-raise if fatal.

## Current Blockers / TODOs
1. **CRITICAL:** Convert `run.py` from async to sync Playwright API.
2. **CRITICAL:** Convert all handlers from async to sync.
3. **CRITICAL:** Replace `asyncio.sleep()` in error_handler with sync alternative.
4. **TODO:** Build Scenario 5 (slow responses) — add timeout handling.
5. **TODO:** Build Scenario 6 (redirects) — detect unexpected URL changes.
6. **TODO:** Build Scenario 7 (DOM changes) — selector fallbacks.
7. **TODO:** Build Scenario 8 (blocked clicks) — JS click fallback.
8. **TODO:** Add selector versioning/fallback mechanism.
9. **TODO:** Enable headless mode option for CI.
10. **TODO:** Fix pytest fixtures to properly start/stop Flask server in background.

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
python3 app.py
```
Server runs on `http://127.0.0.1:5000`.

### Run Bot (After Fixing Sync Issues)
```bash
cd /workspace
python3 -m bot.run
```

### Run Tests
```bash
cd /workspace
pytest tests/ -v
```
Tests use `sandbox_site/chaos_test.json` to avoid interfering with manual runs.

---
**Last Updated:** 2026-07-30  
**Project Stage:** Active Development (Core scenarios working, sync migration pending)
