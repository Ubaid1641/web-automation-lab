import json
import os

CHAOS_FILE = os.path.join("sandbox_site", "chaos.json")
ITEMS_FILE = os.path.join("sandbox_site", "data", "items.json")


def expected_item_count() -> int:
    """Source of truth for completeness checks (test-side, not bot-side)."""
    with open(ITEMS_FILE) as f:
        return len(json.load(f))


def reset_chaos_config():
    """Every scenario off; captcha carries the full type list."""
    config = {
        "random_seed": 42,
        "random_popup":   {"enabled": False, "probability": 0.0},
        "cookie_banner":  {"enabled": False, "probability": 0.0},
        "server_500_error": {"enabled": False, "probability": 0.0},
        "slow_response":  {"enabled": False, "probability": 0.0, "delay_seconds": 2},
        "redirect":       {"enabled": False, "probability": 0.0},
        "dom_changes":    {"enabled": False, "probability": 0.0},
        "blocked_clicks": {"enabled": False, "probability": 0.0},
        "captcha": {"enabled": False, "probability": 0.0,
                    "types": ["math_add", "math_sub", "math_mul", "color_box"]},
    }
    with open(CHAOS_FILE, "w") as f:
        json.dump(config, f, indent=2)


def enable_scenario(scenario_name: str, probability: float = 1.0):
    with open(CHAOS_FILE) as f:
        config = json.load(f)
    config[scenario_name]["enabled"] = True
    config[scenario_name]["probability"] = probability
    with open(CHAOS_FILE, "w") as f:
        json.dump(config, f, indent=2)


def set_captcha_types(types, probability: float = 0.5):
    """Force the captcha gate to use a specific challenge-type list."""
    with open(CHAOS_FILE) as f:
        config = json.load(f)
    config["captcha"] = {"enabled": True, "probability": probability, "types": types}
    with open(CHAOS_FILE, "w") as f:
        json.dump(config, f, indent=2)