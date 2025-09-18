from celery import Celery

from app.core.config import settings


celery_app = Celery(
    "comment_summarizer",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.jobs.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)

celery_app.conf.beat_schedule = {
    "heartbeat-every-60s": {
        "task": "app.jobs.tasks.heartbeat",
        "schedule": 60.0,
    }
}


