from typing import Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.deps import get_current_active_user
from app.db.session import get_session
from app.models.models import User, Job, Post, IGAccount
from app.worker.tasks import process_instagram_publish
from pydantic import BaseModel

router = APIRouter()

class PublishRequest(BaseModel):
    job_id: int
    account_id: int
    caption: str

@router.post("/publish", response_model=Dict)
async def publish_content(
    request: PublishRequest,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """Publish generated content to Instagram"""
    # Verify job ownership and status
    stmt = select(Job).where(
        Job.id == request.job_id,
        Job.user_id == current_user.id,
        Job.status == "completed"
    )
    result = await session.execute(stmt)
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found or not completed"
        )
    
    # Verify account ownership
    stmt = select(IGAccount).where(
        IGAccount.id == request.account_id,
        IGAccount.user_id == current_user.id
    )
    result = await session.execute(stmt)
    account = result.scalar_one_or_none()
    
    if not account:
        raise HTTPException(
            status_code=404,
            detail="Instagram account not found"
        )
    
    # Create post record
    post = Post(
        ig_account_id=account.id,
        media_url=job.result["video_url"],
        caption=request.caption,
        status="pending",
        metadata={
            "job_id": job.id,
            "concept": job.result
        }
    )
    session.add(post)
    await session.commit()
    await session.refresh(post)
    
    # Update job with post reference
    job.post_id = post.id
    await session.commit()
    
    # Queue publishing task
    process_instagram_publish.delay(post.id)
    
    return {"message": "Publishing queued", "post_id": post.id}