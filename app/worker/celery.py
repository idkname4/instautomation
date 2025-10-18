from celery import Celery
from app.core.config import settings

celery = Celery(
    "instaatho",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

# Optional: Configure task routing
celery.conf.task_routes = {
    'app.worker.tasks.process_video_generation': {'queue': 'video_generation'},
    'app.worker.tasks.process_instagram_publish': {'queue': 'publishing'},
}