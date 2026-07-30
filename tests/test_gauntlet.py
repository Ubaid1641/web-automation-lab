"""
Test the bot against all 4 chaos scenarios enabled simultaneously at 0.5 probability.
Runs the bot 3 times and asserts success each time.
Uses a separate chaos_test.json config file.
"""
import json
import subprocess
import time
import pytest
from pathlib import Path
from sandbox_site.app import app

# Use a separate chaos config for tests
TEST_CHAOS_FILE = Path("sandbox_site/chaos_test.json")
RUNS_DIR = Path("runs")
CARS_JSON = RUNS_DIR / "cars.json"
BOT_LOG = RUNS_DIR / "bot.log"


@pytest.fixture(scope="module")
def flask_server():
    """Start Flask server in background for all tests."""
    import threading
    
    def run_server():
        app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
    
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    time.sleep(2)  # Wait for server to start
    
    yield
    
    # Server cleanup happens automatically when process exits


@pytest.fixture(autouse=True)
def reset_state():
    """Reset state before each test run."""
    # Clean up previous run artifacts
    if CARS_JSON.exists():
        CARS_JSON.unlink()
    if BOT_LOG.exists():
        BOT_LOG.unlink()
    
    yield


def write_gauntlet_config():
    """Write chaos config with all 4 scenarios at 0.5 probability."""
    config = {
        "random_seed": 42,
        "random_popup": {"enabled": True, "probability": 0.5},
        "cookie_banner": {"enabled": True, "probability": 0.5},
        "server_500_error": {"enabled": True, "probability": 0.5},
        "simulated_captcha": {"enabled": True, "probability": 0.5},
        "captcha": {"enabled": False, "probability": 0},
        "slow_response": {"enabled": False, "probability": 0},
        "redirect": {"enabled": False, "probability": 0},
        "dom_changes": {"enabled": False, "probability": 0},
        "blocked_clicks": {"enabled": False, "probability": 0},
    }
    TEST_CHAOS_FILE.parent.mkdir(parents=True, exist_ok=True)
    TEST_CHAOS_FILE.write_text(json.dumps(config, indent=2))


def run_bot(run_number: int):
    """Run the bot and wait for completion."""
    import os
    env = os.environ.copy()
    env["PYTHONPATH"] = "/workspace"
    result = subprocess.run(
        ["python", "-m", "bot.run"],
        cwd="/workspace",
        capture_output=True,
        text=True,
        timeout=180,  # Longer timeout for gauntlet runs
        env=env
    )
    return result


def assert_successful_run(run_number: int):
    """Assert a single run was successful."""
    assert CARS_JSON.exists(), f"Run {run_number}: cars.json was not created"
    
    with open(CARS_JSON) as f:
        cars = json.load(f)
    
    assert len(cars) == 20, f"Run {run_number}: Expected 20 cars, got {len(cars)}"
    
    required_fields = ["url", "title", "price", "mileage", "condition", "description"]
    for i, car in enumerate(cars):
        for field in required_fields:
            assert field in car, f"Run {run_number}, Car {i} missing field: {field}"
        
        # Verify data looks reasonable
        assert car["title"] != "N/A", f"Run {run_number}, Car {i} has N/A title"
    
    assert BOT_LOG.exists(), f"Run {run_number}: bot.log was not created"
    log_content = BOT_LOG.read_text()
    assert "SUCCESS" in log_content or "success" in log_content, \
        f"Run {run_number}: Log does not indicate success"


class TestGauntlet:
    """Test bot against all chaos scenarios simultaneously."""
    
    def test_gauntlet_run_1(self, flask_server, reset_state):
        """First gauntlet run with all scenarios at 0.5 probability."""
        write_gauntlet_config()
        result = run_bot(1)
        assert_successful_run(1)
    
    def test_gauntlet_run_2(self, flask_server, reset_state):
        """Second gauntlet run with all scenarios at 0.5 probability."""
        write_gauntlet_config()
        result = run_bot(2)
        assert_successful_run(2)
    
    def test_gauntlet_run_3(self, flask_server, reset_state):
        """Third gauntlet run with all scenarios at 0.5 probability."""
        write_gauntlet_config()
        result = run_bot(3)
        assert_successful_run(3)
