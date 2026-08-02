import logging
import time
from bot.config import MAX_RETRIES, BACKOFF_FACTOR

def retry_on_server_error(func):
    def wrapper(*args, **kwargs):
        retries = 0
        while retries < MAX_RETRIES:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                error_str = str(e).lower()
                # Check for 500/503 or connection errors
                if any(code in error_str for code in ["500", "503", "net::err", "connection refused", "failed to fetch"]):
                    retries += 1
                    wait_time = (BACKOFF_FACTOR ** retries)
                    logging.warning(f"Server error detected. Retrying in {wait_time}s... (Attempt {retries}/{MAX_RETRIES})")
                    time.sleep(wait_time)
                else:
                    raise e
        raise Exception(f"Max retries ({MAX_RETRIES}) exceeded for server error.")
    return wrapper