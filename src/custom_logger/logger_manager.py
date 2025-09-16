"""
Logging configuration and manager module.

Provides a flexible logger configuration system using custom handlers,
formatters, and filters. Exposes a global logger instance for the application.
"""

import logging
from typing import List, Optional

from .config import LoggingConfig
from .handlers import BaseHandlerFactory, TimedRotatingFileHandlerFactory
from .formatters import BaseFormatter, PlainFormatter
from .filters import BaseFilter, RangeFilter


class LoggerConfigurator:
    """
    Configures the Python logging module using custom handlers, formatters, and filters.

    Attributes:
        config (LoggingConfig): Logging configuration parameters.
        handler_factories (List[BaseHandlerFactory]): List of handler factories to create handlers.
        formatters (List[BaseFormatter]): List of formatters to apply to handlers.
        filters (List[BaseFilter]): List of filters to apply to handlers.
        _configured (bool): Flag indicating if logging has already been configured.
    """

    def __init__(
        self,
        config: Optional[LoggingConfig] = None,
        handlers: Optional[List[BaseHandlerFactory]] = None,
        formatters: Optional[List[BaseFormatter]] = None,
        filters: Optional[List[BaseFilter]] = None
    ) -> None:
        """
        Initialize LoggerConfigurator.

        Args:
            config (Optional[LoggingConfig]): Configuration settings for logging.
            handlers (Optional[List[BaseHandlerFactory]]): Custom handler factories.
            formatters (Optional[List[BaseFormatter]]): Custom formatters.
            filters (Optional[List[BaseFilter]]): Custom filters.
        """
        self.config: LoggingConfig = config or LoggingConfig()
        self.handler_factories: List[BaseHandlerFactory] = handlers or []
        self.formatters: List[BaseFormatter] = formatters or [PlainFormatter()]
        self.filters: List[BaseFilter] = filters or []
        self._configured: bool = False

    def configure(self) -> None:
        """
        Configure the root logger with provided handlers, formatters, and filters.

        Returns:
            None
        """
        if self._configured:
            return

        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)

        # Remove existing handlers
        for h in list(root_logger.handlers):
            root_logger.removeHandler(h)

        # Add custom handlers
        for factory in self.handler_factories:
            handler = factory.create()
            if self.formatters:
                handler.setFormatter(self.formatters[0])
            for f in self.filters:
                handler.addFilter(f)
            root_logger.addHandler(handler)

        self._configured = True

    def get_logger(self, name: str) -> logging.Logger:
        """
        Get a logger instance with the given name.

        Args:
            name (str): Name of the logger.

        Returns:
            logging.Logger: Configured logger instance.
        """
        if not self._configured:
            self.configure()
        return logging.getLogger(name)


def Configure(
    config: Optional[LoggingConfig] = None,
    handlers: Optional[List[BaseHandlerFactory]] = None,
    formatters: Optional[List[BaseFormatter]] = None,
    filters: Optional[List[BaseFilter]] = None
) -> LoggerConfigurator:
    """
    Convenience function to create and configure a LoggerConfigurator.

    Args:
        config (Optional[LoggingConfig]): Logging configuration.
        handlers (Optional[List[BaseHandlerFactory]]): List of handler factories.
        formatters (Optional[List[BaseFormatter]]): List of formatters.
        filters (Optional[List[BaseFilter]]): List of filters.

    Returns:
        LoggerConfigurator: Configured logger manager.
    """
    configurator = LoggerConfigurator(
        config=config,
        handlers=handlers,
        formatters=formatters,
        filters=filters
    )
    configurator.configure()
    return configurator


# Initialize default configuration
config: LoggingConfig = LoggingConfig()

# Configure and expose global logger
log: logging.Logger = Configure(
    config=config,
    handlers=[
        TimedRotatingFileHandlerFactory(
            filename=config.info_log_path,
            level="INFO",
            filters=[RangeFilter(min_level="INFO", max_level="INFO")]
        ),
        TimedRotatingFileHandlerFactory(
            filename=config.error_log_path,
            level="ERROR",
            filters=[RangeFilter(min_level="DEBUG")]
        )
    ],
    formatters=[PlainFormatter()],
    filters=[RangeFilter()]
).get_logger("socket-server")
