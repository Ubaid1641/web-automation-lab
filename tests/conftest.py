# tests/conftest.py
import pytest
import threading
import time
import json
import os
from sandbox_site.app import app

@pytest.fixture(scope="session", autouse=True)
def start_sandbox():
    """Starts the Flask app in a background thread for testing."""
    # Force a specific port for testing to avoid conflicts
    os.environ['FLASK_RUN_PORT'] = '5001' 
    
    def run_app():
        app.run(port=5001, use_reloader=False, debug=False)
        
    thread = threading.Thread(target=run_app, daemon=True)
    thread.start()
    time.sleep(2) # Give Flask a second to boot up
    yield
    # Thread will automatically die when pytest finishes (daemon=True)