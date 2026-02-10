import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock, MagicMock
from app.main import app

client = TestClient(app)


@patch("app.routers.search.os.getenv")
def test_google_search_without_api_key(mock_getenv):
    """API 키 없이 검색 시 빈 결과 반환"""
    mock_getenv.return_value = None

    response = client.get("/api/search/google?q=test")
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "test"
    assert data["totalResults"] == 0
    assert data["results"] == []


@patch("app.routers.search.os.getenv")
def test_google_search_with_query_parameter(mock_getenv):
    """쿼리 파라미터 검증 (API 키 없음)"""
    mock_getenv.return_value = None

    response = client.get("/api/search/google?q=FastAPI&num=5")
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "FastAPI"


def test_google_search_missing_query():
    """검색어 누락 시 422 에러"""
    response = client.get("/api/search/google")
    assert response.status_code == 422


def test_google_search_invalid_num():
    """num 파라미터 범위 검증 (1~10)"""
    # num이 0일 때
    response = client.get("/api/search/google?q=test&num=0")
    assert response.status_code == 422

    # num이 11일 때
    response = client.get("/api/search/google?q=test&num=11")
    assert response.status_code == 422


@patch("app.routers.search.httpx.AsyncClient")
@patch("app.routers.search.os.getenv")
def test_google_search_with_api_success(mock_getenv, mock_client_class):
    """API 키 있고 정상 응답"""
    # 환경 변수 mock
    mock_getenv.side_effect = lambda key: {
        "GOOGLE_API_KEY": "test_key",
        "GOOGLE_SEARCH_ENGINE_ID": "test_cx"
    }.get(key)

    # Mock 응답 데이터
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "searchInformation": {"totalResults": "1000"},
        "items": [
            {
                "title": "FastAPI",
                "link": "https://fastapi.tiangolo.com/",
                "snippet": "FastAPI framework, high performance",
                "displayLink": "fastapi.tiangolo.com"
            }
        ]
    }
    mock_response.raise_for_status = MagicMock()

    # AsyncClient mock 설정
    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.get = AsyncMock(return_value=mock_response)
    mock_client_class.return_value = mock_client

    response = client.get("/api/search/google?q=FastAPI")
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "FastAPI"
    assert data["totalResults"] == 1000
    assert len(data["results"]) == 1
    assert data["results"][0]["title"] == "FastAPI"


@patch("app.routers.search.httpx.AsyncClient")
@patch("app.routers.search.os.getenv")
def test_google_search_api_quota_exceeded(mock_getenv, mock_client_class):
    """할당량 초과 시 429 에러"""
    # 환경 변수 mock
    mock_getenv.side_effect = lambda key: {
        "GOOGLE_API_KEY": "test_key",
        "GOOGLE_SEARCH_ENGINE_ID": "test_cx"
    }.get(key)

    # Mock 429 응답
    from httpx import HTTPStatusError, Request, Response

    mock_response = MagicMock()
    mock_response.status_code = 429
    mock_response.raise_for_status.side_effect = HTTPStatusError(
        "429 error",
        request=Request("GET", "https://test.com"),
        response=Response(429)
    )

    # AsyncClient mock 설정
    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.get = AsyncMock(return_value=mock_response)
    mock_client_class.return_value = mock_client

    response = client.get("/api/search/google?q=test")
    assert response.status_code == 429
    assert "할당량" in response.json()["detail"]


@patch("app.routers.search.httpx.AsyncClient")
@patch("app.routers.search.os.getenv")
def test_google_search_api_forbidden(mock_getenv, mock_client_class):
    """API 키 유효하지 않음 - 403 에러"""
    # 환경 변수 mock
    mock_getenv.side_effect = lambda key: {
        "GOOGLE_API_KEY": "invalid_key",
        "GOOGLE_SEARCH_ENGINE_ID": "test_cx"
    }.get(key)

    # Mock 403 응답
    from httpx import HTTPStatusError, Request, Response

    mock_response = MagicMock()
    mock_response.status_code = 403
    mock_response.raise_for_status.side_effect = HTTPStatusError(
        "403 error",
        request=Request("GET", "https://test.com"),
        response=Response(403)
    )

    # AsyncClient mock 설정
    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.get = AsyncMock(return_value=mock_response)
    mock_client_class.return_value = mock_client

    response = client.get("/api/search/google?q=test")
    assert response.status_code == 403
    assert "유효하지 않" in response.json()["detail"]


@patch("app.routers.search.httpx.AsyncClient")
@patch("app.routers.search.os.getenv")
def test_google_search_timeout(mock_getenv, mock_client_class):
    """타임아웃 발생 시 504 에러"""
    # 환경 변수 mock
    mock_getenv.side_effect = lambda key: {
        "GOOGLE_API_KEY": "test_key",
        "GOOGLE_SEARCH_ENGINE_ID": "test_cx"
    }.get(key)

    from httpx import TimeoutException

    # AsyncClient mock 설정
    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.get = AsyncMock(side_effect=TimeoutException("Timeout"))
    mock_client_class.return_value = mock_client

    response = client.get("/api/search/google?q=test")
    assert response.status_code == 504
    assert "시간이 초과" in response.json()["detail"]


@patch("app.routers.search.os.getenv")
def test_google_search_default_num(mock_getenv):
    """num 파라미터 기본값 10"""
    mock_getenv.return_value = None

    response = client.get("/api/search/google?q=test")
    assert response.status_code == 200
    # num은 내부 로직에서 처리되므로 응답 구조만 확인
    data = response.json()
    assert "results" in data
    assert isinstance(data["results"], list)
