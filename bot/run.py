import sys
import logging
from playwright.sync_api import sync_playwright
from bot.workflow import run_workflow
from bot.reporting import setup_logging, take_screenshot

def main():
    log_file = setup_logging()
    logging.info("Bot starting...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        try:
            results = run_workflow(page)
            logging.info(f"Workflow finished successfully. Extracted {len(results)} items.")
        except Exception as e:
            logging.error(f"Workflow failed: {e}")
            take_screenshot(page, "fatal_error")
            sys.exit(1)
        finally:
            browser.close()
            
    logging.info(f"Log saved to {log_file}")

if __name__ == "__main__":
    main()