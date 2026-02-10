"""
pytest 설정 및 공통 fixture

테스트용 데이터베이스와 TestClient를 제공합니다.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

# 테스트용 SQLite 데이터베이스 (in-memory)
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"

# 테스트용 엔진 생성
test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# 테스트용 세션 생성
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db():
    """
    테스트용 데이터베이스 세션 fixture

    각 테스트마다 새로운 데이터베이스를 생성하고, 테스트 종료 후 정리합니다.
    """
    # 테이블 생성
    Base.metadata.create_all(bind=test_engine)

    # 세션 생성
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        # 테이블 삭제 (다음 테스트를 위해 초기화)
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db):
    """
    FastAPI TestClient fixture

    테스트용 데이터베이스를 사용하도록 의존성을 오버라이드합니다.
    """
    # get_db 의존성을 테스트용 DB로 오버라이드
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    # TestClient 생성
    with TestClient(app) as test_client:
        yield test_client

    # 의존성 오버라이드 정리
    app.dependency_overrides.clear()
