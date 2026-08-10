import bot.config
import pytest
from playwright.sync_api import sync_playwright

from bot.workflow import run_workflow
from tests.chaos_helpers import (reset_chaos_config, enable_scenario,
                                 expected_item_count)

# Point the bot at the test server (read at call time by the new workflow).
bot.config.BASE_URL = "http://127.0.0.1:5001"


@pytest.mark.timeout(120)
def test_scenario_1_random_popup_always_on():
    reset_chaos_config()
    enable_scenario("random_popup", probability=1.0)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) == expected_item_count(), "popups lost items"
        finally:
            browser.close()
    reset_chaos_config()


@pytest.mark.timeout(120)
def test_scenario_2_cookie_banner_always_on():
    reset_chaos_config()
    enable_scenario("cookie_banner", probability=1.0)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        try:
            results = run_workflow(page)
            assert len(results) == expected_item_count(), "cookie banner lost items"
        finally:
            browser.close()
    reset_chaos_config()