"""
Custom logging filters module.

Provides different logging filters:
- BaseFilter: allows all records (default)
- LevelFilter: allows only records with a specific level
- RangeFilter: allows records within a level range
- ContextFilter: adds extra context to log records
"""

import logging
from typing import Optional, Dict, Any


class BaseFilter(logging.Filter):
    """
    Base filter that allows all log records by default.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        """
        Determine if the specified record is to be logged.

        Args:
            record (logging.LogRecord): Log record to check.

        Returns:
            bool: Always True, allows all records.
        """
        return True


class LevelFilter(BaseFilter):
    """
    Filter that allows only log records with a specific level.

    Attributes:
        level (str): Logging level to allow (e.g., "INFO").
    """

    def __init__(self, level: str):
        """
        Initialize LevelFilter.

        Args:
            level (str): Logging level to allow.
        """
        super().__init__()
        self.level: str = level.upper()

    def filter(self, record: logging.LogRecord) -> bool:
        """
        Filter the record by level.

        Args:
            record (logging.LogRecord): Log record to check.

        Returns:
            bool: True if record level matches, False otherwise.
        """
        return record.levelname == self.level


class RangeFilter(BaseFilter):
    """
    Filter that allows log records within a specified level range.

    Attributes:
        min_level (int): Minimum logging level allowed.
        max_level (int): Maximum logging level allowed.
    """

    def __init__(self, min_level: str = "DEBUG", max_level: str = "CRITICAL"):
        """
        Initialize RangeFilter.

        Args:
            min_level (str): Minimum logging level (default "DEBUG").
            max_level (str): Maximum logging level (default "CRITICAL").
        """
        super().__init__()
        self.min_level: int = logging._nameToLevel[min_level.upper()]
        self.max_level: int = logging._nameToLevel[max_level.upper()]

    def filter(self, record: logging.LogRecord) -> bool:
        """
        Filter the record by level range.

        Args:
            record (logging.LogRecord): Log record to check.

        Returns:
            bool: True if record level is within range, False otherwise.
        """
        return self.min_level <= record.levelno <= self.max_level


class ContextFilter(BaseFilter):
    """
    Filter that adds extra context to log records.

    Attributes:
        context (Dict[str, Any]): Key-value pairs to add to log records.
    """

    def __init__(self, context: Optional[Dict[str, Any]] = None):
        """
        Initialize ContextFilter.

        Args:
            context (Optional[Dict[str, Any]]): Extra context to add to records.
        """
        super().__init__()
        self.context: Dict[str, Any] = context or {}

    def filter(self, record: logging.LogRecord) -> bool:
        """
        Add context to the record.

        Args:
            record (logging.LogRecord): Log record to modify.

        Returns:
            bool: Always True to allow the record.
        """
        for key, value in self.context.items():
            setattr(record, key, value)
        return True
