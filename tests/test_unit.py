# tests/test_unit.py
import pytest
from bot.handlers.server_error_handler import retry_on_server_error

def test_retry_decorator_succeeds_on_third_try():
    """Test that retry decorator works with exponential backoff."""
    call_count = [0]
    
    @retry_on_server_error
    def flaky_function():
        call_count[0] += 1
        if call_count[0] < 3:
            raise Exception("500 Internal Server Error")
        return "success"
    
    result = flaky_function()
    assert result == "success"
    assert call_count[0] == 3

def test_retry_decorator_fails_after_max_retries():
    """Test that retry decorator gives up after MAX_RETRIES."""
    @retry_on_server_error
    def always_fails():
        raise Exception("503 Service Unavailable")
    
    with pytest.raises(Exception) as exc_info:
        always_fails()
    
    assert "Max retries" in str(exc_info.value)

def test_retry_decorator_doesnt_retry_non_server_errors():
    """Test that retry decorator only retries on server errors."""
    @retry_on_server_error
    def non_server_error():
        raise Exception("Timeout waiting for element")
    
    with pytest.raises(Exception) as exc_info:
        non_server_error()
    
    assert "Timeout waiting for element" in str(exc_info.value)