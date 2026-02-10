"""
인증 관련 FastAPI 의존성

JWT 토큰을 검증하고 현재 사용자를 조회합니다.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.utils.jwt import decode_access_token

# OAuth2 인증 스키마 (토큰을 Authorization 헤더에서 추출)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    JWT 토큰을 검증하고 현재 로그인한 사용자를 반환합니다.

    Args:
        token: Authorization 헤더에서 추출한 JWT 토큰
        db: 데이터베이스 세션

    Returns:
        현재 사용자 객체 (User)

    Raises:
        HTTPException: 토큰이 유효하지 않거나 사용자를 찾을 수 없는 경우
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="인증 정보를 확인할 수 없습니다.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # JWT 토큰 디코딩
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception

    # 토큰에서 사용자 ID 추출
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    # 데이터베이스에서 사용자 조회
    try:
        user_id_int = int(user_id)
    except ValueError:
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id_int).first()
    if user is None:
        raise credentials_exception

    # 비활성화된 사용자 체크
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="비활성화된 사용자입니다."
        )

    return user
