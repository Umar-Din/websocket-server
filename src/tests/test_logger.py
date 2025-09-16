import pytest
from custom_logger.logger_manager import log

def test_logger_info():
    log.info("Test info")
    assert True  # Ensure no exception raised

def test_logger_error():
    log.error("Test error")
    assert True  # Ensure no exception raised

