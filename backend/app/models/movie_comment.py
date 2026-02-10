from sqlalchemy import Column, Integer, Text, ForeignKey, DateTime, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class MovieComment(Base):
    __tablename__ = "movie_comments"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    parent_id = Column(Integer, ForeignKey("movie_comments.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    movie = relationship("Movie", back_populates="comments")
    user = relationship("User", back_populates="movie_comments")
    parent = relationship("MovieComment", remote_side=[id], back_populates="replies")
    replies = relationship("MovieComment", back_populates="parent", cascade="all, delete-orphan")

    # Index for common queries
    __table_args__ = (
        Index('ix_movie_comments_movie_created', 'movie_id', 'created_at'),
    )
