from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Gallery(Base):
    __tablename__ = "galleries"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    content = Column(Text, nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    view_count = Column(Integer, default=0, nullable=False)
    like_count = Column(Integer, default=0, nullable=False, index=True)
    dislike_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    category = relationship("Category", back_populates="galleries")
    user = relationship("User", back_populates="galleries")
    images = relationship("GalleryImage", back_populates="gallery", cascade="all, delete-orphan", order_by="GalleryImage.order")
    votes = relationship("GalleryVote", back_populates="gallery", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="gallery", cascade="all, delete-orphan")

    # Indexes for common queries
    __table_args__ = (
        Index("ix_galleries_category_created", "category_id", "created_at"),
        Index("ix_galleries_user_created", "user_id", "created_at"),
        Index("ix_galleries_like_created", "like_count", "created_at"),
    )
