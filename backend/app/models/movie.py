from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    content = Column(Text, nullable=False)
    category_id = Column(Integer, ForeignKey("movie_categories.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    view_count = Column(Integer, default=0, nullable=False)
    like_count = Column(Integer, default=0, nullable=False, index=True)
    dislike_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    category = relationship("MovieCategory", back_populates="movies")
    user = relationship("User", back_populates="movies")
    images = relationship("MovieImage", back_populates="movie", cascade="all, delete-orphan", order_by="MovieImage.order")
    votes = relationship("MovieVote", back_populates="movie", cascade="all, delete-orphan")
    comments = relationship("MovieComment", back_populates="movie", cascade="all, delete-orphan")

    # Indexes for common queries
    __table_args__ = (
        Index("ix_movies_category_created", "category_id", "created_at"),
        Index("ix_movies_user_created", "user_id", "created_at"),
        Index("ix_movies_like_created", "like_count", "created_at"),
    )
