"""
Authentication service module.

Provides functions for validating and verifying user JWT tokens and service tokens.
"""

# --- Non-local imports ---
from typing import List
import requests
from jose import jwt, JWTError

# --- Local imports ---
from auth.token_schema import TokenData
from redis_manager.redis_client import REDIS
from custom_exceptions.exceptions import (
    InvalidJwtPayload, InvalidJwtToken, 
    JwtRequired, ApiCallException, NotValidToken
)
from config import settings

__all__: List[str] = [
    'validate_token',
    'verify_jwt',
    'verify_service_token'
]


def validate_token(token: str) -> TokenData:
    """
    Validate a user token by calling the backend API.

    Args:
        token (str): The token string to validate.

    Returns:
        TokenData: Parsed token data if validation is successful.

    Raises:
        NotValidToken: If token is invalid.
        ApiCallException: If backend API call fails.
    """
    try:
        response = requests.post(
            url=f"{settings.BACK_END_URL}/users/verify_token",
            json={"token": token}
        )
        if response.status_code == 200:
            response_json = response.json()
            if response_json.get("isTokenValid") and (user := response_json.get("user")):
                return TokenData(
                    user_id=user.get('id'),
                    client_name=f"{user.get('first_name','')} {user.get('last_name','')}".strip(),
                    user_name=user.get('user_name'),
                    client_id=user.get('client_id')
                )
            else:
                raise NotValidToken("Token is not valid")
        else:
            raise ApiCallException(
                f"Status code={response.status_code} | Reason={response.reason}"
            )
    except (NotValidToken,ApiCallException):
        raise 
    except Exception as unknown_exception:
        raise ApiCallException(f"{str(unknown_exception)}")


async def verify_jwt(token: str) -> TokenData:
    """
    Verify a user JWT token and return TokenData.

    Checks for token validity, payload structure, and blacklist status.

    Args:
        token (str): JWT token string.

    Returns:
        TokenData: Parsed token data.

    Raises:
        JwtRequired: If token is missing.
        InvalidJwtPayload: If token payload is invalid.
        InvalidJwtToken: If token is invalid or revoked.
    """
    if not token:
        raise JwtRequired("Authentication required")

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        jti = payload.get("jti")
        if await REDIS.get(f"blacklist:{jti}"):
            raise InvalidJwtToken("Token has been revoked")

        sub = payload.get("sub")
        user_id = payload.get('id')
        if not sub:
            raise InvalidJwtPayload(
                "Invalid token payload: 'sub' not defined"
            )

        # Roles can be fetched if needed
        _ = payload.get("roles", [])

        return TokenData(user_id=user_id)

    except JWTError as jwt_verify_error:
        raise InvalidJwtToken(f"Invalid token: {str(jwt_verify_error)}")


def verify_service_token(token: str) -> bool:
    """
    Verify a service token by simple equality check.

    Args:
        token (str): Service token string.

    Returns:
        bool: True if token matches configured service token, False otherwise.
    """
    return token == settings.SERVICE_TOKEN


if __name__ == "__main__":
    # For quick testing or module debug
    print(__all__)
