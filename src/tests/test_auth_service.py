import pytest
from unittest.mock import patch, AsyncMock
from auth.auth_service import validate_token, verify_jwt, verify_service_token
from auth.token_schema import TokenData
from custom_exceptions.exceptions import NotValidToken, JwtRequired, InvalidJwtToken

TOKEN = "fake-token"

@pytest.fixture
def valid_response():
    return {
        "isTokenValid": True,
        "user": {
            "id": 123,
            "first_name": "John",
            "last_name": "Doe",
            "user_name": "jdoe",
            "client_id": 1
        }
    }

@pytest.fixture
def invalid_response():
    return {"isTokenValid": False}

@patch("auth.auth_service.requests.post")
def test_validate_token_success(mock_post, valid_response):
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = valid_response
    token_data = validate_token(TOKEN)
    assert isinstance(token_data, TokenData)
    assert token_data.user_id == 123

@patch("auth.auth_service.requests.post")
def test_validate_token_invalid(mock_post, invalid_response):
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = invalid_response
    with pytest.raises(NotValidToken):
        validate_token(TOKEN)

@pytest.mark.asyncio
@patch("auth.auth_service.jwt.decode")
@patch("auth.auth_service.REDIS.get", new_callable=AsyncMock)
async def test_verify_jwt_success(mock_redis_get, mock_jwt_decode):
    mock_jwt_decode.return_value = {"sub": "user", "id": 123, "jti": "abc"}
    mock_redis_get.return_value = None
    token_data = await verify_jwt(TOKEN)
    assert token_data.user_id == 123

@pytest.mark.asyncio
async def test_verify_jwt_no_token():
    from auth.auth_service import verify_jwt
    with pytest.raises(JwtRequired):
        await verify_jwt("")

def test_verify_service_token():
    from auth.auth_service import verify_service_token
    from config import settings
    token = getattr(settings, "SERVICE_TOKEN", "secret")
    assert verify_service_token(token) is True
    assert verify_service_token("wrong-token") is False

