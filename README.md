# Resilient Web Automation Lab

A sandbox listing site with a configurable **chaos engine**, and a Playwright bot that completes its
full scraping workflow *despite* pop-ups, 500 errors, captchas, redirects, DOM drift and blocked clicks.

Built as an AI-assisted development internship project. Everything runs locally and free — the bot
only interacts with the site through a real browser, like a human would. No backdoors, no shared code.

> The bot is the star of this project; the website is only the lab rig it is tested against.

| Component | What it is |
|---|---|
| **Sandbox** (`sandbox_site/`) | Flask used-car listing site; `chaos.json` switches 8 disruption scenarios on/off with probabilities and a fixed random seed |
| **Bot** (`bot/`) | Playwright (Chromium) crawler: detects each disruption, recovers with a deliberate strategy, retries with backoff, and records evidence |
| **Dashboard** (`dashboard/`) | Read-only web UI rendering every run's summary, disruption stats, event timeline, scraped data and failure screenshots |
| **Tests** (`tests/`) | Unit tests, one test per scenario, and the chaos gauntlet — all green with one command |

Latest gauntlet result (all 8 scenarios on, random mode, seed 42):
**PASS — 20/20 items extracted, 76 disruptions survived, 6 retries, 95.1s** (`runs/20260806_061142/`).

---

## Repository layout

```
web-automation-lab/
├── README.md
├── pytest.ini              # makes bare `pytest` work from a fresh clone
├── requirements.txt
├── docs/
│   ├── PLANNING.md         # spec, architecture, risks (week 1)
│   ├── SCENARIOS.md        # scenario coverage matrix — the key deliverable
│   └── AI_LOG.md           # how AI assistance was used, critically
├── sandbox_site/
│   ├── app.py              # Flask server + chaos engine
│   ├── chaos.json          # per-scenario toggles, probabilities, seed
│   ├── data/items.json     # 20 dummy cars
│   └── templates/          # listing, detail, alt-detail, popup, promo, captcha
├── bot/
│   ├── run.py              # entry point
│   ├── workflow.py         # crawl + recovery loop + integrity check
│   ├── handlers/           # one module per scenario type
│   ├── selectors.py        # all selectors + fallback chains in one place
│   └── reporting.py        # tagged logging, events, screenshots, run summary
├── dashboard/              # run-analysis web UI (port 5002)
├── tests/                  # unit + per-scenario + gauntlet tests
└── runs/                   # per-run artifacts (gitignored; sample runs committed)
```

---

## Setup (fresh clone)

Requires Python 3.10+.

```bash
git clone https://github.com/Ubaid1641/web-automation-lab
cd web-automation-lab

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
playwright install chromium     # downloads the browser binary — required!
```

---

## Run the sandbox site

```bash
python3 sandbox_site/app.py     # → http://127.0.0.1:5000
```

Chaos is controlled entirely by `sandbox_site/chaos.json` — every scenario has `enabled`
and `probability`; `random_seed` makes random runs reproducible. **The config is re-read on
every request**, so you can edit `chaos.json` while the server is running — no restart needed.

## Run the bot

```bash
python3 -m bot.run
```

The bot walks every listing page, visits every item, extracts the data and writes everything to
`runs/<run_id>/`: a tagged log, `events.jsonl`, `results.json`, failure screenshots, and a
`summary.json` whose PASS/PARTIAL/FAIL status is based on **data completeness**, not on
"no exceptions were raised".

## Run the tests — one command

```bash
pytest
```

This runs the unit tests, one test per scenario (each forces its scenario on against a test
server that starts automatically on port 5001 — you do **not** need to start the sandbox),
and the chaos gauntlet: all scenarios in random mode, seed 42, asserting a complete 20/20
extraction. The suite runs the full workflow ~11 times, so expect several minutes.

Fast path for logic checks only: `pytest tests/test_unit.py -q`

## Run the dashboard

```bash
python3 -m dashboard.app        # → http://127.0.0.1:5002
```

Auto-discovers every run folder: status badges, duration, disruption bars, event timeline,
scraped-data table, screenshot gallery and raw log. An auto-refresh toggle lets you watch a
run live.

---

## Demo any single scenario

1. Edit `sandbox_site/chaos.json`: set **one** scenario to `"enabled": true, "probability": 1.0`
   (or a lower probability) and all others to `"enabled": false`.
2. Start the sandbox: `python3 sandbox_site/app.py`
3. Run the bot: `python3 -m bot.run`
4. Watch the tagged log — every disruption tells its own story:
   `[DISRUPTION] → [RECOVERY] → [EXTRACT_OK]`
5. Open the run folder (or the dashboard) for the summary and screenshots.

**Example — force the captcha gate on every detail page:**

```json
{
  "random_seed": 42,
  "random_popup":     { "enabled": false, "probability": 0.0 },
  "cookie_banner":    { "enabled": false, "probability": 0.0 },
  "server_500_error": { "enabled": false, "probability": 0.0 },
  "slow_response":    { "enabled": false, "probability": 0.0, "delay_seconds": 2 },
  "redirect":         { "enabled": false, "probability": 0.0 },
  "dom_changes":      { "enabled": false, "probability": 0.0 },
  "blocked_clicks":   { "enabled": false, "probability": 0.0 },
  "captcha": {
    "enabled": true,
    "probability": 1.0,
    "types": ["math_add", "math_sub", "math_mul", "color_box"]
  }
}
```

You will see the bot solve addition, subtraction, multiplication and "click the colored box"
challenges, verify each one by URL, and still finish 20/20.

**Recommended demo settings:**

| Scenario | Suggested probability | What you'll see |
|---|---|---|
| `captcha` | 1.0 | Variable challenges solved live |
| `server_500_error` | 0.3 | Retry with exponential backoff, then success |
| `redirect` | 0.5 | Detour detected, routed back to target |
| `blocked_clicks` | 1.0 | Sticky ad removed, pagination continues |
| all enabled | gauntlet values | The full chaos run (or just run `pytest`) |

---

## Understanding run artifacts

Every run creates `runs/<run_id>/`:

| File | Contents |
|---|---|
| `bot.log` | Human-readable tagged log (`[DISRUPTION]`, `[RECOVERY]`, `[RETRY]`, `[EXTRACT_OK]`…) |
| `events.jsonl` | One JSON object per event — machine-readable input for the dashboard |
| `summary.json` | Final report: status, items expected/extracted, missing items, disruption counts, retries, duration |
| `results.json` | The extracted data |
| `screenshots/` | Automatic evidence for every unexpected state |

---

## Known limitations

- The cookie banner is **stateless** — it re-appears on every page load (deliberately harsher
  than most real sites); the bot re-clears it each time.
- The captcha is intentionally machine-readable — it is a simulation for exercising the
  detect → solve → verify → resume pattern. Real captchas are never bypassed.
- Captcha "verified" state travels as a query parameter, not a persisted session.
- Extraction is fixed to the five car fields; the workflow is single-threaded.
- The sandbox runs on Flask's development server — fine for a lab rig, not for production.
- HTTP 429 rate limiting is designed but not yet implemented (listed as stretch work in
  `docs/SCENARIOS.md`).

## Ethics note

Everything here automates a system I own, running on localhost. The techniques are for
resilient automation of authorized systems only — never for bypassing real CAPTCHAs or
anti-bot protections on third-party sites.

---

## Documentation

- [`docs/SCENARIOS.md`](docs/SCENARIOS.md) — the scenario coverage matrix (core deliverable)
- [`docs/PLANNING.md`](docs/PLANNING.md) — spec and architecture from week 1
- [`docs/AI_LOG.md`](docs/AI_LOG.md) — how AI assistance was used, critically

## Demo video

*(3–5 minute walkthrough: two scenarios triggered live and survived — link coming soon)*

## Requirements

Python 3.10+ · `flask` · `playwright` · `pytest` · `pytest-timeout` (see `requirements.txt`)