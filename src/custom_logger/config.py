"""
Logging configuration module.

Provides a Pydantic-based LoggingConfig class to configure logging paths,
rotation, formatting, and environment overrides.
"""

from __future__ import annotations
import os
import socket
import json
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class LoggingConfig(BaseSettings):
    """
    Configuration for logging setup.

    Attributes:
        log_dir (str): Directory where log files are stored.
        app_name (str): Name of the application.
        max_bytes (int): Maximum size of log file before rotation (in bytes).
        backup_count (int): Number of rotated log files to keep.
        when (str): Rotation interval type ('midnight', 'S', 'M', etc.).
        interval_seconds (int): Interval in seconds for rotation.
        info_filename (str): Filename for INFO logs.
        error_filename (str): Filename for ERROR logs.
        console_level (str): Log level for console output.
        json_logs (bool): Whether logs are formatted as JSON.
        hostname (Optional[str]): Hostname of the machine, auto-detected if None.
    """

    log_dir: str = Field(default='./.logs')
    app_name: str = Field(default='app')
    max_bytes: int = Field(default=10 * 1024 * 1024)
    backup_count: int = Field(default=14)
    when: str = Field(default='midnight')
    interval_seconds: int = Field(default=24 * 60 * 60)
    info_filename: str = Field(default='info.log')
    error_filename: str = Field(default='error.log')
    console_level: str = Field(default='INFO')
    json_logs: bool = Field(default=True)
    hostname: Optional[str] = None

    model_config = SettingsConfigDict(
        env_prefix="LOG_",
        case_sensitive=False,
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def __init__(self, **data) -> None:
        """
        Initialize LoggingConfig.

        Creates log directory if it doesn't exist and sets hostname if not provided.
        """
        super().__init__(**data)
        os.makedirs(self.log_dir, exist_ok=True)
        if not self.hostname:
            try:
                self.hostname = socket.gethostname()
            except Exception:
                self.hostname = 'unknown'

    @property
    def info_log_path(self) -> str:
        """
        Full path to the info log file.

        Returns:
            str: Path to info log file.
        """
        return os.path.join(self.log_dir, self.info_filename)

    @property
    def error_log_path(self) -> str:
        """
        Full path to the error log file.

        Returns:
            str: Path to error log file.
        """
        return os.path.join(self.log_dir, self.error_filename)

    @classmethod
    def from_json(cls, path: str) -> LoggingConfig:
        """
        Load LoggingConfig from a JSON file.

        Args:
            path (str): Path to the JSON configuration file.

        Returns:
            LoggingConfig: Instance populated from JSON file.
        """
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls(**data)
