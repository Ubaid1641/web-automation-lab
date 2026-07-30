"""
Test individual chaos scenarios in isolation.
Each test forces ONE scenario to probability 1.0 and verifies:
- runs/cars.json contains exactly 20 cars with correct data
- runs/bot.log contains evidence the handler fired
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
    """Reset state before each test."""
    # Clean up previous run artifacts
    if CARS_JSON.exists():
        CARS_JSON.unlink()
    if BOT_LOG.exists():
        BOT_LOG.unlink()
    
    yield
    
    # Cleanup after test (optional - keep for debugging)


def write_chaos_config(config: dict):
    """Write chaos config to test file."""
    # Use sandbox_site directory for the test config
    TEST_CHAOS_FILE.parent.mkdir(parents=True, exist_ok=True)
    TEST_CHAOS_FILE.write_text(json.dumps(config, indent=2))


def run_bot():
    """Run the bot and wait for completion."""
    import os
    env = os.environ.copy()
    env["PYTHONPATH"] = "/workspace"
    result = subprocess.run(
        ["python", "-m", "bot.run"],
        cwd="/workspace",
        capture_output=True,
        text=True,
        timeout=120,
        env=env
    )
    return result


def assert_cars_json():
    """Assert cars.json has exactly 20 cars with required fields."""
    assert CARS_JSON.exists(), "cars.json was not created"
    
    with open(CARS_JSON) as f:
        cars = json.load(f)
    
    assert len(cars) == 20, f"Expected 20 cars, got {len(cars)}"
    
    required_fields = ["url", "title", "price", "mileage", "condition", "description"]
    for i, car in enumerate(cars):
        for field in required_fields:
            assert field in car, f"Car {i} missing field: {field}"
        
        # Verify data looks reasonable
        assert car["title"] != "N/A", f"Car {i} has N/A title"
        assert "$" in str(car["price"]) or car["price"] == "N/A", f"Car {i} price format issue"


def assert_log_contains(pattern: str):
    """Assert bot.log contains a specific pattern."""
    assert BOT_LOG.exists(), "bot.log was not created"
    
    log_content = BOT_LOG.read_text()
    assert pattern.lower() in log_content.lower(), f"Log does not contain '{pattern}'"


class TestPopupScenario:
    """Test random_popup scenario in isolation."""
    
    def test_popup_handler_fires(self, flask_server, reset_state):
        """Force popup on every page load, verify handler dismisses it."""
        config = {
            "random_seed": 42,
            "random_popup": {"enabled": True, "probability": 1.0},
            "cookie_banner": {"enabled": False, "probability": 0},
            "server_500_error": {"enabled": False, "probability": 0},
            "simulated_captcha": {"enabled": False, "probability": 0},
            "captcha": {"enabled": False, "probability": 0},
            "slow_response": {"enabled": False, "probability": 0},
            "redirect": {"enabled": False, "probability": 0},
            "dom_changes": {"enabled": False, "probability": 0},
            "blocked_clicks": {"enabled": False, "probability": 0},
        }
        write_chaos_config(config)
        
        result = run_bot()
        
        assert_cars_json()
        assert_log_contains("popup")


class TestCookieScenario:
    """Test cookie_banner scenario in isolation."""
    
    def test_cookie_handler_fires(self, flask_server, reset_state):
        """Force cookie banner on every page load, verify handler accepts it."""
        config = {
            "random_seed": 42,
            "random_popup": {"enabled": False, "probability": 0},
            "cookie_banner": {"enabled": True, "probability": 1.0},
            "server_500_error": {"enabled": False, "probability": 0},
            "simulated_captcha": {"enabled": False, "probability": 0},
            "captcha": {"enabled": False, "probability": 0},
            "slow_response": {"enabled": False, "probability": 0},
            "redirect": {"enabled": False, "probability": 0},
            "dom_changes": {"enabled": False, "probability": 0},
            "blocked_clicks": {"enabled": False, "probability": 0},
        }
        write_chaos_config(config)
        
        result = run_bot()
        
        assert_cars_json()
        assert_log_contains("cookie")


class TestCaptchaScenario:
    """Test simulated_captcha scenario in isolation."""
    
    def test_captcha_handler_fires(self, flask_server, reset_state):
        """Force captcha on every navigation, verify handler solves it."""
        config = {
            "random_seed": 42,
            "random_popup": {"enabled": False, "probability": 0},
            "cookie_banner": {"enabled": False, "probability": 0},
            "server_500_error": {"enabled": False, "probability": 0},
            "simulated_captcha": {"enabled": True, "probability": 1.0},
            "captcha": {"enabled": False, "probability": 0},
            "slow_response": {"enabled": False, "probability": 0},
            "redirect": {"enabled": False, "probability": 0},
            "dom_changes": {"enabled": False, "probability": 0},
            "blocked_clicks": {"enabled": False, "probability": 0},
        }
        write_chaos_config(config)
        
        result = run_bot()
        
        assert_cars_json()
        assert_log_contains("captcha")
        # Should also log which challenge type was encountered
        assert_log_contains("challenge type")


class TestServerErrorScenario:
    """Test server_500_error scenario in isolation."""
    
    def test_error_handler_retries(self, flask_server, reset_state):
        """Force 500 errors, verify retry handler recovers."""
        config = {
            "random_seed": 42,
            "random_popup": {"enabled": False, "probability": 0},
            "cookie_banner": {"enabled": False, "probability": 0},
            "server_500_error": {"enabled": True, "probability": 1.0},
            "simulated_captcha": {"enabled": False, "probability": 0},
            "captcha": {"enabled": False, "probability": 0},
            "slow_response": {"enabled": False, "probability": 0},
            "redirect": {"enabled": False, "probability": 0},
            "dom_changes": {"enabled": False, "probability": 0},
            "blocked_clicks": {"enabled": False, "probability": 0},
        }
        write_chaos_config(config)
        
        result = run_bot()
        
        assert_cars_json()
        assert_log_contains("error")
        assert_log_contains("retry")
