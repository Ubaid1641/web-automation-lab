import logging
import os
from datetime import datetime

def setup_logging():
    os.makedirs('runs/screenshots', exist_ok=True)
    log_file = f"runs/bot_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return log_file

def take_screenshot(page, name="failure"):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    path = f"runs/screenshots/{name}_{timestamp}.png"
    page.screenshot(path=path)
    logging.info(f"Screenshot saved: {path}")
    return path