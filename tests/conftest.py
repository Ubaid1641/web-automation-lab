import socket
import threading
import time
import pytest


def _port_open(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1)
        return s.connect_ex((host, port)) == 0


def _wait_for_server(host: str, port: int, timeout: float = 15.0):
    """Poll until the sandbox server accepts connections."""
    start = time.time()
    while time.time() - start < timeout:
        if _port_open(host, port):
            return True
        time.sleep(0.2)
    return False


@pytest.fixture(scope="session", autouse=True)
def start_sandbox():
    """Start the Flask sandbox on port 5001 for the whole test session."""
    from sandbox_site.app import app

    thread = threading.Thread(
        target=lambda: app.run(host="127.0.0.1", port=5001,
                               use_reloader=False, debug=False),
        daemon=True,
    )
    thread.start()

    if not _wait_for_server("127.0.0.1", 5001):
        raise RuntimeError("Sandbox server did not start on port 5001")
    yield