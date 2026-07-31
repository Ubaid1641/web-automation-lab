import logging
import os
from pathlib import Path
from datetime import datetime

RUNS_DIR = Path("runs")
RUNS_DIR.mkdir(exist_ok=True)

def setup_logging():
    logger = logging.getLogger("BotLogger")
    logger.setLevel(logging.DEBUG)
    
    if not logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        
        fh = logging.FileHandler(RUNS_DIR / "bot.log")
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(formatter)
        logger.addHandler(fh)
        
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        ch.setFormatter(formatter)
        logger.addHandler(ch)
    
    return logger

def get_logger():
    return logging.getLogger("BotLogger")

async def take_screenshot(page, name):
    logger = get_logger()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{name}_{timestamp}.png"
    path = RUNS_DIR / filename
    
    try:
        await page.screenshot(path=str(path), full_page=False)
        logger.info(f"Screenshot saved: {filename}")
    except Exception as e:
        logger.error(f"Failed to save screenshot {filename}: {e}")