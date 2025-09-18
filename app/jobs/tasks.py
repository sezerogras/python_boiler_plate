from celery import shared_task

from app.db.session import SessionLocal
from app.services.comment_service import CommentService


@shared_task(name="app.jobs.tasks.summarize_comment")
def summarize_comment_task(comment_id: int) -> dict:
    db = SessionLocal()
    try:
        service = CommentService()
        obj = service.summarize_comment(db, comment_id)
        if not obj:
            return {"ok": False, "error": "Comment not found", "id": comment_id}
        return {"ok": True, "id": obj.id, "summary": obj.summary}
    finally:
        db.close()


@shared_task(name="app.jobs.tasks.heartbeat")
def heartbeat() -> str:
    return "ok"


