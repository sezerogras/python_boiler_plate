from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.jobs.tasks import summarize_comment_task
from app.schemas.comment import Comment, CommentCreate, CommentUpdate
from app.services.comment_service import comment_service


router = APIRouter()


@router.get("/", response_model=List[Comment])
def list_comments(
    db: Session = Depends(get_db), skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=500)
):
    return comment_service.list_comments(db, skip=skip, limit=limit)


@router.post("/", response_model=Comment, status_code=status.HTTP_201_CREATED)
def create_comment(payload: CommentCreate, db: Session = Depends(get_db)):
    return comment_service.create_comment(db, payload)


@router.get("/{comment_id}", response_model=Comment)
def get_comment(comment_id: int, db: Session = Depends(get_db)):
    obj = comment_service.get_comment(db, comment_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Comment not found")
    return obj


@router.patch("/{comment_id}", response_model=Comment)
def update_comment(comment_id: int, payload: CommentUpdate, db: Session = Depends(get_db)):
    obj = comment_service.update_comment(db, comment_id, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Comment not found")
    return obj


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    obj = comment_service.delete_comment(db, comment_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Comment not found")
    return None


@router.post("/{comment_id}/summarize", response_model=Comment)
def summarize_comment(comment_id: int, db: Session = Depends(get_db)):
    # Kuyruga at ve 202 dondur
    obj = comment_service.get_comment(db, comment_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Comment not found")
    summarize_comment_task.delay(comment_id)
    return obj


