import pytest
from unittest.mock import AsyncMock, patch
from fastapi import status
from app.models.models import User, IGAccount
from datetime import datetime, timedelta

@pytest.fixture
def mock_instagram_api():
    with patch("app.services.instagram.InstagramAPIService") as mock:
        mock_instance = AsyncMock()
        mock.return_value = mock_instance
        yield mock_instance

@pytest.mark.asyncio
async def test_instagram_connect(client):
    response = client.get("/api/instagram/connect")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "auth_url" in data
    assert "instagram.com/oauth/authorize" in data["auth_url"]

@pytest.mark.asyncio
async def test_instagram_callback(client, session, mock_instagram_api):
    # Create test user
    user = User(email="test@example.com", hashed_password="test")
    session.add(user)
    await session.commit()

    # Create access token
    access_token = create_access_token(user.id)

    # Mock Instagram API responses
    mock_instagram_api.exchange_code.return_value = {
        "access_token": "test_token",
        "user_id": "123456"
    }
    mock_instagram_api.get_user_profile.return_value = {
        "id": "123456",
        "username": "testuser"
    }

    response = client.get(
        "/api/instagram/callback",
        params={"code": "test_code"},
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == status.HTTP_200_OK

    # Verify account was created
    account = await session.query(IGAccount).first()
    assert account is not None
    assert account.instagram_id == "123456"
    assert account.username == "testuser"