"""
동영상 업로드 API 테스트
"""

import io
import pytest
from fastapi import status


@pytest.fixture
def auth_headers(client):
    """인증 헤더 생성 (로그인)"""
    # 회원가입
    response = client.post(
        "/api/auth/register",
        json={
            "username": "videouser",
            "email": "video@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == status.HTTP_201_CREATED

    # 로그인
    response = client.post(
        "/api/auth/login",
        json={
            "email": "video@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == status.HTTP_200_OK
    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_upload_video_endpoint_exists(client):
    """동영상 업로드 엔드포인트 존재 확인"""
    # 인증 없이 요청하면 401 에러 (엔드포인트는 존재함)
    response = client.post("/api/upload/video")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_upload_multiple_videos_endpoint_exists(client):
    """다중 동영상 업로드 엔드포인트 존재 확인"""
    # 인증 없이 요청하면 401 에러 (엔드포인트는 존재함)
    response = client.post("/api/upload/videos")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_upload_video_wrong_type(client, auth_headers):
    """잘못된 파일 형식 업로드 테스트"""
    # 텍스트 파일을 동영상으로 위장
    fake_video = io.BytesIO(b"This is not a video")

    response = client.post(
        "/api/upload/video",
        files={"file": ("test.txt", fake_video, "text/plain")},
        headers=auth_headers
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "허용되지 않는" in response.json()["detail"]


def test_upload_video_no_file(client, auth_headers):
    """파일 없이 업로드 시도 테스트"""
    response = client.post(
        "/api/upload/video",
        headers=auth_headers
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_image_upload_still_works(client, auth_headers):
    """이미지 업로드가 여전히 작동하는지 확인"""
    # 작은 PNG 이미지 (1x1 픽셀 투명)
    fake_image = io.BytesIO(
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
        b'\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01'
        b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    )

    response = client.post(
        "/api/upload/image",
        files={"file": ("test.png", fake_image, "image/png")},
        headers=auth_headers
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert "image_url" in response.json()
    assert "/uploads/images/" in response.json()["image_url"]
