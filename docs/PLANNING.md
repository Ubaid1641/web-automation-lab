# Resilient Web Automation Lab - Planning Document

## Project Spec
The Resilient Web Automation Lab includes two core components:
- **Used Cars Sandbox Site**: A Python/Flask-based web application for used car listings that provides configurable chaos scenarios.
- **Playwright Bot**: An automation script designed to navigate and interact with the sandbox site, demonstrating resilience to various disruptions.

## Architecture
The sandbox site uses a `chaos.json` configuration file to manage disruptions:
- **Toggle Control**: Each disruption (e.g., pop-ups, slow responses) has an `enabled` boolean flag to turn it on or off.
- **Random Mode**: A `random` boolean flag enables random disruption selection, with a `seed` value for reproducibility.
- **Scenario Parameters**: Each disruption supports additional parameters (e.g., pop-up content, delay duration for slow responses).

## Scenario List
1. **Pop-ups**: Bot waits for pop-up elements and closes them using explicit selectors before proceeding.
2. **Cookies**: Bot accepts or declines cookie banners using pre-defined selectors and waits for consent state.
3. **Captcha**: Bot detects captcha presence and waits or uses fallback logic if captcha cannot be solved programmatically.
4. **500 errors**: Bot implements retry logic with exponential backoff when encountering 500 status codes.
5. **Slow responses**: Bot configures flexible timeout settings and waits for elements to become interactable.
6. **Redirects**: Bot handles automatic and manual redirects by waiting for navigation events and target URLs.
7. **DOM changes**: Bot uses stable selectors, waits for DOM stabilization, and re-queries elements before interaction.
8. **Blocked clicks**: Bot verifies element interactability, uses JavaScript clicks as fallback, and scrolls elements into view.

## Risks
1. **Playwright Timeouts**: Mitigation: Use configurable timeout values, explicit waits for elements, and retry mechanisms.
2. **Selector Brittleness**: Mitigation: Prefer stable selectors (data-testid, unique attributes), implement selector fallbacks, and keep selectors maintainable.
3. **Non-Deterministic Behavior**: Mitigation: Use fixed seeds for random mode, capture screenshots on failures, and implement robust error logging.
