import json
import pytest
import bot.config
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bot.workflow import run_workflow

bot.config.BASE_URL = "http://127.0.0.1:5001"
CHAOS_FILE = "sandbox_site/chaos.json"

def reset_chaos_config():
    """Reset all scenarios to disabled."""
    config = {
        "random_seed": 42,
        "random_popup": {"enabled": False, "probability": 0.0},
        "cookie_banner": {"enabled": False, "probability": 0.0},
        "server_500_error": {"enabled": False, "probability": 0.0},
        "slow_response": {"enabled": False, "probability": 0.0, "delay_seconds": 3},
        "redirect": {"enabled": False, "probability": 0.0},
        "dom_changes": {"enabled": False, "probability": 0.0},
        "blocked_clicks": {"enabled": False, "probability": 0.0},
        "captcha": {"enabled": False, "probability": 0.0}
    }
    with open(CHAOS_FILE, 'w') as f:
        json.dump(config, f, indent=2)

def enable_scenario(scenario_name, probability=1.0):
    """Enable a specific scenario at given probability."""
    with open(CHAOS_FILE, 'r') as f:
        config = json.load(f)
    config[scenario_name]['enabled'] = True
    config[scenario_name]['probability'] = probability
    with open(CHAOS_FILE, 'w') as f:
        json.dump(config, f, indent=2)

@pytest.mark.timeout(60)  # Each test must complete within 60 seconds
def test_scenario_1_random_popup():
    """Test that bot survives random popups."""
    reset_chaos_config()
    enable_scenario('random_popup', probability=1.0)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) > 0, "Bot failed with random popups enabled"
            print(f"✓ Scenario 1 passed: Extracted {len(results)} items")
        finally:
            browser.close()
    reset_chaos_config()

# Add @pytest.mark.timeout(60) to ALL other test functions too
@pytest.mark.timeout(60)
def test_scenario_2_cookie_banner():
    """Test that bot handles cookie banner."""
    reset_chaos_config()
    enable_scenario('cookie_banner', probability=1.0)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) > 0, "Bot failed with cookie banner enabled"
            print(f"✓ Scenario 2 passed: Extracted {len(results)} items")
        finally:
            browser.close()
    reset_chaos_config()

# ... continue for all other tests, adding @pytest.mark.timeout(60) to each