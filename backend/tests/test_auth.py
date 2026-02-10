"""
인증 API 테스트

회원가입, 로그인, 사용자 정보 조회 엔드포인트를 테스트합니다.
"""

import pytest
from sqlalchemy.orm import Session

from app.models.user import User
from app.utils.security import hash_password


class TestRegisterAPI:
    """회원가입 API 테스트"""

    def test_register_user_success(self, client):
        """회원가입 성공 테스트 (201)"""
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        }

        response = client.post("/api/auth/register", json=user_data)

        # 상태 코드 확인
        assert response.status_code == 201

        # 응답 데이터 확인
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["email"] == user_data["email"]
        assert data["is_active"] is True
        assert "id" in data
        assert "created_at" in data

        # 비밀번호는 응답에 포함되지 않아야 함
        assert "password" not in data
        assert "hashed_password" not in data

    def test_register_duplicate_username(self, client, db):
        """중복된 username으로 회원가입 시도 (409)"""
        # 첫 번째 사용자 생성
        user_data = {
            "username": "duplicate_user",
            "email": "first@example.com",
            "password": "password123"
        }
        client.post("/api/auth/register", json=user_data)

        # 같은 username으로 두 번째 사용자 생성 시도
        user_data2 = {
            "username": "duplicate_user",  # 중복
            "email": "second@example.com",
            "password": "password456"
        }
        response = client.post("/api/auth/register", json=user_data2)

        # 409 Conflict 응답
        assert response.status_code == 409
        assert "사용자명" in response.json()["detail"]

    def test_register_duplicate_email(self, client, db):
        """중복된 email로 회원가입 시도 (409)"""
        # 첫 번째 사용자 생성
        user_data = {
            "username": "user1",
            "email": "duplicate@example.com",
            "password": "password123"
        }
        client.post("/api/auth/register", json=user_data)

        # 같은 email로 두 번째 사용자 생성 시도
        user_data2 = {
            "username": "user2",
            "email": "duplicate@example.com",  # 중복
            "password": "password456"
        }
        response = client.post("/api/auth/register", json=user_data2)

        # 409 Conflict 응답
        assert response.status_code == 409
        assert "이메일" in response.json()["detail"]

    def test_register_invalid_email(self, client):
        """잘못된 이메일 형식으로 회원가입 시도 (422)"""
        user_data = {
            "username": "testuser",
            "email": "invalid-email",  # 잘못된 형식
            "password": "password123"
        }

        response = client.post("/api/auth/register", json=user_data)

        # 422 Unprocessable Entity 응답 (Pydantic 검증 실패)
        assert response.status_code == 422

    def test_register_short_password(self, client):
        """짧은 비밀번호로 회원가입 시도 (422)"""
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "123"  # 6자 미만
        }

        response = client.post("/api/auth/register", json=user_data)

        # 422 Unprocessable Entity 응답
        assert response.status_code == 422

    def test_register_short_username(self, client):
        """짧은 사용자명으로 회원가입 시도 (422)"""
        user_data = {
            "username": "ab",  # 3자 미만
            "email": "test@example.com",
            "password": "password123"
        }

        response = client.post("/api/auth/register", json=user_data)

        # 422 Unprocessable Entity 응답
        assert response.status_code == 422


class TestLoginAPI:
    """로그인 API 테스트"""

    @pytest.fixture
    def registered_user(self, db):
        """테스트용 사용자 생성 fixture"""
        user = User(
            username="loginuser",
            email="login@example.com",
            hashed_password=hash_password("password123"),
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def test_login_success(self, client, registered_user):
        """로그인 성공 테스트 (200)"""
        login_data = {
            "username": "loginuser",
            "password": "password123"
        }

        response = client.post("/api/auth/login", json=login_data)

        # 상태 코드 확인
        assert response.status_code == 200

        # 응답 데이터 확인
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
        assert isinstance(data["access_token"], str)
        assert len(data["access_token"]) > 0

    def test_login_wrong_password(self, client, registered_user):
        """잘못된 비밀번호로 로그인 시도 (401)"""
        login_data = {
            "username": "loginuser",
            "password": "wrong_password"
        }

        response = client.post("/api/auth/login", json=login_data)

        # 401 Unauthorized 응답
        assert response.status_code == 401
        assert "올바르지 않습니다" in response.json()["detail"]

    def test_login_nonexistent_user(self, client):
        """존재하지 않는 사용자로 로그인 시도 (401)"""
        login_data = {
            "username": "nonexistent_user",
            "password": "password123"
        }

        response = client.post("/api/auth/login", json=login_data)

        # 401 Unauthorized 응답
        assert response.status_code == 401
        assert "올바르지 않습니다" in response.json()["detail"]

    def test_login_empty_credentials(self, client):
        """빈 인증 정보로 로그인 시도 (422)"""
        login_data = {
            "username": "",
            "password": ""
        }

        response = client.post("/api/auth/login", json=login_data)

        # 422 Unprocessable Entity 응답 (빈 문자열 허용 안 함)
        assert response.status_code in [401, 422]

    def test_login_inactive_user(self, client, db):
        """비활성화된 사용자로 로그인 시도 (403)"""
        # 비활성 사용자 생성
        inactive_user = User(
            username="inactive_user",
            email="inactive@example.com",
            hashed_password=hash_password("password123"),
            is_active=False  # 비활성
        )
        db.add(inactive_user)
        db.commit()

        login_data = {
            "username": "inactive_user",
            "password": "password123"
        }

        response = client.post("/api/auth/login", json=login_data)

        # 403 Forbidden 응답
        assert response.status_code == 403
        assert "비활성화" in response.json()["detail"]


class TestGetCurrentUserAPI:
    """현재 사용자 조회 API 테스트"""

    @pytest.fixture
    def authenticated_client(self, client, db):
        """인증된 클라이언트 fixture"""
        # 사용자 등록
        user_data = {
            "username": "authuser",
            "email": "auth@example.com",
            "password": "password123"
        }
        client.post("/api/auth/register", json=user_data)

        # 로그인
        login_data = {
            "username": "authuser",
            "password": "password123"
        }
        login_response = client.post("/api/auth/login", json=login_data)
        token = login_response.json()["access_token"]

        return client, token

    def test_get_current_user_success(self, authenticated_client):
        """인증된 사용자 정보 조회 성공 (200)"""
        client, token = authenticated_client

        # Authorization 헤더에 토큰 포함
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/auth/me", headers=headers)

        # 상태 코드 확인
        assert response.status_code == 200

        # 응답 데이터 확인
        data = response.json()
        assert data["username"] == "authuser"
        assert data["email"] == "auth@example.com"
        assert data["is_active"] is True
        assert "id" in data
        assert "created_at" in data

        # 비밀번호는 응답에 포함되지 않아야 함
        assert "password" not in data
        assert "hashed_password" not in data

    def test_get_current_user_no_token(self, client):
        """토큰 없이 사용자 정보 조회 시도 (401)"""
        response = client.get("/api/auth/me")

        # 401 Unauthorized 응답
        assert response.status_code == 401

    def test_get_current_user_invalid_token(self, client):
        """잘못된 토큰으로 사용자 정보 조회 시도 (401)"""
        headers = {"Authorization": "Bearer invalid.token.here"}
        response = client.get("/api/auth/me", headers=headers)

        # 401 Unauthorized 응답
        assert response.status_code == 401

    def test_get_current_user_malformed_header(self, client):
        """잘못된 형식의 Authorization 헤더 (401)"""
        # Bearer 키워드 없음
        headers = {"Authorization": "invalid_token"}
        response = client.get("/api/auth/me", headers=headers)

        # 401 Unauthorized 응답
        assert response.status_code == 401

    def test_get_current_user_expired_token(self, client, db):
        """만료된 토큰으로 사용자 정보 조회 시도 (401)"""
        from datetime import timedelta
        from app.utils.jwt import create_access_token

        # 이미 만료된 토큰 생성 (음수 시간)
        expired_token = create_access_token(
            data={"sub": "999"},
            expires_delta=timedelta(seconds=-1)
        )

        headers = {"Authorization": f"Bearer {expired_token}"}
        response = client.get("/api/auth/me", headers=headers)

        # 401 Unauthorized 응답
        assert response.status_code == 401
