from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


# Category Schemas
class CategoryBase(BaseModel):
    name: str = Field(..., max_length=50)
    slug: str = Field(..., max_length=50)
    description: Optional[str] = Field(None, max_length=200)


class CategoryCreate(CategoryBase):
    pass


class CategoryResponse(CategoryBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# GalleryImage Schemas
class GalleryImageBase(BaseModel):
    image_url: str = Field(..., max_length=500)
    order: int = Field(default=0, ge=0)


class GalleryImageCreate(GalleryImageBase):
    pass


class GalleryImageResponse(GalleryImageBase):
    id: int
    gallery_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# User Schema (for nested response)
class UserBasicInfo(BaseModel):
    id: int
    username: str
    email: str

    model_config = ConfigDict(from_attributes=True)


# Gallery Schemas
class GalleryBase(BaseModel):
    title: str = Field(..., max_length=200)
    content: str = Field(..., min_length=1)
    category_id: int = Field(..., gt=0)


class GalleryCreate(GalleryBase):
    images: List[GalleryImageCreate] = Field(default_factory=list)


class GalleryUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = None
    category_id: Optional[int] = Field(None, gt=0)
    images: Optional[List[GalleryImageCreate]] = None


class GalleryResponse(GalleryBase):
    id: int
    user_id: int
    view_count: int
    like_count: int
    dislike_count: int
    created_at: datetime
    updated_at: datetime

    # Nested relationships
    user: UserBasicInfo
    category: CategoryResponse
    images: List[GalleryImageResponse]

    model_config = ConfigDict(from_attributes=True)


class GalleryListResponse(BaseModel):
    id: int
    title: str
    thumbnail: Optional[str] = None  # First image URL
    view_count: int
    like_count: int
    created_at: datetime

    # Nested relationships
    user: UserBasicInfo
    category: CategoryResponse

    model_config = ConfigDict(from_attributes=True)
