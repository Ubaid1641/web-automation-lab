# Scenario Coverage Matrix

This document details how each of the 8 core disruption scenarios is simulated in the sandbox and handled by the automation bot.

## Core Scenarios

| # | Scenario | Sandbox Simulation | Bot Detection Strategy | Handling Strategy | Evidence |
|---|----------|--------------------|------------------------|-------------------|----------|
| 1 | Random Pop-up/Modal | `chaos.json` → `random_popup` (15% chance). Modal appears on any page load. | Check `is_visible()` on `#newsletter-popup-overlay` after every navigation. | Click `#close-popup` button, wait for overlay to reach `state="hidden"`. | Log: `INFO - Newsletter popup detected. Closing...` |
| 2 | Cookie/Consent Banner | `chaos.json` → `cookie_banner` (80% chance). Banner appears on first visit. | Check `is_visible()` on `#cookie-banner` on initial page load. | Click `#accept-cookies` button, verify banner is removed from DOM with `wait_for(state="hidden")`. | Log: `INFO - Cookie banner detected. Accepting...` |
| 3 | Simulated Captcha Gate | `app.py` intercepts `/car/<id>` navigation and redirects to `/captcha` with math challenge. | Check for `h2:has-text('Security Verification')` after navigation to detail page. | Extract hidden `num1` and `num2` values from form, calculate sum, fill `#captcha-answer` input, click `#submit-captcha`. Wait for redirect to complete. | Log: `INFO - Solving captcha: 5 + 3 = 8` |
| 4 | Site Down/Server Errors | `chaos.json` → `server_500_error` (10% chance). Returns HTTP 500 response. | Check `response.status >= 500` in `safe_goto()` wrapper around `page.goto()`. | `@retry_on_server_error` decorator with exponential backoff (2s, 4s, 8s, 16s). Max 5 retries. Raises exception manually since Playwright doesn't throw on 5xx. | Log: `WARNING - Server error detected. Retrying in 2s...` |
| 5 | Slow Responses/Timeouts | `chaos.json` → `slow_response` (15% chance). Adds 2-second `time.sleep()` delay before serving page. | Use `page.wait_for_load_state("domcontentloaded", timeout=10000)` instead of fixed sleeps. | Explicit waits with 10-second timeout. Distinguishes "slow" (eventually loads) from "dead" (timeout exceeded). No hardcoded `time.sleep()` in bot code. | Log: No explicit log, but bot waits without crashing. Test verifies data extraction still succeeds. |
| 6 | Unexpected Redirection | `chaos.json` → `redirect` (10% chance). `/car/<id>` redirects to `/promo` interstitial page. | Check for `h1:has-text('Special Promo!')` after navigation. | Click `#proceed-to-car` link to navigate back to original target URL. Wait for `networkidle`. | Log: `INFO - Redirected to promo page. Navigating back to target...` |
| 7 | DOM Change/Selector Drift | `chaos.json` → `dom_changes` (20% chance). Serves `detail_alt.html` with completely different IDs and classes. | Use CSS selector fallback chains in `selectors.py`: `"#car-title, .alt-title"`. Playwright tries first, falls back to second. | Centralized selectors with comma-separated fallbacks. Bot code unchanged - just uses `SELECTORS["car_title"]` which resolves to multiple options. | Log: Extraction succeeds regardless of which layout is served. Test verifies both layouts work. |
| 8 | Blocked/Intercepted Clicks | `chaos.json` → `blocked_clicks` (15% chance). Sticky ad overlay covers pagination buttons on listing page. | Check `is_visible()` on `#sticky-ad` before attempting pagination interactions. | Try clicking `#close-sticky-ad` button first. If that fails, use `page.evaluate("document.getElementById('sticky-ad').remove()")` to completely remove obstruction from DOM via JavaScript. | Log: `INFO - Sticky ad detected blocking clicks. Removing via JS...` |

## Handling Strategy Principles

1. **Never hang forever**: Every action has explicit timeouts (10-15 seconds).
2. **Never crash silently**: Every exception is caught, logged, and either handled or re-raised with context.
3. **Exponential backoff**: Server errors retry with increasing delays (2s, 4s, 8s) to avoid hammering a struggling server.
4. **Resilient selectors**: CSS fallback chains handle DOM drift without code changes.
5. **JavaScript for obstructions**: When overlays block clicks, remove them via JS rather than using `force=True` (which can cause other issues).
6. **Explicit waits**: Use `wait_for_load_state("domcontentloaded")` instead of fixed `time.sleep()` to handle slow responses gracefully.

## Stretch Scenarios (Future Work)

- Session/state expiry mid-run
- Pagination switching to "load more" or infinite scroll
- Stale element references
- Random logout or "your session timed out" pages
- Duplicate or missing items in listings (data integrity checks)
- Rate-limit responses (HTTP 429) requiring the bot to slow down