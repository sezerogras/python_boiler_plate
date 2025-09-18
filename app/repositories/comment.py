from sqlalchemy.orm import Session

from app.models.comment import Comment as CommentModel
from app.repositories.base import CRUDBase


class CommentRepository(CRUDBase[CommentModel]):
    def __init__(self):
        super().__init__(CommentModel)

    def set_summary(self, db: Session, comment_id: int, summary: str) -> CommentModel | None:
        obj = self.get(db, comment_id)
        if not obj:
            return None
        obj.summary = summary
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj


comment_repository = CommentRepository()


