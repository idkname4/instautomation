import pytest
from unittest.mock import AsyncMock, patch
from fastapi import status
from app.models.models import User, Job, IGAccount

@pytest.mark.asyncio
async def test_run_analysis(client, session):
    # Create test user and account
    user = User(email="test@example.com", hashed_password="test")
    session.add(user)
    await session.commit()

    account = IGAccount(
        user_id=user.id,
        instagram_id="123456",
        username="testuser",
        access_token="test_token",
        token_expires_at=datetime.utcnow() + timedelta(days=60)
    )
    session.add(account)
    await session.commit()

    # Create access token
    access_token = create_access_token(user.id)

    response = client.post(
        "/api/content/analysis/run",
        json={"account_id": account.id},
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "job_id" in data

    # Verify job was created
    job = await session.get(Job, data["job_id"])
    assert job is not None
    assert job.status == "pending"
    assert job.job_type == "analysis"

@pytest.mark.asyncio
async def test_generate_concept(client, session):
    # Create test user and completed analysis job
    user = User(email="test@example.com", hashed_password="test")
    session.add(user)
    await session.commit()

    analysis_job = Job(
        user_id=user.id,
        job_type="analysis",
        status="completed",
        result={
            "niche": "fitness",
            "style": "motivational"
        }
    )
    session.add(analysis_job)
    await session.commit()

    # Create access token
    access_token = create_access_token(user.id)

    response = client.post(
        f"/api/content/generate/concept/{analysis_job.id}",
        json={
            "niche": "fitness",
            "style": "motivational"
        },
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "job_id" in data

    # Verify generation job was created
    job = await session.get(Job, data["job_id"])
    assert job is not None
    assert job.status == "pending"
    assert job.job_type == "generation"