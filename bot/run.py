import logging
import sys

from playwright.sync_api import sync_playwright

from bot import reporting
from bot.workflow import run_workflow


def main():
    rep = reporting.get_reporter()
    logging.info(f"Bot starting — run id: {rep.run_id}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_context().new_page()
        try:
            run_workflow(page, rep)
        except Exception as exc:
            logging.error(f"Workflow crashed: {exc}")
            rep.screenshot(page, "fatal_error")
            rep.write_summary("FAIL", 0, 0, [], 0)
            browser.close()
            sys.exit(1)
        browser.close()

    logging.info(f"All artifacts saved to {rep.run_dir}")
    status = rep.summary["status"]
    if status == "FAIL":
        sys.exit(1)
    if status == "PARTIAL":
        sys.exit(2)  # data loss is not a clean pass


if __name__ == "__main__":
    main()