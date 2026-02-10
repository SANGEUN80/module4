"""
파일 업로드 API

이미지 업로드 관련 엔드포인트를 제공합니다.
"""

from typing import List

from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status
from pydantic import BaseModel

from app.dependencies.auth import get_current_user
from app.models.user import User
from app.utils.file import save_upload_file, save_multiple_files


router = APIRouter(prefix="/api/upload", tags=["upload"])


# 업로드 디렉토리
UPLOAD_DIR = "uploads/images"
VIDEO_UPLOAD_DIR = "uploads/videos"


# 응답 스키마
class ImageUploadResponse(BaseModel):
    """단일 이미지 업로드 응답"""
    image_url: str


class MultipleImageUploadResponse(BaseModel):
    """다중 이미지 업로드 응답"""
    image_urls: List[str]


class VideoUploadResponse(BaseModel):
    """단일 동영상 업로드 응답"""
    video_url: str


class MultipleVideoUploadResponse(BaseModel):
    """다중 동영상 업로드 응답"""
    video_urls: List[str]


@router.post("/image", response_model=ImageUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: UploadFile = File(..., description="업로드할 이미지 파일"),
    current_user: User = Depends(get_current_user)
):
    """
    단일 이미지를 업로드합니다.

    - **인증 필수**: 로그인한 사용자만 업로드 가능
    - **허용 형식**: JPG, JPEG, PNG, GIF, WEBP
    - **최대 크기**: 10MB
    - **파일명**: UUID로 자동 생성되어 중복 방지
    """
    image_url = await save_upload_file(file, UPLOAD_DIR)
    return {"image_url": image_url}


@router.post("/images", response_model=MultipleImageUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_multiple_images(
    files: List[UploadFile] = File(..., description="업로드할 이미지 파일 목록 (최대 10개)"),
    current_user: User = Depends(get_current_user)
):
    """
    여러 이미지를 한 번에 업로드합니다.

    - **인증 필수**: 로그인한 사용자만 업로드 가능
    - **허용 형식**: JPG, JPEG, PNG, GIF, WEBP
    - **최대 크기**: 각 파일당 10MB
    - **최대 개수**: 10개
    - **파일명**: UUID로 자동 생성되어 중복 방지
    """
    image_urls = await save_multiple_files(files, UPLOAD_DIR, max_count=10)
    return {"image_urls": image_urls}


@router.post("/video", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    file: UploadFile = File(..., description="업로드할 동영상 파일"),
    current_user: User = Depends(get_current_user)
):
    """
    단일 동영상을 업로드합니다.

    - **인증 필수**: 로그인한 사용자만 업로드 가능
    - **허용 형식**: MP4, MOV, AVI, MKV, WEBM
    - **최대 크기**: 100MB
    - **파일명**: UUID로 자동 생성되어 중복 방지
    """
    video_url = await save_upload_file(file, VIDEO_UPLOAD_DIR, file_type="video")
    return {"video_url": video_url}


@router.post("/videos", response_model=MultipleVideoUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_multiple_videos(
    files: List[UploadFile] = File(..., description="업로드할 동영상 파일 목록 (최대 5개)"),
    current_user: User = Depends(get_current_user)
):
    """
    여러 동영상을 한 번에 업로드합니다.

    - **인증 필수**: 로그인한 사용자만 업로드 가능
    - **허용 형식**: MP4, MOV, AVI, MKV, WEBM
    - **최대 크기**: 각 파일당 100MB
    - **최대 개수**: 5개
    - **파일명**: UUID로 자동 생성되어 중복 방지
    """
    video_urls = await save_multiple_files(files, VIDEO_UPLOAD_DIR, max_count=5, file_type="video")
    return {"video_urls": video_urls}
