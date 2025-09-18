from sqlalchemy import Column, DateTime, Integer, String, Text, func

from app.db.base import Base


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(100), nullable=True, index=True)
    author = Column(String(120), nullable=True)
    text = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    language = Column(String(10), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


