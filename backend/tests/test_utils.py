"""
유틸리티 함수 테스트

비밀번호 해싱/검증 및 JWT 토큰 생성/검증 기능을 테스트합니다.
"""

from datetime import timedelta

import pytest

from app.utils.security import hash_password, verify_password
from app.utils.jwt import create_access_token, decode_access_token


class TestPasswordUtils:
    """비밀번호 해싱 및 검증 테스트"""

    def test_hash_password(self):
        """비밀번호가 정상적으로 해싱되는지 테스트"""
        password = "test_password123"
        hashed = hash_password(password)

        # 해싱된 비밀번호는 원본과 달라야 함
        assert hashed != password
        # 해싱된 비밀번호는 문자열이어야 함
        assert isinstance(hashed, str)
        # bcrypt는 항상 60자 길이의 문자열을 반환
        assert len(hashed) == 60

    def test_hash_password_different_hashes(self):
        """같은 비밀번호도 매번 다른 해시를 생성하는지 테스트 (salt)"""
        password = "same_password"
        hash1 = hash_password(password)
        hash2 = hash_password(password)

        # bcrypt는 salt를 사용하므로 매번 다른 해시가 생성됨
        assert hash1 != hash2

    def test_verify_password_correct(self):
        """올바른 비밀번호 검증 테스트"""
        password = "correct_password"
        hashed = hash_password(password)

        # 올바른 비밀번호는 True를 반환해야 함
        assert verify_password(password, hashed) is True

    def test_verify_password_incorrect(self):
        """잘못된 비밀번호 검증 테스트"""
        password = "correct_password"
        wrong_password = "wrong_password"
        hashed = hash_password(password)

        # 잘못된 비밀번호는 False를 반환해야 함
        assert verify_password(wrong_password, hashed) is False

    def test_verify_password_empty(self):
        """빈 비밀번호 검증 테스트"""
        password = "test_password"
        hashed = hash_password(password)

        # 빈 문자열은 False를 반환해야 함
        assert verify_password("", hashed) is False


class TestJWTUtils:
    """JWT 토큰 생성 및 디코딩 테스트"""

    def test_create_access_token(self):
        """JWT 토큰이 정상적으로 생성되는지 테스트"""
        data = {"sub": "123"}
        token = create_access_token(data)

        # 토큰이 문자열이어야 함
        assert isinstance(token, str)
        # JWT 토큰은 점(.)으로 구분된 3개 부분으로 구성
        assert len(token.split(".")) == 3

    def test_create_access_token_with_expiration(self):
        """만료 시간을 지정한 토큰 생성 테스트"""
        data = {"sub": "123"}
        expires_delta = timedelta(minutes=15)
        token = create_access_token(data, expires_delta=expires_delta)

        # 토큰이 정상 생성되어야 함
        assert isinstance(token, str)
        assert len(token.split(".")) == 3

    def test_decode_access_token_valid(self):
        """유효한 JWT 토큰 디코딩 테스트"""
        user_id = "123"
        data = {"sub": user_id}
        token = create_access_token(data)

        # 토큰 디코딩
        payload = decode_access_token(token)

        # 페이로드가 딕셔너리여야 함
        assert isinstance(payload, dict)
        # subject가 올바르게 포함되어야 함
        assert payload["sub"] == user_id
        # 만료 시간이 포함되어야 함
        assert "exp" in payload

    def test_decode_access_token_invalid(self):
        """잘못된 JWT 토큰 디코딩 테스트"""
        invalid_token = "invalid.token.here"

        # 잘못된 토큰은 None을 반환해야 함
        payload = decode_access_token(invalid_token)
        assert payload is None

    def test_decode_access_token_empty(self):
        """빈 토큰 디코딩 테스트"""
        # 빈 토큰은 None을 반환해야 함
        payload = decode_access_token("")
        assert payload is None

    def test_decode_access_token_malformed(self):
        """형식이 잘못된 토큰 디코딩 테스트"""
        malformed_tokens = [
            "not.a.valid.jwt.token",
            "only-one-part",
            "two.parts",
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid.signature"
        ]

        for token in malformed_tokens:
            payload = decode_access_token(token)
            assert payload is None, f"Token '{token}' should return None"

    def test_token_roundtrip(self):
        """토큰 생성 후 디코딩 전체 과정 테스트"""
        user_data = {
            "sub": "456",
            "username": "testuser",
            "email": "test@example.com"
        }

        # 토큰 생성
        token = create_access_token(user_data)

        # 토큰 디코딩
        payload = decode_access_token(token)

        # 원본 데이터가 보존되어야 함
        assert payload is not None
        assert payload["sub"] == user_data["sub"]
        assert payload["username"] == user_data["username"]
        assert payload["email"] == user_data["email"]
