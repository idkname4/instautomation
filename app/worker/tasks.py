import asyncio
from datetime import datetime
from celery import Task
from sqlalchemy.ext.asyncio import AsyncSession
from app.worker.celery import celery
from app.db.session import get_session
from app.models.models import Job
from app.services.tts import tts_service
from app.services.video_generation import PikaAdapter, RunwayAdapter, StabilityAdapter
from app.services.s3 import s3_service
from app.services.instagram import instagram_api
from app.core.config import settings

class AsyncTask(Task):
    """Task class with support for async/await"""
    def run(self, *args, **kwargs):
        return asyncio.run(self._run(*args, **kwargs))

@celery.task(base=AsyncTask)
async def process_video_generation(job_id: int):
    """Process video generation job"""
    async with AsyncSession() as session:
        job = await session.get(Job, job_id)
        if not job:
            return
        
        try:
            job.status = "processing"
            await session.commit()

            # Get concept from analysis result
            concept = job.result["script"]
            
            # Generate TTS for narration
            audio_data = await tts_service.generate_speech(concept["narration"])
            
            # Upload audio to S3
            audio_key = f"audio/{job_id}/narration.mp3"
            audio_url = await s3_service.upload_file(audio_data, audio_key)
            
            # Select video generation vendor
            if settings.PIKA_API_KEY:
                generator = PikaAdapter(settings.PIKA_API_KEY)
            elif settings.RUNWAY_API_KEY:
                generator = RunwayAdapter(settings.RUNWAY_API_KEY)
            elif settings.STABILITY_API_KEY:
                generator = StabilityAdapter(settings.STABILITY_API_KEY)
            else:
                raise Exception("No video generation vendor configured")
            
            # Generate video for each scene
            video_urls = []
            for scene in concept["visual_scenes"]:
                video_url = await generator.generate_video(
                    scene["description"],
                    int(scene["duration"].split("s")[0])
                )
                video_urls.append(video_url)
            
            # TODO: Add video assembly logic here
            # For now, just use the first video
            final_video_url = video_urls[0]
            
            # Update job with success
            job.status = "completed"
            job.result = {
                **job.result,
                "audio_url": audio_url,
                "video_url": final_video_url,
                "preview_url": s3_service.get_presigned_url(f"video/{job_id}/final.mp4")
            }
            job.completed_at = datetime.utcnow()
            
        except Exception as e:
            job.status = "failed"
            job.error = str(e)
            
        finally:
            await session.commit()