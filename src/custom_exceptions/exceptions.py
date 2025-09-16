"""
Custom exceptions for the WebSocket server and authentication module.
"""

from typing import Any


class InvalidJwtToken(Exception):
    """
    Raised when a JWT token is invalid or malformed.
    """

    def __init__(self, *args: Any) -> None:
        """
        Initialize InvalidJwtToken.

        Args:
            *args (Any): Optional message or data to pass to the base Exception.
        """
        super().__init__(*args)


class InvalidJwtPayload(Exception):
    """
    Raised when the payload of a JWT token is invalid or missing required fields.
    """

    def __init__(self, *args: Any) -> None:
        """
        Initialize InvalidJwtPayload.

        Args:
            *args (Any): Optional message or data to pass to the base Exception.
        """
        super().__init__(*args)


class JwtRequired(Exception):
    """
    Raised when a JWT token is required but missing.
    """

    def __init__(self, *args: Any) -> None:
        """
        Initialize JwtRequired.

        Args:
            *args (Any): Optional message or data to pass to the base Exception.
        """
        super().__init__(*args)


class NotValidToken(Exception):
    """
    Raised when a token (JWT or service token) is not valid.
    """

    def __init__(self, *args: Any) -> None:
        """
        Initialize NotValidToken.

        Args:
            *args (Any): Optional message or data to pass to the base Exception.
        """
        super().__init__(*args)


class ApiCallException(Exception):
    """
    Raised when an API call fails or returns an unexpected response.
    """

    def __init__(self, *args: Any) -> None:
        """
        Initialize ApiCallException.

        Args:
            *args (Any): Optional message or data to pass to the base Exception.
        """
        super().__init__(*args)
