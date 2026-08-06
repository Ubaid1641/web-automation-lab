import logging
import time

from bot import reporting
from bot.config import MAX_RETRIES, BACKOFF_FACTOR

RETRYABLE_MARKERS = ("500", "503", "net::err", "connection refused", "failed to fetch")


def retry_on_server_error(func):
    """Retry with exponential backoff — only on server/connection errors.

    Anything else is re-raised immediately (never swallow unrelated bugs).
    """
    def wrapper(*args, **kwargs):
        retries = 0
        while True:
            try:
                return func(*args, **kwargs)
            except Exception as exc:
                text = str(exc).lower()
                if not any(marker in text for marker in RETRYABLE_MARKERS):
                    raise
                retries += 1
                reporting.disruption("server_500_error", f"Server/connection error: {exc}")
                if retries >= MAX_RETRIES:
                    raise Exception(f"Max retries ({MAX_RETRIES}) exceeded for server error.") from exc
                wait_time = BACKOFF_FACTOR ** retries
                reporting.bump_retry("navigation")
                reporting.event("RETRY", f"Navigation retry {retries}/{MAX_RETRIES} in {wait_time}s",
                                level=logging.WARNING)
                time.sleep(wait_time)
    return wrapper