"""Logging and screenshot utilities for the bot."""

import logging
from pathlib import Path

# Ensure runs directory exists
RUNS_DIR = Path(__file__).parent.parent / "runs"
RUNS_DIR.mkdir(exist_ok=True)

LOG_FILE = RUNS_DIR / "bot.log"

# Global logger instance
_logger = None


def get_logger():
    """Get the configured logger instance."""
    global _logger
    if _logger is None:
        _logger = setup_logging()
    return _logger


def setup_logging():
    """Configure logging to output to both console and file."""
    logger = logging.getLogger("bot")
    logger.setLevel(logging.INFO)

    # Clear any existing handlers
    logger.handlers.clear()

    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler
    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def take_screenshot(page, name: str):
    """Save a screenshot of the page to the runs directory.

    Args:
        page: Playwright Page object
        name: Name for the screenshot (without extension)
    """
    screenshot_path = RUNS_DIR / f"{name}.png"
    page.screenshot(path=str(screenshot_path))
    _logger = get_logger()
    if _logger:
        _logger.info(f"Screenshot saved: {screenshot_path}")
