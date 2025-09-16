"""
Custom logging formatters module.

Provides different logging formatters:
- BaseFormatter: abstract base class
- JSONFormatter: formats log as JSON
- PlainFormatter: formats log as plain text
- ColorFormatter: colorizes plain log messages using colorama
"""

from __future__ import annotations
import json
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict

try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
    _COLORAMA = True
except Exception:
    _COLORAMA = False


class BaseFormatter(logging.Formatter, ABC):
    """Abstract base class for custom log formatters."""

    @abstractmethod
    def format(self, record: logging.LogRecord) -> str:
        """
        Format a logging record into a string.

        Args:
            record (logging.LogRecord): Log record to format.

        Returns:
            str: Formatted log message.
        """
        raise NotImplementedError


class JSONFormatter(BaseFormatter):
    """
    Formatter that outputs logs as JSON.

    Includes timestamp, level, logger name, message, module, function, line number,
    and optionally extra attributes or exception info.
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON string.

        Args:
            record (logging.LogRecord): Log record to format.

        Returns:
            str: JSON-formatted log message.
        """
        payload: Dict[str, Any] = {
            "timestamp": datetime.utcfromtimestamp(record.created).isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "funcName": record.funcName,
            "lineno": record.lineno,
        }
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            payload.update(record.extra)
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


class PlainFormatter(BaseFormatter):
    """
    Formatter that outputs logs in a readable plain-text format.

    Includes timestamp, level, logger name, message, and optionally extra attributes or exception info.
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as plain text.

        Args:
            record (logging.LogRecord): Log record to format.

        Returns:
            str: Plain-text formatted log message.
        """
        ts = datetime.utcfromtimestamp(record.created).strftime("%Y-%m-%d %H:%M:%S")
        msg = f"{ts} | {record.levelname:<7} | {record.name} | {record.getMessage()}"
        if hasattr(record, "extra") and isinstance(record.extra, dict) and record.extra:
            extras = ", ".join([f"{k}={v}" for k, v in record.extra.items()])
            msg += f" | {extras}"
        if record.exc_info:
            msg += "\n" + self.formatException(record.exc_info)
        return msg


class ColorFormatter(PlainFormatter):
    """
    Formatter that colorizes plain-text logs using colorama based on log level.

    Attributes:
        LEVEL_COLORS (Dict[str, str]): Maps logging levels to colorama color names.
    """

    LEVEL_COLORS: Dict[str, str] = {
        "DEBUG": "WHITE",
        "INFO": "GREEN",
        "WARNING": "YELLOW",
        "ERROR": "RED",
        "CRITICAL": "MAGENTA",
    }

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as colorized plain text if colorama is available.

        Args:
            record (logging.LogRecord): Log record to format.

        Returns:
            str: Colorized or plain-text formatted log message.
        """
        base_msg = super().format(record)
        if not _COLORAMA:
            return base_msg
        color_name = self.LEVEL_COLORS.get(record.levelname, "WHITE")
        color = getattr(Fore, color_name, "")
        return color + base_msg + Style.RESET_ALL
