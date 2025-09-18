from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CommentBase(BaseModel):
    source: Optional[str] = Field(default=None, max_length=100)
    author: Optional[str] = Field(default=None, max_length=120)
    text: str
    language: Optional[str] = Field(default=None, max_length=10)


class CommentCreate(CommentBase):
    pass


class CommentUpdate(BaseModel):
    text: Optional[str] = None
    summary: Optional[str] = None
    language: Optional[str] = None


class CommentInDBBase(CommentBase):
    id: int
    summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Comment(CommentInDBBase):
    pass


