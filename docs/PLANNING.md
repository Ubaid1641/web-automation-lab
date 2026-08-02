# Project Planning

## Project Overview
A resilient web automation lab demonstrating an automation bot that survives real-world disruptions on a chaos-engineered sandbox site.

## Scenario List (8 Core)
1. Random pop-up/modal
2. Cookie/consent banner
3. Simulated captcha gate
4. Site down/server errors (500/503)
5. Slow responses/timeouts
6. Unexpected redirection
7. DOM change/selector drift
8. Blocked/intercepted clicks

## Architecture

### Sandbox Site
- Flask server with chaos middleware
- `chaos.json` controls scenario toggles and probabilities
- Random seed for reproducibility
- Templates for listing, detail, popup, captcha, promo, and alternate layout

### Automation Bot
- Playwright-based (Chromium)
- Modular handlers in `bot/handlers/`
- Centralized selectors with CSS fallback chains
- Retry decorator with exponential backoff
- Structured logging and screenshot capture

## Key Design Decisions
- Centralized selectors for maintainability
- One handler per scenario for clean separation
- Explicit waits instead of fixed sleeps
- JavaScript evaluation for removing obstructions
- Reproducible chaos via random seed

## Risks & Mitigations
| Risk | Mitigation |
|------|-----------|
| Bot hangs on slow responses | Explicit timeouts on all waits |
| Selectors break with DOM drift | CSS fallback chains |
| 500 errors crash bot | Retry decorator with backoff |
| Popups block interactions | Global popup watcher |
| Tests take too long | pytest-timeout on all tests |