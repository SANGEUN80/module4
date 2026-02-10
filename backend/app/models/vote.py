from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class GalleryVote(Base):
    __tablename__ = "gallery_votes"

    id = Column(Integer, primary_key=True, index=True)
    gallery_id = Column(Integer, ForeignKey("galleries.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    vote_type = Column(String(10), nullable=False)  # "like" or "dislike"
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Unique constraint: 한 사용자당 갤러리 하나에 하나의 투표만
    __table_args__ = (
        UniqueConstraint('gallery_id', 'user_id', name='unique_gallery_user_vote'),
    )

    # Relationships
    gallery = relationship("Gallery", back_populates="votes")
    user = relationship("User", back_populates="votes")
