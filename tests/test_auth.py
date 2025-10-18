import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_signup_and_login():
    # Signup (may return 200 or 201 depending on implementation)
    resp = client.post("/api/auth/signup", json={"email": "testuser@example.com", "password": "changeme"})
    assert resp.status_code in (200, 201)

    # Login
    resp = client.post("/api/auth/token", data={"username": "testuser@example.com", "password": "changeme"})
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data.get("token_type") == "bearer"
import pytest
from fastapi import status
from app.core.security import create_access_token
from app.models.models import User

@pytest.mark.asyncio
async def test_signup(client, session):
    response = client.post(
        "/api/auth/signup",
        json={
            "email": "test@example.com",
            "password": "testpass123"
        }
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data

@pytest.mark.asyncio
async def test_login(client, session):
    # Create test user
    user = User(
        email="test@example.com",
        hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYpwAYLAXwqmxG6"  # testpass123
    )
    session.add(user)
    await session.commit()

    response = client.post(
        "/api/auth/token",
        data={
            "username": "test@example.com",
            "password": "testpass123"
        }
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"