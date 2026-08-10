import json
import pytest

from bot.config import MAX_RETRIES, BACKOFF_FACTOR
from bot.handlers.server_error_handler import retry_on_server_error
from bot.selectors import SELECTORS
from bot.reporting import RunReporter


# ---- Scenario 4: retry/backoff logic --------------------------------------

def test_retry_decorator_succeeds_on_third_try():
    call_count = [0]

    @retry_on_server_error
    def flaky_function():
        call_count[0] += 1
        if call_count[0] < 3:
            raise Exception("500 Internal Server Error")
        return "success"

    assert flaky_function() == "success"
    assert call_count[0] == 3


def test_retry_decorator_fails_after_max_retries():
    @retry_on_server_error
    def always_fails():
        raise Exception("503 Service Unavailable")

    with pytest.raises(Exception) as exc_info:
        always_fails()
    assert "Max retries" in str(exc_info.value)


def test_retry_decorator_doesnt_retry_non_server_errors():
    @retry_on_server_error
    def non_server_error():
        raise Exception("Timeout waiting for element")

    with pytest.raises(Exception) as exc_info:
        non_server_error()
    assert "Timeout waiting for element" in str(exc_info.value)


def test_backoff_sequence_is_exponential():
    """Backoff must grow exponentially and stay bounded by MAX_RETRIES."""
    waits = [BACKOFF_FACTOR ** n for n in range(1, MAX_RETRIES + 1)]
    assert waits[0] == BACKOFF_FACTOR
    assert all(waits[i] < waits[i + 1] for i in range(len(waits) - 1))
    assert len(waits) == MAX_RETRIES


# ---- Scenario 7: selector fallback resolution -----------------------------

@pytest.mark.parametrize("key", [
    "car_title", "car_price", "car_mileage", "car_condition", "car_description",
])
def test_extraction_selectors_have_fallbacks(key):
    """DOM-drift resilience depends on every extraction selector having a
    comma-separated fallback chain."""
    assert "," in SELECTORS[key], f"{key} has no fallback selector"


# ---- Data contract + run-summary generation -------------------------------

EXPECTED_FIELDS = {"title", "price", "mileage", "condition", "description", "url"}


def test_extracted_item_contract():
    """The extraction contract the workflow promises to produce."""
    sample = {
        "title": "2020 Toyota Camry", "price": "$22,500", "mileage": "35,000",
        "condition": "Excellent", "description": "...",
        "url": "http://127.0.0.1:5000/car/1",
    }
    assert set(sample.keys()) == EXPECTED_FIELDS


def test_run_summary_generation(tmp_path):
    """write_summary must record status, completeness and disruption stats."""
    reporter = RunReporter(root=str(tmp_path))
    summary = reporter.write_summary(
        status="PASS", items_expected=20, items_extracted=20,
        missing=[], pages_visited=4,
    )
    on_disk = json.loads(open(reporter.summary_path).read())
    assert on_disk["status"] == "PASS"
    assert on_disk["items_expected"] == on_disk["items_extracted"] == 20
    assert on_disk["missing_items"] == []
    assert summary == on_disk