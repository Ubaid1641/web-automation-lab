"""Logging and screenshot utilities for the bot."""
import logging
from pathlib import Path
from datetime import datetime

RUNS_DIR = Path("runs")
RUNS_DIR.mkdir(exist_ok=True)


def setup_logging():
    """Configure logging to file and console."""
    logger = logging.getLogger("BotLogger")
    logger.setLevel(logging.DEBUG)

    # Clear existing handlers to avoid duplicates
    if logger.handlers:
        logger.handlers.clear()

    # File handler (DEBUG level)
    fh = logging.FileHandler(RUNS_DIR / "bot.log", mode='a')
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(fh)

    # Console handler (INFO level)
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(ch)

    return logger


def get_logger():
    """Get the bot logger instance."""
    return logging.getLogger("BotLogger")


def take_screenshot(page, name: str):
    """Take a screenshot and save it to runs directory."""
    logger = get_logger()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{name}_{timestamp}.png"
    path = RUNS_DIR / filename

    try:
        page.screenshot(path=str(path), full_page=False)
        logger.info(f"Screenshot saved: {filename}")
        return str(path)
    except Exception as e:
        logger.error(f"Failed to save screenshot {filename}: {e}")
        return None


def log_summary(total_cars: int, status: str, error: str = None):
    """Log a run summary at the end of execution."""
    logger = get_logger()
    logger.info("=" * 50)
    logger.info("RUN SUMMARY")
    logger.info(f"Total cars scraped: {total_cars}")
    logger.info(f"Status: {status}")
    if error:
        logger.error(f"Error: {error}")
    logger.info("=" * 50)
