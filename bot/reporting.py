"""Structured reporting: readable console log + machine-readable events + summary.

Every run gets its own folder:
    runs/<run_id>/bot.log          human-readable, tagged log
    runs/<run_id>/events.jsonl     one JSON object per event  -> dashboard input
    runs/<run_id>/summary.json     final stats                -> dashboard input
    runs/<run_id>/results.json     scraped data
    runs/<run_id>/screenshots/     evidence for every unexpected state
"""
import json
import logging
import os
from datetime import datetime

_REPORTER = None


class RunReporter:
    def __init__(self, root="runs"):
        self.run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run_dir = os.path.join(root, self.run_id)
        os.makedirs(os.path.join(self.run_dir, "screenshots"), exist_ok=True)
        self.log_path = os.path.join(self.run_dir, "bot.log")
        self.events_path = os.path.join(self.run_dir, "events.jsonl")
        self.summary_path = os.path.join(self.run_dir, "summary.json")
        self.results_path = os.path.join(self.run_dir, "results.json")
        self.started = datetime.now()
        self.disruptions = {}
        self.retries = {"navigation": 0, "extraction": 0}
        self.screenshots = []
        self.summary = None
        self._setup_logging()

    def _setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)-7s | %(message)s",
            datefmt="%H:%M:%S",
            handlers=[logging.FileHandler(self.log_path), logging.StreamHandler()],
            force=True,
        )

    # -- event streams ------------------------------------------------------
    def event(self, event_type, message, level=logging.INFO, **details):
        record = {"ts": datetime.now().isoformat(timespec="seconds"),
                  "event": event_type, "message": message, **details}
        with open(self.events_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
        logging.log(level, f"[{event_type:<13}] {message}")

    def disruption(self, scenario, message, **details):
        self.disruptions[scenario] = self.disruptions.get(scenario, 0) + 1
        self.event("DISRUPTION", f"({scenario}) {message}", level=logging.WARNING, **details)

    def screenshot(self, page, name):
        stamp = datetime.now().strftime("%H%M%S")
        filename = f"{name}_{stamp}.png"
        path = os.path.join(self.run_dir, "screenshots", filename)
        try:
            page.screenshot(path=path)
            self.screenshots.append(filename)
            self.event("SCREENSHOT", f"Evidence saved: {filename}")
        except Exception as exc:
            logging.warning(f"Screenshot failed: {exc}")
        return path

    # -- final summary --------------------------------------------------------
    def write_summary(self, status, items_expected, items_extracted, missing, pages_visited):
        duration = round((datetime.now() - self.started).total_seconds(), 1)
        self.summary = {
            "run_id": self.run_id,
            "started": self.started.isoformat(timespec="seconds"),
            "finished": datetime.now().isoformat(timespec="seconds"),
            "duration_s": duration,
            "status": status,                     # PASS / PARTIAL / FAIL
            "pages_visited": pages_visited,
            "items_expected": items_expected,
            "items_extracted": items_extracted,
            "missing_items": missing,
            "disruptions": self.disruptions,
            "disruptions_total": sum(self.disruptions.values()),
            "retries": self.retries,
            "screenshots": self.screenshots,
        }
        with open(self.summary_path, "w", encoding="utf-8") as f:
            json.dump(self.summary, f, indent=2)
        self.event("RUN_END",
                   f"status={status} extracted={items_extracted}/{items_expected} "
                   f"disruptions={self.summary['disruptions_total']} duration={duration}s")
        return self.summary


def get_reporter(root="runs"):
    global _REPORTER
    if _REPORTER is None:
        _REPORTER = RunReporter(root)
    return _REPORTER


# --- module-level helpers: safe to call even when no reporter exists -------
# (keeps pure unit tests side-effect free)
def event(event_type, message, level=logging.INFO, **details):
    if _REPORTER is not None:
        _REPORTER.event(event_type, message, level=level, **details)
    else:
        logging.log(level, f"[{event_type}] {message}")


def disruption(scenario, message, **details):
    if _REPORTER is not None:
        _REPORTER.disruption(scenario, message, **details)
    else:
        logging.warning(f"[DISRUPTION] ({scenario}) {message}")


def screenshot(page, name):
    if _REPORTER is not None:
        return _REPORTER.screenshot(page, name)
    return None


def bump_retry(kind):
    if _REPORTER is not None:
        _REPORTER.retries[kind] = _REPORTER.retries.get(kind, 0) + 1