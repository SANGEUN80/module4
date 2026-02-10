"""
JWT 토큰 생성 및 검증 유틸리티

jose 라이브러리를 사용하여 JWT 액세스 토큰을 생성하고 검증합니다.
"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt

# JWT 설정 (향후 환경변수로 관리 예정)
SECRET_KEY = "your-secret-key-change-this-in-production"  # TODO: 환경변수로 이동
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 30


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    JWT 액세스 토큰을 생성합니다.

    Args:
        data: 토큰에 포함할 데이터 (보통 {"sub": user_id})
        expires_delta: 토큰 만료 시간 (기본값: 30일)

    Returns:
        인코딩된 JWT 토큰 문자열
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """
    JWT 토큰을 검증하고 디코딩합니다.

    Args:
        token: 검증할 JWT 토큰

    Returns:
        디코딩된 페이로드 (dict) 또는 실패 시 None
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
