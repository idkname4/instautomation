from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Dict
from app.core.deps import get_current_active_superuser
from app.db.session import get_session
from app.models.models import User, IGAccount, Post, Job

router = APIRouter()

@router.get("/jobs", response_model=List[Job])
async def list_jobs(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_active_superuser)
):
    stmt = select(Job)
    result = await session.execute(stmt)
    jobs = result.scalars().all()
    return jobs

@router.get("/accounts", response_model=List[IGAccount])
async def list_accounts(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_active_superuser)
):
    stmt = select(IGAccount)
    result = await session.execute(stmt)
    accounts = result.scalars().all()
    return accounts

@router.get("/posts", response_model=List[Post])
async def list_posts(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_active_superuser)
):
    stmt = select(Post)
    result = await session.execute(stmt)
    posts = result.scalars().all()
    return posts

@router.get("/admin/jobs", response_model=List[Dict])
async def admin_list_jobs(
    current_user: User = Depends(get_current_active_superuser),
    session: AsyncSession = Depends(get_session)
):
    stmt = select(Job)
    result = await session.execute(stmt)
    jobs = result.scalars().all()
    # return lightweight dicts for admin UI
    return [
        {
            "id": j.id,
            "user_id": j.user_id,
            "job_type": j.job_type,
            "status": j.status,
            "created_at": j.created_at,
            "updated_at": j.updated_at,
        }
        for j in jobs
    ]

@router.get("/admin/accounts", response_model=List[Dict])
async def admin_list_accounts(
    current_user: User = Depends(get_current_active_superuser),
    session: AsyncSession = Depends(get_session)
):
    stmt = select(IGAccount)
    result = await session.execute(stmt)
    accounts = result.scalars().all()
    return [
        {
            "id": a.id,
            "user_id": a.user_id,
            "instagram_id": a.instagram_id,
            "username": a.username,
            "created_at": a.created_at,
        }
        for a in accounts
    ]

@router.get("/admin/publish_logs", response_model=List[Dict])
async def admin_publish_logs(
    current_user: User = Depends(get_current_active_superuser),
    session: AsyncSession = Depends(get_session)
):
    # Use Post table as publish log source
    stmt = select(Post)
    result = await session.execute(stmt)
    posts = result.scalars().all()
    return [
        {
            "post_id": p.id,
            "ig_account_id": p.ig_account_id,
            "instagram_post_id": p.instagram_post_id,
            "status": p.status,
            "created_at": p.created_at,
        }
        for p in posts
    ]