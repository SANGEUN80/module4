"""
인증 관련 API 라우터

회원가입, 로그인, 현재 사용자 정보 조회 엔드포인트를 제공합니다.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserResponse
from app.utils.jwt import create_access_token
from app.utils.security import hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):
    """
    회원가입 엔드포인트

    Args:
        user: 사용자 생성 정보 (username, email, password)
        db: 데이터베이스 세션

    Returns:
        생성된 사용자 정보

    Raises:
        HTTPException 409: username 또는 email이 이미 존재하는 경우
    """
    # username 중복 체크
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 사용 중인 사용자명입니다."
        )

    # email 중복 체크
    existing_email = db.query(User).filter(User.email == user.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 사용 중인 이메일입니다."
        )

    # 비밀번호 해싱
    hashed_password = hash_password(user.password)

    # 새 사용자 생성
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        is_active=True
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user


@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    로그인 엔드포인트 (OAuth2 표준 form-data 형식)

    Args:
        form_data: OAuth2 form-data (username, password)
        db: 데이터베이스 세션

    Returns:
        액세스 토큰과 토큰 타입

    Raises:
        HTTPException 401: 인증 실패 (사용자 없음 또는 비밀번호 불일치)
    """
    # 사용자 조회
    user = db.query(User).filter(User.username == form_data.username).first()

    # 사용자 존재 여부 및 비밀번호 검증
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="사용자명 또는 비밀번호가 올바르지 않습니다.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 비활성화된 사용자 체크
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="비활성화된 사용자입니다."
        )

    # JWT 토큰 생성
    access_token = create_access_token(data={"sub": str(user.id)})

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """
    현재 로그인한 사용자 정보 조회

    Args:
        current_user: 인증된 현재 사용자 (JWT 토큰으로 검증)

    Returns:
        현재 사용자 정보
    """
    return current_user
