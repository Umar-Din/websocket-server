"""
Logging handlers module.

Provides various logging handler factories, including:
- StreamHandlerFactory
- FileHandlerFactory
- RotatingFileHandlerFactory
- TimedRotatingFileHandlerFactory
- SizeAndTimeRotatingHandlerFactory

All factories implement BaseHandlerFactory for consistent creation.
"""

import logging
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, List, Optional, Union


class BaseHandlerFactory(ABC):
    """Abstract base class for logging handler factories."""

    @abstractmethod
    def create(self) -> logging.Handler:
        """
        Create and return a configured logging.Handler instance.

        Returns:
            logging.Handler: Configured handler instance.
        """
        raise NotImplementedError


class StreamHandlerFactory(BaseHandlerFactory):
    """
    Factory to create a StreamHandler for logging to stdout/stderr.

    Attributes:
        level (str): Logging level for the handler.
        filters (List[Any]): List of logging filters to apply.
    """

    def __init__(self, level: str = "INFO", filters: Optional[List[Any]] = None) -> None:
        """
        Initialize StreamHandlerFactory.

        Args:
            level (str): Logging level (default "INFO").
            filters (Optional[List[Any]]): List of logging filters (default None).
        """
        self.level: str = level.upper()
        self.filters: List[Any] = filters or []

    def create(self) -> logging.Handler:
        """
        Create a StreamHandler with configured level and filters.

        Returns:
            logging.Handler: Configured StreamHandler.
        """
        handler = logging.StreamHandler()
        handler.setLevel(self.level)
        for f in self.filters:
            handler.addFilter(f)
        return handler


class FileHandlerFactory(BaseHandlerFactory):
    """
    Factory to create a FileHandler.

    Attributes:
        filename (Path): Path to log file.
        level (str): Logging level.
        mode (str): File write mode.
        filters (List[Any]): List of filters to apply.
    """

    def __init__(
        self,
        filename: str,
        level: str = "INFO",
        mode: str = "a",
        filters: Optional[List[Any]] = None
    ) -> None:
        """
        Initialize FileHandlerFactory.

        Args:
            filename (str): Log file path.
            level (str): Logging level (default "INFO").
            mode (str): File write mode (default "a").
            filters (Optional[List[Any]]): List of logging filters.
        """
        self.filename: Path = Path(filename)
        self.level: str = level.upper()
        self.mode: str = mode
        self.filters: List[Any] = filters or []

    def create(self) -> logging.Handler:
        """
        Create a FileHandler with the configured settings.

        Returns:
            logging.Handler: Configured FileHandler.
        """
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(self.filename, mode=self.mode, encoding="utf-8")
        handler.setLevel(self.level)
        for f in self.filters:
            handler.addFilter(f)
        return handler


class RotatingFileHandlerFactory(BaseHandlerFactory):
    """
    Factory to create a RotatingFileHandler.

    Attributes:
        filename (Path): Path to log file.
        max_bytes (int): Maximum file size before rotation.
        backup_count (int): Number of backup files to keep.
        level (str): Logging level.
        filters (List[Any]): List of filters to apply.
    """

    def __init__(
        self,
        filename: str,
        max_bytes: int = 10 * 1024 * 1024,
        backup_count: int = 5,
        level: str = "INFO",
        filters: Optional[List[Any]] = None
    ) -> None:
        """
        Initialize RotatingFileHandlerFactory.

        Args:
            filename (str): Path to log file.
            max_bytes (int): Max size in bytes for rotation (default 10MB).
            backup_count (int): Number of backup files (default 5).
            level (str): Logging level (default "INFO").
            filters (Optional[List[Any]]): List of filters to apply.
        """
        self.filename: Path = Path(filename)
        self.max_bytes: int = max_bytes
        self.backup_count: int = backup_count
        self.level: str = level.upper()
        self.filters: List[Any] = filters or []

    def create(self) -> logging.Handler:
        """
        Create a RotatingFileHandler with the configured settings.

        Returns:
            logging.Handler: Configured RotatingFileHandler.
        """
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            self.filename,
            maxBytes=self.max_bytes,
            backupCount=self.backup_count,
            encoding="utf-8"
        )
        handler.setLevel(self.level)
        for f in self.filters:
            handler.addFilter(f)
        return handler


class TimedRotatingFileHandlerFactory(BaseHandlerFactory):
    """
    Factory to create a TimedRotatingFileHandler.

    Attributes:
        filename (Path): Path to log file.
        when (str): Interval type for rotation (e.g., 'midnight').
        interval (int): Interval count.
        backup_count (int): Number of backup files to keep.
        level (str): Logging level.
        filters (List[Any]): List of filters.
    """

    def __init__(
        self,
        filename: str,
        when: str = "midnight",
        interval: int = 1,
        backup_count: int = 7,
        level: str = "INFO",
        filters: Optional[List[Any]] = None,
    ) -> None:
        """
        Initialize TimedRotatingFileHandlerFactory.

        Args:
            filename (str): Log file path.
            when (str): Rotation interval type (default "midnight").
            interval (int): Rotation interval (default 1).
            backup_count (int): Number of backup files (default 7).
            level (str): Logging level (default "INFO").
            filters (Optional[List[Any]]): Filters to apply.
        """
        self.filename: Path = Path(filename)
        self.when: str = when
        self.interval: int = interval
        self.backup_count: int = backup_count
        self.level: str = level.upper()
        self.filters: List[Any] = filters or []

    def create(self) -> logging.Handler:
        """
        Create a TimedRotatingFileHandler.

        Returns:
            logging.Handler: Configured TimedRotatingFileHandler.
        """
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        handler = TimedRotatingFileHandler(
            self.filename,
            when=self.when,
            interval=self.interval,
            backupCount=self.backup_count,
            encoding="utf-8",
            utc=True,
        )
        handler.setLevel(self.level)
        for f in self.filters:
            handler.addFilter(f)
        return handler


class SizeAndTimeRotatingHandler(logging.Handler):
    """
    Custom handler that combines size-based and time-based rotation.

    Attributes:
        rotator_size (RotatingFileHandler): Handler for size-based rotation.
        rotator_time (TimedRotatingFileHandler): Handler for time-based rotation.
        filters (List[Any]): Filters applied to both handlers.
    """

    def __init__(
        self,
        filename: str,
        max_bytes: int = 10 * 1024 * 1024,
        when: str = "midnight",
        interval: int = 1,
        backup_count: int = 7,
        level: str = "INFO",
        filters: Optional[List[Any]] = None,
    ) -> None:
        """
        Initialize SizeAndTimeRotatingHandler.

        Args:
            filename (str): Log file path.
            max_bytes (int): Maximum file size in bytes (default 10MB).
            when (str): Rotation interval type (default "midnight").
            interval (int): Rotation interval (default 1).
            backup_count (int): Number of backup files (default 7).
            level (str): Logging level (default "INFO").
            filters (Optional[List[Any]]): Filters applied to both handlers.
        """
        super().__init__()
        self.rotator_size: RotatingFileHandler = RotatingFileHandler(
            filename,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding="utf-8"
        )
        self.rotator_time: TimedRotatingFileHandler = TimedRotatingFileHandler(
            filename,
            when=when,
            interval=interval,
            backupCount=backup_count,
            encoding="utf-8",
            utc=True,
        )
        self.setLevel(level.upper())
        self.filters: List[Any] = filters or []

        for f in self.filters:
            self.rotator_size.addFilter(f)
            self.rotator_time.addFilter(f)

    def emit(self, record: logging.LogRecord) -> None:
        """
        Emit a log record to both size and time rotating handlers.

        Args:
            record (logging.LogRecord): Log record to emit.
        """
        self.rotator_size.emit(record)
        self.rotator_time.emit(record)


class SizeAndTimeRotatingHandlerFactory(BaseHandlerFactory):
    """
    Factory for SizeAndTimeRotatingHandler.

    Attributes:
        filename (Path): Path to log file.
        max_bytes (int): Max size for rotation.
        when (str): Time interval for rotation.
        interval (int): Interval count.
        backup_count (int): Number of backups to keep.
        level (str): Logging level.
        filters (List[Any]): List of filters.
    """

    def __init__(
        self,
        filename: str,
        max_bytes: int = 10 * 1024 * 1024,
        when: str = "midnight",
        interval: int = 1,
        backup_count: int = 7,
        level: str = "INFO",
        filters: Optional[List[Any]] = None,
    ) -> None:
        """
        Initialize SizeAndTimeRotatingHandlerFactory.

        Args:
            filename (str): Path to log file.
            max_bytes (int): Maximum file size in bytes (default 10MB).
            when (str): Rotation interval type (default "midnight").
            interval (int): Rotation interval count (default 1).
            backup_count (int): Number of backup files (default 7).
            level (str): Logging level (default "INFO").
            filters (Optional[List[Any]]): Filters applied.
        """
        self.filename: Path = Path(filename)
        self.max_bytes: int = max_bytes
        self.when: str = when
        self.interval: int = interval
        self.backup_count: int = backup_count
        self.level: str = level.upper()
        self.filters: List[Any] = filters or []

    def create(self) -> logging.Handler:
        """
        Create SizeAndTimeRotatingHandler.

        Returns:
            logging.Handler: Configured combined handler.
        """
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        return SizeAndTimeRotatingHandler(
            str(self.filename),
            max_bytes=self.max_bytes,
            when=self.when,
            interval=self.interval,
            backup_count=self.backup_count,
            level=self.level,
            filters=self.filters,
        )
