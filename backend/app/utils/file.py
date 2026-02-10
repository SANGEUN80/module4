"""
파일 업로드 관련 유틸리티 함수
"""

import os
import uuid
from pathlib import Path
from typing import List

from fastapi import UploadFile, HTTPException, status


# 허용된 이미지 확장자 및 MIME 타입
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
ALLOWED_IMAGE_MIMES = {
    "image/jpeg",
    "image/png",
    "image/gif",
    "image/webp"
}

# 허용된 동영상 확장자 및 MIME 타입
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
ALLOWED_VIDEO_MIMES = {
    "video/mp4",
    "video/quicktime",
    "video/x-msvideo",
    "video/x-matroska",
    "video/webm"
}

# 최대 파일 크기
MAX_FILE_SIZE = 10 * 1024 * 1024  # 이미지: 10MB
MAX_VIDEO_SIZE = 100 * 1024 * 1024  # 동영상: 100MB


def validate_image_file(file: UploadFile) -> None:
    """
    이미지 파일을 검증합니다.

    Args:
        file: 업로드된 파일

    Raises:
        HTTPException: 파일이 유효하지 않은 경우
    """
    # MIME 타입 검증
    if file.content_type not in ALLOWED_IMAGE_MIMES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"허용되지 않는 파일 형식입니다. 허용된 형식: {', '.join(ALLOWED_IMAGE_MIMES)}"
        )

    # 파일 확장자 검증
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"허용되지 않는 파일 확장자입니다. 허용된 확장자: {', '.join(ALLOWED_IMAGE_EXTENSIONS)}"
        )


def validate_video_file(file: UploadFile) -> None:
    """
    동영상 파일을 검증합니다.

    Args:
        file: 업로드된 파일

    Raises:
        HTTPException: 파일이 유효하지 않은 경우
    """
    # MIME 타입 검증
    if file.content_type not in ALLOWED_VIDEO_MIMES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"허용되지 않는 파일 형식입니다. 허용된 형식: {', '.join(ALLOWED_VIDEO_MIMES)}"
        )

    # 파일 확장자 검증
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_VIDEO_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"허용되지 않는 파일 확장자입니다. 허용된 확장자: {', '.join(ALLOWED_VIDEO_EXTENSIONS)}"
        )


async def save_upload_file(file: UploadFile, directory: str, file_type: str = "image") -> str:
    """
    업로드된 파일을 저장하고 URL을 반환합니다.

    Args:
        file: 업로드된 파일
        directory: 저장할 디렉토리 경로 (예: "uploads/images")
        file_type: 파일 타입 ("image" 또는 "video")

    Returns:
        저장된 파일의 URL 경로 (예: "/uploads/images/uuid.jpg")

    Raises:
        HTTPException: 파일 크기가 초과되거나 저장에 실패한 경우
    """
    # 파일 검증
    if file_type == "image":
        validate_image_file(file)
        max_size = MAX_FILE_SIZE
    elif file_type == "video":
        validate_video_file(file)
        max_size = MAX_VIDEO_SIZE
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="file_type은 'image' 또는 'video'만 가능합니다."
        )

    # 디렉토리 생성
    Path(directory).mkdir(parents=True, exist_ok=True)

    # UUID로 고유 파일명 생성
    file_ext = Path(file.filename).suffix.lower()
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = Path(directory) / unique_filename

    # 파일 저장
    try:
        contents = await file.read()

        # 파일 크기 검증
        if len(contents) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"파일 크기가 최대 허용 크기({max_size / 1024 / 1024}MB)를 초과했습니다."
            )

        with open(file_path, "wb") as f:
            f.write(contents)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"파일 저장 중 오류가 발생했습니다: {str(e)}"
        )
    finally:
        await file.seek(0)  # 파일 포인터 초기화

    # URL 경로 반환 (uploads/images -> /uploads/images)
    url_path = f"/{directory.replace(os.sep, '/')}/{unique_filename}"
    return url_path


async def save_multiple_files(files: List[UploadFile], directory: str, max_count: int = 10, file_type: str = "image") -> List[str]:
    """
    여러 파일을 저장하고 URL 목록을 반환합니다.

    Args:
        files: 업로드된 파일 목록
        directory: 저장할 디렉토리 경로
        max_count: 최대 파일 개수 (기본 10개)
        file_type: 파일 타입 ("image" 또는 "video")

    Returns:
        저장된 파일들의 URL 목록

    Raises:
        HTTPException: 파일 개수가 초과되거나 저장에 실패한 경우
    """
    if len(files) > max_count:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"최대 {max_count}개의 파일만 업로드할 수 있습니다."
        )

    file_urls = []
    for file in files:
        url = await save_upload_file(file, directory, file_type)
        file_urls.append(url)

    return file_urls
