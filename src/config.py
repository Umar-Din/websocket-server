"""
Application configuration module.

Loads environment variables and provides a central Settings object
for application-wide configuration values.
"""

import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()


class Settings:
    """
    Application settings loaded from environment variables.

    Attributes:
        SECRET_KEY (str): Secret key for JWT or other encryption purposes.
        ALGORITHM (str): Algorithm used for JWT encoding/decoding.
        REDIS_HOST (str): Redis server host.
        REDIS_PORT (int): Redis server port.
        REDIS_USER (str): Redis username (if required).
        REDIS_PASSWORD (str): Redis password (if required).
        REDIS_DB (int): Redis database index.
        ALLOWED_ORIGINS (str): JSON string of allowed CORS origins.
        LOG_DIR (str): Directory path for log files.
        BACK_END_URL (str): Backend service URL.
        SERVICE_TOKEN (str): service token for internal connections
    """

    SECRET_KEY: str
    ALGORITHM: str

    SERVICE_TOKEN:str

    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_USER: Optional[str]
    REDIS_PASSWORD: Optional[str]
    REDIS_DB: int
    REDIS_CHANNEL:str

    BACK_END_URL: str
    ALLOWED_ORIGINS: str
    LOG_DIR: str

    def __init__(self):
        """Load environment variables and initialize settings."""
        try:
            self.SECRET_KEY = os.getenv("SECRET_KEY","").strip()
            self.ALGORITHM = os.getenv("ALGORITHM","").strip()

            self.SERVICE_TOKEN = os.getenv("SERVICE_TOKEN","").strip()

            self.REDIS_HOST = os.getenv("REDIS_HOST","").strip()
            self.REDIS_PORT = int(os.getenv("REDIS_PORT",6375))
            self.REDIS_USER = os.getenv("REDIS_USER","")
            self.REDIS_PASSWORD = os.getenv("REDIS_PASSWORD","")
            self.REDIS_DB = os.getenv("REDIS_DB","")
            self.REDIS_CHANNEL = os.getenv("REDIS_CHANNEL","").strip()

            self.BACK_END_URL = os.getenv("BACK_END_URL","").strip()
            self.ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS",'["*"]').strip()
            self.LOG_DIR = os.getenv("LOG_DIR","").strip()

        except Exception as exc:
            raise RuntimeError(f"Error loading environment variables: {exc}")


# Create a singleton instance of settings for application-wide use
settings = Settings()
