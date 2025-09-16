"""
Pydantic schema for token-related data used in authentication and authorization.
"""

from typing import Optional
from pydantic import BaseModel


class TokenData(BaseModel):
    """
    Represents the payload data extracted from a JWT or authentication token.

    Attributes:
        user_id (int): Unique identifier of the user.
        client_name (Optional[str]): Name of the client application (if any).
        user_name (Optional[str]): Username of the user (if any).
        client_id (Optional[int]): Unique identifier of the client (default 0).
    """

    user_id: int
    client_name: Optional[str] = None
    user_name: Optional[str] = None
    client_id: Optional[int] = 0
