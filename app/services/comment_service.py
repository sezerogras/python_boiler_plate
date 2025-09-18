from typing import Optional

from sqlalchemy.orm import Session

from app.core.config import settings
from app.repositories.comment import comment_repository
from app.schemas.comment import CommentCreate, CommentUpdate
from app.services.ai.base import AIClient
from app.services.ai.dummy import DummyAIClient
from app.services.ai.openai_client import OpenAIClient


class CommentService:
    def __init__(self, ai_client: Optional[AIClient] = None):
        if ai_client is not None:
            self.ai_client = ai_client
        else:
            provider = (settings.AI_PROVIDER or "dummy").lower()
            if provider == "openai":
                try:
                    self.ai_client = OpenAIClient()
                except Exception:
                    self.ai_client = DummyAIClient()
            else:
                self.ai_client = DummyAIClient()

    # CRUD
    def create_comment(self, db: Session, data: CommentCreate):
        return comment_repository.create(db, data.model_dump())

    def get_comment(self, db: Session, comment_id: int):
        return comment_repository.get(db, comment_id)

    def list_comments(self, db: Session, *, skip: int = 0, limit: int = 100):
        return comment_repository.list(db, skip=skip, limit=limit)

    def update_comment(self, db: Session, comment_id: int, data: CommentUpdate):
        obj = comment_repository.get(db, comment_id)
        if not obj:
            return None
        return comment_repository.update(db, obj, data.model_dump(exclude_unset=True))

    def delete_comment(self, db: Session, comment_id: int):
        return comment_repository.remove(db, comment_id)

    # AI summarize
    def summarize_comment(self, db: Session, comment_id: int):
        obj = comment_repository.get(db, comment_id)
        if not obj:
            return None
        summary = self.ai_client.summarize(obj.text, language=obj.language)
        return comment_repository.set_summary(db, comment_id, summary)


comment_service = CommentService()


