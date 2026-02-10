from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


# MovieCategory Schemas
class MovieCategoryBase(BaseModel):
    name: str = Field(..., max_length=50)
    slug: str = Field(..., max_length=50)
    description: Optional[str] = Field(None, max_length=200)


class MovieCategoryCreate(MovieCategoryBase):
    pass


class MovieCategoryResponse(MovieCategoryBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# MovieImage Schemas
class MovieImageBase(BaseModel):
    image_url: str = Field(..., max_length=500)
    order: int = Field(default=0, ge=0)


class MovieImageCreate(MovieImageBase):
    pass


class MovieImageResponse(MovieImageBase):
    id: int
    movie_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# User Schema (for nested response)
class UserBasicInfo(BaseModel):
    id: int
    username: str
    email: str

    model_config = ConfigDict(from_attributes=True)


# Movie Schemas
class MovieBase(BaseModel):
    title: str = Field(..., max_length=200)
    content: str = Field(..., min_length=1)
    category_id: int = Field(..., gt=0)


class MovieCreate(MovieBase):
    images: List[MovieImageCreate] = Field(default_factory=list)


class MovieUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = None
    category_id: Optional[int] = Field(None, gt=0)
    images: Optional[List[MovieImageCreate]] = None


class MovieResponse(MovieBase):
    id: int
    user_id: int
    view_count: int
    like_count: int
    dislike_count: int
    created_at: datetime
    updated_at: datetime

    # Nested relationships
    user: UserBasicInfo
    category: MovieCategoryResponse
    images: List[MovieImageResponse]

    model_config = ConfigDict(from_attributes=True)


class MovieListResponse(BaseModel):
    id: int
    title: str
    thumbnail: Optional[str] = None  # First image URL
    view_count: int
    like_count: int
    created_at: datetime

    # Nested relationships
    user: UserBasicInfo
    category: MovieCategoryResponse

    model_config = ConfigDict(from_attributes=True)
