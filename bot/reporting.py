import logging
import os
from datetime import datetime

# Ensure runs directory exists
RUNS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs")
os.makedirs(RUNS_DIR, exist_ok=True)

# Set up logging
logger = logging.getLogger("web_automation_bot")
logger.setLevel(logging.DEBUG)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
console_handler.setFormatter(console_formatter)

# File handler
log_file_path = os.path.join(RUNS_DIR, "bot.log")
file_handler = logging.FileHandler(log_file_path)
file_handler.setLevel(logging.DEBUG)
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)

# Add handlers
if not logger.handlers:
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)


def take_screenshot(page, name):
    """Save a screenshot to the runs directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    screenshot_path = os.path.join(RUNS_DIR, f"{name}_{timestamp}.png")
    page.screenshot(path=screenshot_path)
    logger.info(f"Screenshot saved: {screenshot_path}")
    return screenshot_path
