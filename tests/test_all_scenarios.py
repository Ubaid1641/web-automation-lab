import json
import bot.config
import pytest
from playwright.sync_api import sync_playwright

from bot.workflow import run_workflow
from tests.chaos_helpers import (reset_chaos_config, enable_scenario,
                                 set_captcha_types, expected_item_count,
                                 CHAOS_FILE)

# Point the bot at the test server (read at call time by the new workflow).
bot.config.BASE_URL = "http://127.0.0.1:5001"


# (scenario, probability) — one forced run per core scenario.
SCENARIO_CASES = [
    ("random_popup",     0.30),
    ("cookie_banner",    0.80),
    ("captcha",          0.30),
    ("server_500_error", 0.20),
    ("slow_response",    0.25),
    ("redirect",         0.20),
    ("dom_changes",      0.30),
    ("blocked_clicks",   0.25),
]


@pytest.mark.timeout(120)
@pytest.mark.parametrize("scenario,probability", SCENARIO_CASES)
def test_scenario_completes_with_correct_data(scenario, probability):
    reset_chaos_config()
    enable_scenario(scenario, probability=probability)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) == expected_item_count(), f"{scenario} lost items"
        finally:
            browser.close()
    reset_chaos_config()


@pytest.mark.timeout(120)
def test_scenario_3b_captcha_color_box_only():
    """The 'click the colored box' challenge must not lose any item."""
    reset_chaos_config()
    set_captcha_types(["color_box"], probability=0.5)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) == expected_item_count(), "color captcha lost items"
        finally:
            browser.close()
    reset_chaos_config()


@pytest.mark.timeout(180)
def test_chaos_gauntlet_all_scenarios():
    """End-to-end proof: every scenario on, random mode, fixed seed."""
    reset_chaos_config()
    with open(CHAOS_FILE) as f:
        config = json.load(f)

    config["random_popup"]     = {"enabled": True, "probability": 0.15}
    config["cookie_banner"]    = {"enabled": True, "probability": 0.8}
    config["server_500_error"] = {"enabled": True, "probability": 0.10}
    config["slow_response"]    = {"enabled": True, "probability": 0.15, "delay_seconds": 2}
    config["redirect"]         = {"enabled": True, "probability": 0.10}
    config["dom_changes"]      = {"enabled": True, "probability": 0.20}
    config["blocked_clicks"]   = {"enabled": True, "probability": 0.15}
    config["captcha"]          = {"enabled": True, "probability": 0.20,
                                  "types": ["math_add", "math_sub", "math_mul", "color_box"]}
    config["random_seed"] = 42

    with open(CHAOS_FILE, "w") as f:
        json.dump(config, f, indent=2)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) == expected_item_count(), "gauntlet lost items"
        finally:
            browser.close()
    reset_chaos_config()