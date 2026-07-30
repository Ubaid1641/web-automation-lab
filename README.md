# Resilient Web Automation Lab

A production-grade web scraping bot built with **Python** and **Playwright**, designed to navigate a simulated e-commerce site ("Chaos Sandbox") while handling real-world web obstacles. The bot demonstrates resilience against pop-ups, cookie banners, simulated CAPTCHAs, server instability, and dynamic pagination.

## 🚀 Features

- **Automatic Obstacle Handling**:
  - 🍪 **Cookie Banners**: Detects and accepts immediately after page load.
  - 📬 **Pop-ups**: Dismisses newsletter/modal popups before interactions.
  - 🤖 **Simulated CAPTCHAs**: Detects checkbox challenges, solves them, and continues seamlessly.
  - 💥 **Server Errors**: Implements exponential backoff retry logic (2s, 4s, 8s) for network failures or 500 errors.
- **Smart Pagination**: Automatically traverses multi-page listings until no "Next" button is found.
- **Structured Output**: Saves extracted data to `runs/cars.json` with detailed logging and error screenshots.
- **No Hardcoded Waits**: Uses Playwright's explicit waits (`wait_for_selector`) for maximum stability.

## 📂 Project Structure

```text
web-automation-lab/
├── bot/
│   ├── handlers/          # Resilience modules
│   │   ├── cookie_handler.py
│   │   ├── popup_handler.py
│   │   ├── captcha_handler.py
│   │   └── error_handler.py
│   ├── selectors.py       # Centralized CSS selectors
│   ├── reporting.py       # Logging and screenshot utilities
│   └── run.py             # Main entry point
├── sandbox_site/          # Flask target app with chaos injection
│   ├── app.py
│   ├── chaos.json         # Configure chaos scenarios
│   └── templates/
├── runs/                  # Generated output
│   ├── cars.json          # Scraped data
│   ├── bot.log            # Execution logs
│   └── *.png              # Error screenshots
├── requirements.txt
└── README.md
```

## 🛠️ Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/Ubaid1641/web-automation-lab
   cd web-automation-lab
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   python -m playwright install chromium
   ```
   *(On Linux, you may also need: `python -m playwright install-deps chromium`)*

3. **Start the Sandbox Server**
   Open a terminal and run:
   ```bash
   cd sandbox_site
   python3 app.py
   ```
   Keep this running. The site will be available at `http://127.0.0.1:5000`.

4. **Run the Bot**
   Open a **new terminal** window and run:
   ```bash
   python3 -m bot.run
   ```

   A Chromium browser window will open, navigate the site, handle obstacles, and save results to `runs/cars.json`.

## ⚙️ Configuration

### Chaos Injection
Edit `sandbox_site/chaos.json` to toggle obstacles:

```json
{
  "simulated_captcha": {
    "enabled": true,
    "probability": 0.2
  },
  "server_errors": {
    "enabled": true,
    "probability": 0.1
  }
}
```

- Set `enabled: false` to test the "happy path".
- Adjust `probability` (0.0–1.0) to increase difficulty.

## 📊 Output

After a successful run, check the `runs/` directory:
- **`cars.json`**: List of all scraped car details (Title, Price, Mileage, Condition, Description).
- **`bot.log`**: Timestamped logs of every action and decision.
- **Screenshots**: Automatically saved if errors occur (e.g., `error_retry_1_*.png`).

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Browser doesn't launch | Run `python -m playwright install chromium`. On headless servers, enable X11 or set `headless=True` in `bot/run.py`. |
| Connection Refused | Ensure the Flask server (`python3 app.py`) is running on port 5000. |
| Timeout Errors | Check `runs/bot.log`. Increase timeout values in `bot/run.py` if the site is slow. |
| 0 Cars Scraped | Verify selectors in `bot/selectors.py` match the HTML in `sandbox_site/templates/`. |

## 🤝 Contributing

This is a demonstration project. Feel free to extend handlers for more complex scenarios (e.g., image CAPTCHAs, fingerprinting evasion).

---

*Built with ❤️ using Python & Playwright*
