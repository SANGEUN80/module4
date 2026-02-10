from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class UserBasicInfo(BaseModel):
    """댓글에 포함될 사용자 기본 정보"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str


class CommentBase(BaseModel):
    content: str = Field(min_length=1, max_length=1000)
    parent_id: Optional[int] = None


class CommentCreate(CommentBase):
    pass


class CommentUpdate(BaseModel):
    content: str = Field(min_length=1, max_length=1000)


class CommentResponse(CommentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    gallery_id: int
    user_id: int
    user: UserBasicInfo
    created_at: datetime
    updated_at: datetime
    replies: List["CommentResponse"] = []


# Forward reference 해결
CommentResponse.model_rebuild()


class CommentListResponse(BaseModel):
    """댓글 목록 페이지네이션 응답"""
    items: List[CommentResponse]
    total: int
    page: int
    limit: int
