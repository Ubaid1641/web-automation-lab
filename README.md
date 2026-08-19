# Resilient Web Automation Lab

A sandbox listing site with a configurable **chaos engine**, and a Playwright bot that completes its
full scraping workflow *despite* pop-ups, 500 errors, captchas, redirects, DOM drift and blocked clicks.

Built as an AI-assisted development internship project. Everything runs locally and free — the bot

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

## Run the bot

```bash
python3 -m bot.run
```


## Run the tests — one command

```bash
pytest
```

## Run the dashboard

```bash
python3 -m dashboard.app        # → http://127.0.0.1:5002
```

Auto-discovers every run folder: status badges, duration, disruption bars, event timeline,
scraped-data table, screenshot gallery and raw log. An auto-refresh toggle lets you watch a
run live.

## Documentation

- [`docs/SCENARIOS.md`](docs/SCENARIOS.md) — the scenario coverage matrix (core deliverable)
- [`docs/PLANNING.md`](docs/PLANNING.md) — spec and architecture from week 1
- [`docs/AI_LOG.md`](docs/AI_LOG.md) — how AI assistance was used, critically



## Requirements

Python 3.10+ · `flask` · `playwright` · `pytest` · `pytest-timeout` (see `requirements.txt`)
