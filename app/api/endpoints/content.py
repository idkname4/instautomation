from typing import Dict, List
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.deps import get_current_active_user
from app.db.session import get_session
from app.models.models import User, IGAccount, Job
from app.services.llm import llm_service
from pydantic import BaseModel

router = APIRouter()

class AnalysisRequest(BaseModel):
    account_id: int

class AnalysisResponse(BaseModel):
    job_id: int

class ConceptGenerationRequest(BaseModel):
    niche: str
    style: str

async def fetch_recent_posts(account: IGAccount) -> List[Dict]:
    """Fetch recent posts from Instagram account"""
    # This is a placeholder - implement actual Instagram API call
    return []

@router.post("/analysis/run", response_model=AnalysisResponse)
async def run_analysis(
    request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """Run content analysis on Instagram account"""
    # Verify account ownership
    stmt = select(IGAccount).where(
        IGAccount.id == request.account_id,
        IGAccount.user_id == current_user.id
    )
    result = await session.execute(stmt)
    account = result.scalar_one_or_none()
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Create analysis job
    job = Job(
        user_id=current_user.id,
        job_type="analysis",
        status="pending"
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)
    
    # Queue analysis task
    background_tasks.add_task(
        analyze_content,
        job.id,
        account
    )
    
    return {"job_id": job.id}

@router.post("/generate/concept/{job_id}", response_model=Dict)
async def generate_concept(
    job_id: int,
    request: ConceptGenerationRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """Generate video concept based on analysis"""
    # Verify job ownership and status
    stmt = select(Job).where(
        Job.id == job_id,
        Job.user_id == current_user.id
    )
    result = await session.execute(stmt)
    analysis_job = result.scalar_one_or_none()
    
    if not analysis_job or analysis_job.status != "completed":
        raise HTTPException(
            status_code=404,
            detail="Analysis job not found or not completed"
        )
    
    # Create generation job
    job = Job(
        user_id=current_user.id,
        job_type="generation",
        status="pending"
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)
    
    # Queue generation task using Celery
    from app.worker.tasks import process_video_generation
    process_video_generation.delay(job.id)
    
    return {"job_id": job.id}

async def analyze_content(job_id: int, account: IGAccount):
    """Background task for content analysis"""
    try:
        posts = await fetch_recent_posts(account)
        analysis = await llm_service.analyze_niche(posts)
        
        async with AsyncSession() as session:
            job = await session.get(Job, job_id)
            if job:
                job.status = "completed"
                job.result = analysis
                await session.commit()
    
    except Exception as e:
        async with AsyncSession() as session:
            job = await session.get(Job, job_id)
            if job:
                job.status = "failed"
                job.error = str(e)
                await session.commit()

async def generate_content(job_id: int, niche: str, style: str):
    """Background task for content generation"""
    try:
        concept = await llm_service.generate_concept(niche, style)
        
        async with AsyncSession() as session:
            job = await session.get(Job, job_id)
            if job:
                job.status = "completed"
                job.result = concept
                await session.commit()
    
    except Exception as e:
        async with AsyncSession() as session:
            job = await session.get(Job, job_id)
            if job:
                job.status = "failed"
                job.error = str(e)
                await session.commit()