# Scenario Coverage Matrix

This document tracks every disruption scenario: how the sandbox simulates it, how the bot detects it, the handling strategy, and evidence of it working.

**Status Legend:** ✅ Covered | 🔄 In Progress | ⬜ Not Started

---

## Core Scenarios

### Scenario 1: Random Pop-up / Modal ✅

| Aspect | Details |
|--------|---------|
| **Sandbox simulation** | `chaos.json` → `random_popup.enabled: true`. Flask injects a `<div id="newsletter-popup">` overlay with a close button into the page template at random. |
| **Bot detection** | Before every major action (page load, click, navigation), `popup_handler.dismiss_popups(page)` checks if `#newsletter-popup` is visible using `page.locator().is_visible(timeout=2000)`. |
| **Handling strategy** | Global watcher pattern: detect modal → click `#close-popup` → wait for modal to become hidden → log the event. Called before every navigation and click. |
| **Evidence** | Log: `"Newsletter popup detected. Closing..."` → `"Popup closed."` Screenshot: `runs/popup_dismissed_*.png` |

---

### Scenario 2: Cookie / Consent Banner ✅

| Aspect | Details |
|--------|---------|
| **Sandbox simulation** | `chaos.json` → `cookie_banner.enabled: true, probability: 1.0`. Flask renders a `<div id="cookie-banner">` at the top of `base.html` on first visit. |
| **Bot detection** | On initial page load, `cookie_handler.handle_cookies(page)` checks if `#cookie-banner` is visible. |
| **Handling strategy** | Detect banner on first visit → click `#accept-cookies` → wait for banner to become hidden (verify it's gone) → log the event. Runs once at the start of the workflow. |
| **Evidence** | Log: `"Cookie banner detected. Accepting..."` → `"Cookie banner dismissed."` Screenshot: `runs/cookies_accepted_*.png` |

---

### Scenario 3: Simulated Captcha Gate ✅

| Aspect | Details |
|--------|---------|
| **Sandbox simulation** | `chaos.json` → `simulated_captcha.enabled: true, probability: 0.2`. Flask redirects to `/captcha` page with a fake checkbox (`#captcha-check`) and submit button (`#captcha-submit`). |
| **Bot detection** | After every navigation, `captcha_handler.handle_captcha(page)` checks if the current URL contains `/captcha`. |
| **Handling strategy** | Detect captcha page → check the checkbox → click submit → wait for redirect away from `/captcha` → log the event. (Programmatic solution since it's our own fake captcha.) |
| **Evidence** | Log: `"Captcha gate detected. Solving..."` → `"Captcha solved and redirected."` Screenshot: `runs/captcha_solved_*.png` |

---

### Scenario 4: Site Down / Server Errors ✅

| Aspect | Details |
|--------|---------|
| **Sandbox simulation** | `chaos.json` → `server_500_error.enabled: true, probability: 0.3`. Flask randomly returns HTTP 500 instead of the requested page. |
| **Bot detection** | `error_handler.retry_on_server_error()` wraps navigation actions. Catches HTTP 500 responses and Playwright timeout errors. |
| **Handling strategy** | Retry with exponential backoff (2s, 4s, 8s) up to 3 retries. **Critical fix:** After catching a 500 error, the handler calls `page.reload()` to get a fresh page before retrying (without this, the bot stared at the broken error page and timed out). Takes a screenshot on each failure. Resumes from the last completed item, not from scratch. |
| **Evidence** | Log: `"Attempt 1/3 failed... Server returned 500"` → `"Waiting 2s before retry"` → `"Retry successful"` Screenshot: `runs/retry_attempt_1_error_*.png` |

---

## Scenarios 5–8 (Targeted for Week 3)

### Scenario 5: Slow Responses / Timeouts ⬜
### Scenario 6: Unexpected Redirection ⬜
### Scenario 7: DOM Change / Selector Drift ⬜
### Scenario 8: Blocked / Intercepted Clicks ⬜

---

## Stretch Scenarios (Week 4, if time permits)

- Session/state expiry mid-run
- Pagination switching to infinite scroll
- Stale element references
- Rate-limit responses (HTTP 429)
- Duplicate/missing items in listings (data integrity checks)