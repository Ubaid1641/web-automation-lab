# tests/test_all_scenarios.py
import json
import pytest
import bot.config
from playwright.sync_api import sync_playwright
from bot.workflow import run_workflow

bot.config.BASE_URL = "http://127.0.0.1:5001"
CHAOS_FILE = "sandbox_site/chaos.json"

def reset_chaos_config():
    config = {
        "random_seed": 42,
        "random_popup": {"enabled": False, "probability": 0.0},
        "cookie_banner": {"enabled": False, "probability": 0.0},
        "server_500_error": {"enabled": False, "probability": 0.0},
        "slow_response": {"enabled": False, "probability": 0.0, "delay_seconds": 2},
        "redirect": {"enabled": False, "probability": 0.0},
        "dom_changes": {"enabled": False, "probability": 0.0},
        "blocked_clicks": {"enabled": False, "probability": 0.0},
        "captcha": {"enabled": False, "probability": 0.0,
                    "types": ["math_add", "math_sub", "math_mul", "color_box"]}
    }
    with open(CHAOS_FILE, 'w') as f:
        json.dump(config, f, indent=2)


def expected_item_count():
    with open("sandbox_site/data/items.json") as f:
        return len(json.load(f))


@pytest.mark.timeout(120)
def test_scenario_3a_captcha_math_all_ops():
    """Bot must survive +, - and × captchas WITHOUT losing any item."""
    reset_chaos_config()
    enable_scenario("captcha", probability=0.5)   # uses the 3 math types from reset
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) == expected_item_count(), "Math captcha variants lost items"
        finally:
            browser.close()
    reset_chaos_config()


@pytest.mark.timeout(120)
def test_scenario_3b_captcha_color_box():
    """Bot must solve the 'click the colored box' captcha WITHOUT losing items."""
    reset_chaos_config()
    with open(CHAOS_FILE) as f:
        cfg = json.load(f)
    cfg["captcha"] = {"enabled": True, "probability": 0.5, "types": ["color_box"]}
    with open(CHAOS_FILE, 'w') as f:
        json.dump(cfg, f, indent=2)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) == expected_item_count(), "Color captcha lost items"
        finally:
            browser.close()
    reset_chaos_config()

def enable_scenario(scenario_name, probability=0.3):
    """Enable a specific scenario at given probability."""
    with open(CHAOS_FILE, 'r') as f:
        config = json.load(f)
    config[scenario_name]['enabled'] = True
    config[scenario_name]['probability'] = probability
    with open(CHAOS_FILE, 'w') as f:
        json.dump(config, f, indent=2)

@pytest.mark.timeout(60)
def test_scenario_1_random_popup():
    """Test that bot survives random popups at 30% probability."""
    reset_chaos_config()
    enable_scenario('random_popup', probability=0.3)
    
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

@pytest.mark.timeout(60)
def test_scenario_2_cookie_banner():
    """Test that bot handles cookie banner at 80% probability."""
    reset_chaos_config()
    enable_scenario('cookie_banner', probability=0.8)
    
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

@pytest.mark.timeout(60)
def test_scenario_3_captcha():
    """Test that bot solves simulated captcha at 30% probability."""
    reset_chaos_config()
    enable_scenario('captcha', probability=0.3)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) > 0, "Bot failed with captcha enabled"
            print(f"✓ Scenario 3 passed: Extracted {len(results)} items")
        finally:
            browser.close()
    reset_chaos_config()

@pytest.mark.timeout(60)
def test_scenario_4_server_errors():
    """Test that bot retries on 500 errors at 20% probability."""
    reset_chaos_config()
    enable_scenario('server_500_error', probability=0.2)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) > 0, "Bot failed to recover from 500 errors"
            print(f"✓ Scenario 4 passed: Extracted {len(results)} items")
        finally:
            browser.close()
    reset_chaos_config()

@pytest.mark.timeout(60)
def test_scenario_5_slow_responses():
    """Test that bot handles slow page loads at 25% probability."""
    reset_chaos_config()
    enable_scenario('slow_response', probability=0.25)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) > 0, "Bot failed with slow responses enabled"
            print(f"✓ Scenario 5 passed: Extracted {len(results)} items")
        finally:
            browser.close()
    reset_chaos_config()

@pytest.mark.timeout(60)
def test_scenario_6_redirect():
    """Test that bot handles unexpected redirects at 20% probability."""
    reset_chaos_config()
    enable_scenario('redirect', probability=0.2)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) > 0, "Bot failed with redirects enabled"
            print(f"✓ Scenario 6 passed: Extracted {len(results)} items")
        finally:
            browser.close()
    reset_chaos_config()

@pytest.mark.timeout(60)
def test_scenario_7_dom_drift():
    """Test that bot handles alternate layouts at 30% probability."""
    reset_chaos_config()
    enable_scenario('dom_changes', probability=0.3)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) > 0, "Bot failed with DOM drift enabled"
            print(f"✓ Scenario 7 passed: Extracted {len(results)} items")
        finally:
            browser.close()
    reset_chaos_config()

@pytest.mark.timeout(60)
def test_scenario_8_blocked_clicks():
    """Test that bot removes sticky ad obstructions at 25% probability."""
    reset_chaos_config()
    enable_scenario('blocked_clicks', probability=0.25)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) > 0, "Bot failed with blocked clicks enabled"
            print(f"✓ Scenario 8 passed: Extracted {len(results)} items")
        finally:
            browser.close()
    reset_chaos_config()

@pytest.mark.timeout(90)
def test_chaos_gauntlet_all_scenarios():
    """The ultimate test: all scenarios enabled at realistic probabilities."""
    reset_chaos_config()
    
    with open(CHAOS_FILE, 'r') as f:
        config = json.load(f)
    
    # Enable all scenarios with realistic probabilities
    config['random_popup']['enabled'] = True
    config['random_popup']['probability'] = 0.15
    
    config['cookie_banner']['enabled'] = True
    config['cookie_banner']['probability'] = 0.8
    
    config['server_500_error']['enabled'] = True
    config['server_500_error']['probability'] = 0.1
    
    config['slow_response']['enabled'] = True
    config['slow_response']['probability'] = 0.15
    
    config['redirect']['enabled'] = True
    config['redirect']['probability'] = 0.1
    
    config['dom_changes']['enabled'] = True
    config['dom_changes']['probability'] = 0.2
    
    config['blocked_clicks']['enabled'] = True
    config['blocked_clicks']['probability'] = 0.15
    
    config['captcha']['enabled'] = True
    config['captcha']['probability'] = 0.2
    
    config['random_seed'] = 42
    
    with open(CHAOS_FILE, 'w') as f:
        json.dump(config, f, indent=2)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) > 0, "Gauntlet failed: bot couldn't survive all chaos"
            print(f"✓ Gauntlet passed! Extracted {len(results)} items through realistic chaos")
        finally:
            browser.close()
    
    reset_chaos_config()