"""
Logging and screenshot utilities for the bot.
"""
import logging
import os
from datetime import datetime
from pathlib import Path

# Ensure the runs directory exists
RUNS_DIR = Path("runs")
RUNS_DIR.mkdir(exist_ok=True)

LOG_FILE = RUNS_DIR / "bot.log"

def setup_logging():
    """
    Configures Python logging to write to both console and a file.
    Format includes timestamp, level, and message.
    """
    # Create a custom logger
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)  # Set root logger level
    
    # Clear any existing handlers to avoid duplicates
    if logger.hasHandlers():
        logger.handlers.clear()

    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File Handler
    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    logging.info("Logging initialized successfully.")


def log_action(message: str):
    """
    Logs an informational message about a bot action.
    """
    logging.info(f"ACTION: {message}")


def log_error(message: str):
    """
    Logs an error message.
    """
    logging.error(f"ERROR: {message}")


def log_warning(message: str):
    """
    Logs a warning message.
    """
    logging.warning(f"WARNING: {message}")


def take_screenshot(page, name: str):
    """
    Takes a screenshot of the current page and saves it in the runs/ directory.
    
    Args:
        page: The Playwright page object.
        name: A descriptive name for the screenshot (no extension needed).
    """
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.png"
        filepath = RUNS_DIR / filename
        
        page.screenshot(path=str(filepath), full_page=False)
        logging.info(f"Screenshot saved: {filepath}")
        return str(filepath)
    except Exception as e:
        logging.error(f"Failed to take screenshot '{name}': {e}")
        return None
