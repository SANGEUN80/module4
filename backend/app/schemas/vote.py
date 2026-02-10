from pydantic import BaseModel
from typing import Optional, Literal


class VoteRequest(BaseModel):
    """투표 요청 스키마"""
    vote_type: Literal["like", "dislike"]


class VoteResponse(BaseModel):
    """투표 응답 스키마"""
    vote_type: Optional[Literal["like", "dislike"]] = None
    like_count: int
    dislike_count: int

    class Config:
        from_attributes = True


class VoteStatusResponse(BaseModel):
    """투표 상태 응답 스키마"""
    vote_type: Optional[Literal["like", "dislike"]] = None

    class Config:
        from_attributes = True
