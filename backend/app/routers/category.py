"""
카테고리 관련 API 라우터

카테고리 목록 조회 엔드포인트를 제공합니다.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.category import Category
from app.schemas.gallery import CategoryResponse

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("", response_model=List[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    """
    전체 카테고리 목록 조회

    Args:
        db: 데이터베이스 세션

    Returns:
        카테고리 목록
    """
    categories = db.query(Category).order_by(Category.name).all()
    return categories
