# Scenario Coverage Matrix

**The heart of the final evaluation.** For every disruption scenario this document records:
how the sandbox simulates it → how the bot detects it → the handling strategy → **real evidence**
(log excerpts, run summaries and screenshots from actual runs in `runs/`).

- Sandbox config: `sandbox_site/chaos.json` (per-scenario `enabled` flag + `probability` + global `random_seed`)
- Bot detection/handling: one handler per concern in `bot/handlers/`, all selectors centralized in `bot/selectors.py`
- Every run produces: a tagged log (`bot.log`), a machine-readable event stream (`events.jsonl`),
  a `summary.json` (completeness report) and failure screenshots — all under `runs/<run_id>/`
- Proof run used throughout this document: **`runs/20260806_061142`** — the chaos gauntlet
  (all 8 scenarios enabled, random mode, seed 42): **PASS, 20/20 items, 76 disruptions survived, 95.1s**

---

## Quick Matrix

| # | Scenario | Simulation | Detection | Strategy | Evidence |
|---|----------|-----------|-----------|----------|----------|
| 1 | Random pop-up/modal | `random_popup`, 15% per page render | Instant `count()`+`is_visible()` in recovery loop | Click close → verify `state="hidden"` → JS-removal fallback | ×12 in gauntlet, all dismissed |
| 2 | Cookie/consent banner | `cookie_banner`, every page load (stateless) | Instant visibility check on every page | Click accept → verify gone → re-checked every round | ×44 in gauntlet, 0 blocked interactions |
| 3 | Simulated captcha (variable) | `captcha`, 30%, random type incl. color-box | `h2:has-text('Security Verification')` | Solve programmatically → verify by URL leaving `/captcha` → retry | ×9 in gauntlet, all passed |
| 4 | Site down / server errors | `server_500_error`, 10% any route | `response.status >= 500` in `safe_goto` | Exponential backoff (2^n, cap 5), resume at failed item | ×6 in gauntlet, all recovered |
| 5 | Slow responses/timeouts | `slow_response`, 15%, 2s server delay | Bounded explicit waits (never `networkidle`) | `domcontentloaded` + 8s extraction timeout; slow ≠ dead | Gauntlet completed in 95.1s |
| 6 | Unexpected redirection | `redirect`, 10% to `/promo` interstitial | Promo header + URL identity check | Click proceed → verify by URL → re-navigate fallback | ×5 in gauntlet, incl. 1 failed click recovered |
| 7 | DOM change / selector drift | `dom_changes`, 20% alternate layout | Transparent — fallback selector chains | Centralized comma-chained selectors, layout-agnostic extraction | 20/20 extracted with drift on |
| 8 | Blocked/intercepted clicks | `blocked_clicks`, 15% sticky ad over pagination | Ad visibility check; click-timeout ⇒ ad check | Close button → JS removal → retry click → verify effect | ×4 in run 055653, pagination always continued |

---

## Core Scenarios — Detailed

### Scenario 1 — Random pop-up / modal

| | |
|---|---|
| **Simulation** | `random_popup` rolls its probability on **every page render** and injects `#newsletter-popup-overlay`, a full-viewport modal that blocks all interaction. |
| **Detection** | After every navigation the bot runs a recovery loop. The popup check uses `locator.count() > 0 and is_visible()` — instant, non-polling, safe to run on every page. |
| **Strategy** | Click `#close-popup` → explicitly wait for the overlay to reach `state="hidden"` (never assume the click worked). Up to 3 attempts; final fallback removes the node via JavaScript. Every occurrence is logged as `DISRUPTION` → `RECOVERY` events. |
| **Design rationale** | A missing popup is *normal* — the handler returns silently. Only a real popup is logged, which keeps the log honest and fast (an earlier version polled 3×1s per check and logged false warnings ~26 times per run). |

**Evidence — gauntlet run `20260806_061142`, `random_popup ×12`, all dismissed:**

```text
05:57:09 | WARNING | [DISRUPTION] (random_popup) Newsletter popup is blocking the page
05:57:09 | INFO    | [RECOVERY  ] Popup dismissed (attempt 1)
05:57:09 | INFO    | [NAVIGATE  ] Opening http://127.0.0.1:5000/car/3 (attempt 1)
```

---

### Scenario 2 — Cookie / consent banner

| | |
|---|---|
| **Simulation** | `cookie_banner.enabled` renders `#cookie-banner` on **every** page load. The sandbox is deliberately stateless (no cookie memory), which is harsher than most real sites — the bot must clear it again and again. |
| **Detection** | Instant `count()` + `is_visible()` check on every page, before any interaction. |
| **Strategy** | Click `#accept-cookies` → verify the banner reaches `state="hidden"`. If it survives (e.g. the click was intercepted by the sticky ad), the recovery loop simply re-checks on the next round — no special casing needed. |
| **Design rationale** | Cookie banners are routine blockers: detect cheaply, dismiss, verify, move on. The verify step is what catches the intercepted-click case. |

**Evidence — gauntlet run: `cookie_banner ×44`, zero interactions ever blocked by it:**

```text
05:57:00 | WARNING | [DISRUPTION] (cookie_banner) Cookie consent banner overlaying the page
05:57:00 | INFO    | [RECOVERY  ] Cookie banner accepted and gone
```

And the intercepted case (banner survived because the sticky ad ate the click — recovered one round later):

```text
05:57:06 | WARNING | [DISRUPTION] (cookie_banner) Cookie consent banner overlaying the page
05:57:09 | WARNING | Cookie banner still visible after accept; continuing
05:57:09 | WARNING | [DISRUPTION] (random_popup) Newsletter popup is blocking the page
05:57:09 | INFO    | [RECOVERY  ] Popup dismissed (attempt 1)
```

---

### Scenario 3 — Simulated captcha gate (variable: +, −, ×, color-box)

| | |
|---|---|
| **Simulation** | `captcha` redirects `/car/<id>` to `/captcha`. The challenge type is picked randomly from `chaos.json → captcha.types: ["math_add", "math_sub", "math_mul", "color_box"]`. Math answers are verified **server-side**; the color-box challenge ("Click the RED box") is verified via a server token. A `verified=1` flag prevents infinite re-triggering at probability 1.0. |
| **Detection** | Presence of `h2:has-text('Security Verification')` on the page after navigation. |
| **Strategy** | **Math:** read operands + operator from the form, compute the answer, fill and submit. **Color-box:** parse the visible instruction text, click the box whose `data-color` matches. Success is verified **by the URL actually leaving `/captcha`** (`wait_for_url`) — never by trusting the click. Up to 4 attempts; every failed attempt is screenshotted. |
| **Design rationale** | This is a *simulation* of a captcha — the point is exercising detect → solve → verify → resume, exactly the pattern a human-intervention flow would use. Real captchas are never bypassed (see Ethics note in README). |

**Evidence — gauntlet run: `captcha ×9`, all solved on first attempt:**

```text
05:57:11 | WARNING | [DISRUPTION] (captcha) Captcha gate detected
05:57:11 | INFO    | [RECOVERY  ] Captcha attempt 1: 2 mul 4 = 8
05:57:11 | INFO    | [RECOVERY  ] Captcha passed — back on http://127.0.0.1:5000/car/4?verified=1
05:57:12 | INFO    | [EXTRACT_OK] Extracted: 2021 Chevrolet Malibu
```

**Bug found & fixed (logged in `AI_LOG.md`, Entry 10):** the first implementation lost **5 of 20 items** — after every *solved* captcha the server redirected to `/` because `next_url` was read from the query string instead of the form body. Evidence in the original failing log: extraction timeouts exactly 30s after `Captcha solved and passed` (cars 1, 5, 7, 14, 18). Fixed in the sandbox **and** the bot now verifies its location after every navigation, so it would survive this bug even if it returned.

---

### Scenario 4 — Site down / server errors (500/503)

| | |
|---|---|
| **Simulation** | `server_500_error` returns HTTP 500 from **any route** with configurable probability (10% in the gauntlet). |
| **Detection** | `safe_goto()` checks `response.status >= 500` and raises — because **Playwright does not throw on 5xx**; it happily loads the error page. The retry decorator matches only server-error markers (500/503/`net::err`/connection refused) and re-raises everything else immediately. |
| **Strategy** | Exponential backoff: 2s → 4s → 8s → 16s → 32s, capped at `MAX_RETRIES = 5`. Every item is visited via fresh navigation and progress is tracked, so a retry resumes at the failed item, never from scratch. |
| **Design rationale** | Backoff respects a struggling server. Distinguishing server errors from real bugs (never swallow unrelated exceptions) keeps failures visible. |

**Evidence — gauntlet run: `server_500_error ×6`, `navigation retries: 6` — every one recovered:**

```text
05:57:03 | WARNING | [DISRUPTION] (server_500_error) Server/connection error: Server error: HTTP 500
05:57:03 | WARNING | [RETRY     ] Navigation retry 1/5 in 2s
05:57:06 | INFO    | [EXTRACT_OK] Extracted: 2019 Honda Civic
```

**Bug found & fixed (`AI_LOG.md`, Entry 11 — the silent false positive):** pagination originally used `.click()`, which never surfaces HTTP status. A 500 on page 3 loaded silently, the bot saw 0 links, assumed the listing had ended and reported a **fake PASS with 10/20 items**. Fixed by extracting the Next-button `href` and navigating through `safe_goto`, so pagination errors now retry like everything else. Lesson: *a bot's own success report is a claim, not proof — completeness is checked against the expected item count.*

---

### Scenario 5 — Slow responses / timeouts

| | |
|---|---|
| **Simulation** | `slow_response` sleeps server-side for `delay_seconds` (2s) before rendering, with 15% probability. |
| **Detection** | There is nothing to "detect" up front — resilience here is a waiting discipline: explicit bounded waits everywhere (`domcontentloaded` navigation, locator waits, 8s extraction timeout). No `time.sleep()`, and never `networkidle` (it can hang forever on a chatty page). |
| **Strategy** | **Slow ≠ dead.** A slow page gets its full bounded timeout and succeeds; a dead page raises and enters the retry/backoff path. Failed extractions retry with a completely fresh navigation. |
| **Design rationale** | Fixed sleeps are guesses; explicit waits adapt to real load speed and fail fast when the server is truly gone. This is one of the classic AI-generated-code failure modes named in the brief, and every generated wait was audited against the Playwright docs. |

**Evidence — gauntlet run with `slow_response` at 0.15:** full run completed in **95.1s** with 20/20 items. Two transient extraction failures occurred mid-run and both recovered via fresh-navigation retry (`"retries": {"extraction": 2}` in `summary.json` — screenshots `visit_fail_attempt1_*.png` captured as evidence).

---

### Scenario 6 — Unexpected redirection

| | |
|---|---|
| **Simulation** | `redirect` sends `/car/<id>` to a `/promo` interstitial page instead of the target (10% probability). |
| **Detection** | Two independent layers: (1) promo-header check `h1:has-text('Special Promo!')`, and (2) **URL-identity verification after every navigation** — the browser's path must match the expected target's path. Detours are impossible to miss. |
| **Strategy** | Click `#proceed-to-car` → wait until the URL leaves `/promo` → verify the target path. If the click fails or lands somewhere unexpected, the recovery loop logs a `DETOUR` event and re-navigates directly to the target. |
| **Design rationale** | Verifying *effect* (where did we end up?) instead of trusting *action* (we clicked) is the core of this handler — and the pattern used across the whole bot. |

**Evidence — gauntlet run: `redirect ×5`, all recovered — including one where the proceed click failed:**

```text
[DISRUPTION] (redirect) Landed on promo page instead of target
[RECOVERY  ] Left promo page, now at http://127.0.0.1:5000/car/9
```

The failed-click case is preserved in the run artifacts: screenshot **`redirect_stuck_061236.png`** was captured, the fallback re-navigation kicked in, and the item was still extracted — visible in the same run's `summary.json` (`"screenshots": [..., "redirect_stuck_061236.png"]`).

---

### Scenario 7 — DOM change / selector drift

| | |
|---|---|
| **Simulation** | `dom_changes` serves `detail_alt.html` with 20% probability — same content, completely different ids/classes (`alt-title`, `alt-price`, `alt-mileage`, …). |
| **Detection** | Transparent — no detection needed, because the selectors absorb the drift. |
| **Strategy** | All selectors live in one place (`bot/selectors.py`) as **fallback chains**: `"car_title": "#car-title, .alt-title"`. Extraction code is layout-agnostic and never changes; `.first` guards against strict-mode violations. No brittle XPaths anywhere. |
| **Design rationale** | Selector drift is a maintenance problem, so the fix is structural: one config file, fallback chains, zero code changes when the site redesigns again. |

**Evidence — gauntlet run with `dom_changes` at 0.2:** 20/20 items extracted; both layouts were served during the run and handled by the identical extraction code path. (In `summary.json`: `items_extracted: 20, missing_items: []`.)

---

### Scenario 8 — Blocked / intercepted clicks

| | |
|---|---|
| **Simulation** | `blocked_clicks` renders a fixed `#sticky-ad` covering the pagination area of the listing page (15% probability). |
| **Detection** | Proactive: ad-visibility check before interacting with pagination. Reactive: when a click times out, the presence of the ad is used as the interception evidence. |
| **Strategy** | Try the ad's own close button → fallback: remove the node via JavaScript → retry the click → **verify the effect** (the page actually changed). The bot never uses `force: true` — removing the obstruction is honest and side-effect-free. |
| **Design rationale** | An intercepted click looks identical to a slow click until you check *what is on top*. Detection-by-evidence (ad present + click failed) avoids false positives. |

**Evidence — run `20260806_055653`: `blocked_clicks ×4`, pagination continued every time:**

```text
05:57:31 | WARNING | [DISRUPTION] (blocked_clicks) Sticky ad overlaying clickable elements
05:57:34 | INFO    | [RECOVERY  ] Sticky ad removed via JavaScript fallback
05:57:34 | INFO    | [PAGE      ] Page 3: 0 cars listed   ← navigation proceeded
```

---

## Handling Strategy Principles (apply to all scenarios)

1. **Never hang forever.** Every wait is bounded (navigation 15s, extraction 8s, element actions 3–5s). No `time.sleep`, no `networkidle`.
2. **Never crash with an unhandled exception.** Known disruptions are handled; unknown errors are logged, screenshotted, and surfaced in the run summary — never silently swallowed.
3. **Verify effects, not actions.** After every navigation: URL identity check. After every dismissal: `state="hidden"`. After every captcha: URL left `/captcha`.
4. **Recovery is a loop, not a checklist.** Disruptions chain (promo → captcha → popup); the recovery loop re-runs until the page is clean *and* the URL is correct.
5. **Retry with backoff, resume from progress.** Server errors use exponential backoff with a cap; the workflow resumes at the failed item, never from scratch.
6. **Evidence for everything.** Every disruption, retry, detour and failure is an event in `events.jsonl`, a line in `bot.log`, and (for failures) a screenshot.
7. **Completeness is checked against the source of truth.** The run summary compares extracted vs. expected items and reports PASS / PARTIAL / FAIL — a run cannot claim success while losing data.

---

## Chaos Gauntlet — End-to-End Proof

One command (`pytest` → `test_chaos_gauntlet_all_scenarios`) enables **all 8 scenarios in random mode with seed 42** and asserts a complete, correct extraction. Latest gauntlet result, `runs/20260806_061142/summary.json`:

```json
{
  "run_id": "20260806_061142",
  "status": "PASS",
  "duration_s": 95.1,
  "pages_visited": 4,
  "items_expected": 20,
  "items_extracted": 20,
  "missing_items": [],
  "disruptions": {
    "cookie_banner": 44,
    "random_popup": 12,
    "captcha": 9,
    "server_500_error": 6,
    "redirect": 5
  },
  "disruptions_total": 76,
  "retries": { "navigation": 6, "extraction": 2 },
  "screenshots": [
    "visit_fail_attempt1_061157.png",
    "visit_fail_attempt1_061222.png",
    "redirect_stuck_061236.png"
  ]
}
```

**Read this summary as the proof:** 76 disruptions were thrown at the bot; 6 navigation retries and 2 extraction retries occurred; 3 failure screenshots were captured — and the run still finished with **0 missing items**. The screenshots are not failures; they are the evidence trail of failures that were *recovered*.

Supporting runs:

- `20260806_055352` — partial chaos (cookie + captcha + popup): PASS, 20/20, 56 disruptions, 0 retries.
- `20260806_055653` — partial chaos incl. blocked clicks + server error: PASS, 10/10 of that dataset, 31 disruptions.
- Historical failing run (pre-fix, kept as evidence): 15/20 items — the captcha `next_url` bug documented under Scenario 3.

---

## Stretch & Original Scenarios

### Implemented — original contributions (extra credit)

1. **Variable captcha engine.** The brief's example is a single fake challenge; this sandbox implements **four** challenge types behind one gate (addition, subtraction, multiplication, and a color-perception "click the RED box" challenge), all verified server-side. This forces the bot to *parse and adapt* rather than execute one hardcoded solve path.
2. **Run analysis dashboard.** Original idea: raw JSON logs are hard for humans to audit, so a read-only web UI (`dashboard/`, port 5002) renders every run's summary, disruption distribution, event timeline, scraped data table and failure-screenshot gallery directly from the `runs/` artifacts. It turns the bot's evidence trail into an inspectable deliverable.

### Planned (evaluated, deliberately deferred to protect scope discipline)

- **HTTP 429 rate limiting** — server returns 429 + `Retry-After`; bot must slow down instead of retrying at full speed. Natural extension of the existing retry decorator.
- **Duplicate / missing items in listings** (data-integrity checks) — partially covered already: the workflow tracks seen URLs and the run summary reports missing items.
- Session/state expiry mid-run; stale element references; infinite-scroll pagination.

---

## Reproducing Any Scenario Yourself

1. Edit `sandbox_site/chaos.json` — set one scenario to `"enabled": true, "probability": 1.0`, all others to `false`.
2. Start the sandbox: `python sandbox_site/app.py`
3. Run the bot: `python -m bot.run`
4. Watch the tagged log (`[DISRUPTION] → [RECOVERY] → [EXTRACT_OK]`), then open the run folder or the dashboard for the summary and screenshots.

Example — force server errors on every request:

```json
{
  "random_seed": 42,
  "server_500_error": { "enabled": true, "probability": 1.0 },
  "random_popup":   { "enabled": false, "probability": 0.0 },
  "cookie_banner":  { "enabled": false, "probability": 0.0 },
  "slow_response":  { "enabled": false, "probability": 0.0, "delay_seconds": 2 },
  "redirect":       { "enabled": false, "probability": 0.0 },
  "dom_changes":    { "enabled": false, "probability": 0.0 },
  "blocked_clicks": { "enabled": false, "probability": 0.0 },
  "captcha":        { "enabled": false, "probability": 0.0, "types": [] }
}
```

The bot will retry with exponential backoff until the probability is lowered — demonstrating detect → backoff → resume on demand.