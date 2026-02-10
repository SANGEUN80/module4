"""
갤러리 관련 API 라우터

갤러리 CRUD 엔드포인트를 제공합니다.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.gallery import Gallery
from app.models.category import Category
from app.models.gallery_image import GalleryImage
from app.models.user import User
from app.models.vote import GalleryVote
from app.schemas.gallery import (
    GalleryCreate,
    GalleryUpdate,
    GalleryResponse,
    GalleryListResponse,
)
from app.schemas.vote import (
    VoteRequest,
    VoteResponse,
    VoteStatusResponse,
)
from typing import List

router = APIRouter(prefix="/api/galleries", tags=["galleries"])


@router.get("", response_model=dict)
def get_galleries(
    category: Optional[str] = Query(None, description="카테고리 slug"),
    page: int = Query(1, ge=1, description="페이지 번호"),
    limit: int = Query(20, ge=1, le=100, description="페이지당 항목 수"),
    sort: str = Query("latest", description="정렬 방식 (latest/popular/views)"),
    db: Session = Depends(get_db)
):
    """
    갤러리 목록 조회 (페이지네이션 + 필터링 + 정렬)

    Args:
        category: 카테고리 slug (선택)
        page: 페이지 번호 (기본값: 1)
        limit: 페이지당 항목 수 (기본값: 20)
        sort: 정렬 방식 (latest/popular/views)
        db: 데이터베이스 세션

    Returns:
        items: 갤러리 목록
        total: 전체 갤러리 수
        page: 현재 페이지
        limit: 페이지당 항목 수
    """
    # 쿼리 시작
    query = db.query(Gallery)

    # 카테고리 필터링
    if category:
        category_obj = db.query(Category).filter(Category.slug == category).first()
        if not category_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="카테고리를 찾을 수 없습니다."
            )
        query = query.filter(Gallery.category_id == category_obj.id)

    # 정렬
    if sort == "popular":
        query = query.order_by(desc(Gallery.like_count), desc(Gallery.created_at))
    elif sort == "views":
        query = query.order_by(desc(Gallery.view_count), desc(Gallery.created_at))
    else:  # latest
        query = query.order_by(desc(Gallery.created_at))

    # 전체 개수
    total = query.count()

    # 페이지네이션
    offset = (page - 1) * limit
    galleries = query.offset(offset).limit(limit).all()

    # GalleryListResponse로 변환 (thumbnail 추가)
    items = []
    for gallery in galleries:
        # 첫 번째 이미지를 thumbnail로 사용
        thumbnail = None
        if gallery.images:
            thumbnail = gallery.images[0].image_url

        items.append(
            GalleryListResponse(
                id=gallery.id,
                title=gallery.title,
                thumbnail=thumbnail,
                view_count=gallery.view_count,
                like_count=gallery.like_count,
                created_at=gallery.created_at,
                user=gallery.user,
                category=gallery.category,
            )
        )

    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
    }


@router.get("/popular", response_model=List[GalleryListResponse])
def get_popular_galleries(
    limit: int = Query(default=10, le=50, description="조회할 갤러리 수"),
    db: Session = Depends(get_db)
):
    """
    인기 갤러리 목록 조회 (like_count 기준 내림차순)

    Args:
        limit: 조회할 갤러리 수 (기본값: 10, 최대: 50)
        db: 데이터베이스 세션

    Returns:
        인기 갤러리 목록 (like_count 내림차순)
    """
    # like_count 내림차순으로 정렬
    galleries = (
        db.query(Gallery)
        .order_by(desc(Gallery.like_count))
        .limit(limit)
        .all()
    )

    # GalleryListResponse로 변환 (thumbnail 추가)
    items = []
    for gallery in galleries:
        # 첫 번째 이미지를 thumbnail로 사용
        thumbnail = None
        if gallery.images:
            thumbnail = gallery.images[0].image_url

        items.append(
            GalleryListResponse(
                id=gallery.id,
                title=gallery.title,
                thumbnail=thumbnail,
                view_count=gallery.view_count,
                like_count=gallery.like_count,
                created_at=gallery.created_at,
                user=gallery.user,
                category=gallery.category,
            )
        )

    return items


@router.get("/{id}", response_model=GalleryResponse)
def get_gallery(id: int, db: Session = Depends(get_db)):
    """
    갤러리 상세 조회 (조회수 증가)

    Args:
        id: 갤러리 ID
        db: 데이터베이스 세션

    Returns:
        갤러리 상세 정보

    Raises:
        HTTPException 404: 갤러리를 찾을 수 없는 경우
    """
    gallery = db.query(Gallery).filter(Gallery.id == id).first()

    if not gallery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="갤러리를 찾을 수 없습니다."
        )

    # 조회수 증가
    gallery.view_count += 1
    db.commit()
    db.refresh(gallery)

    return gallery


@router.post("", response_model=GalleryResponse, status_code=status.HTTP_201_CREATED)
def create_gallery(
    gallery: GalleryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    갤러리 작성 (인증 필수)

    Args:
        gallery: 갤러리 생성 정보
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Returns:
        생성된 갤러리 정보

    Raises:
        HTTPException 404: 카테고리를 찾을 수 없는 경우
    """
    # 카테고리 존재 확인
    category = db.query(Category).filter(Category.id == gallery.category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="카테고리를 찾을 수 없습니다."
        )

    # 갤러리 생성
    db_gallery = Gallery(
        title=gallery.title,
        content=gallery.content,
        category_id=gallery.category_id,
        user_id=current_user.id,
        view_count=0,
        like_count=0,
        dislike_count=0,
    )

    db.add(db_gallery)
    db.commit()
    db.refresh(db_gallery)

    # 이미지 추가
    for img in gallery.images:
        db_image = GalleryImage(
            gallery_id=db_gallery.id,
            image_url=img.image_url,
            order=img.order,
        )
        db.add(db_image)

    db.commit()
    db.refresh(db_gallery)

    return db_gallery


@router.put("/{id}", response_model=GalleryResponse)
def update_gallery(
    id: int,
    gallery: GalleryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    갤러리 수정 (작성자 본인만 가능)

    Args:
        id: 갤러리 ID
        gallery: 갤러리 수정 정보
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Returns:
        수정된 갤러리 정보

    Raises:
        HTTPException 404: 갤러리를 찾을 수 없는 경우
        HTTPException 403: 권한이 없는 경우
    """
    db_gallery = db.query(Gallery).filter(Gallery.id == id).first()

    if not db_gallery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="갤러리를 찾을 수 없습니다."
        )

    # 권한 검증: 작성자 본인만 수정 가능
    if db_gallery.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="갤러리를 수정할 권한이 없습니다."
        )

    # 제목 수정
    if gallery.title is not None:
        db_gallery.title = gallery.title

    # 내용 수정
    if gallery.content is not None:
        db_gallery.content = gallery.content

    # 카테고리 수정
    if gallery.category_id is not None:
        category = db.query(Category).filter(Category.id == gallery.category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="카테고리를 찾을 수 없습니다."
            )
        db_gallery.category_id = gallery.category_id

    # 이미지 수정
    if gallery.images is not None:
        # 기존 이미지 삭제
        db.query(GalleryImage).filter(GalleryImage.gallery_id == id).delete()

        # 새 이미지 추가
        for img in gallery.images:
            db_image = GalleryImage(
                gallery_id=id,
                image_url=img.image_url,
                order=img.order,
            )
            db.add(db_image)

    db.commit()
    db.refresh(db_gallery)

    return db_gallery


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_gallery(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    갤러리 삭제 (작성자 본인만 가능)

    Args:
        id: 갤러리 ID
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Raises:
        HTTPException 404: 갤러리를 찾을 수 없는 경우
        HTTPException 403: 권한이 없는 경우
    """
    db_gallery = db.query(Gallery).filter(Gallery.id == id).first()

    if not db_gallery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="갤러리를 찾을 수 없습니다."
        )

    # 권한 검증: 작성자 본인만 삭제 가능
    if db_gallery.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="갤러리를 삭제할 권한이 없습니다."
        )

    # Cascade로 연관 이미지도 자동 삭제됨
    db.delete(db_gallery)
    db.commit()

    return None


@router.post("/{id}/vote", response_model=VoteResponse)
def vote_gallery(
    id: int,
    vote_request: VoteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    갤러리에 추천/비추천 투표 (인증 필수)

    Args:
        id: 갤러리 ID
        vote_request: 투표 타입 (like/dislike)
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Returns:
        투표 결과 (vote_type, like_count, dislike_count)

    Raises:
        HTTPException 404: 갤러리를 찾을 수 없는 경우
        HTTPException 400: 잘못된 vote_type인 경우

    동작:
        - 기존 투표가 없으면: 새 투표 생성, 카운트 증가
        - 같은 타입이면: 투표 삭제, 카운트 감소 (토글)
        - 다른 타입이면: vote_type 변경, 카운트 조정
    """
    # 갤러리 존재 확인
    gallery = db.query(Gallery).filter(Gallery.id == id).first()
    if not gallery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="갤러리를 찾을 수 없습니다."
        )

    # vote_type 검증 (Pydantic이 이미 검증하지만 명시적으로 확인)
    if vote_request.vote_type not in ["like", "dislike"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="vote_type은 'like' 또는 'dislike'만 가능합니다."
        )

    # 기존 투표 조회
    existing_vote = db.query(GalleryVote).filter(
        GalleryVote.gallery_id == id,
        GalleryVote.user_id == current_user.id
    ).first()

    if existing_vote:
        # 같은 타입이면: 투표 취소 (토글)
        if existing_vote.vote_type == vote_request.vote_type:
            db.delete(existing_vote)

            # 카운트 감소
            if vote_request.vote_type == "like":
                gallery.like_count = max(0, gallery.like_count - 1)
            else:
                gallery.dislike_count = max(0, gallery.dislike_count - 1)

            db.commit()
            db.refresh(gallery)

            return VoteResponse(
                vote_type=None,
                like_count=gallery.like_count,
                dislike_count=gallery.dislike_count
            )

        # 다른 타입이면: 투표 변경
        else:
            # 이전 카운트 감소
            if existing_vote.vote_type == "like":
                gallery.like_count = max(0, gallery.like_count - 1)
            else:
                gallery.dislike_count = max(0, gallery.dislike_count - 1)

            # 새 카운트 증가
            if vote_request.vote_type == "like":
                gallery.like_count += 1
            else:
                gallery.dislike_count += 1

            # vote_type 변경
            existing_vote.vote_type = vote_request.vote_type

            db.commit()
            db.refresh(gallery)

            return VoteResponse(
                vote_type=vote_request.vote_type,
                like_count=gallery.like_count,
                dislike_count=gallery.dislike_count
            )

    # 기존 투표가 없으면: 새 투표 생성
    else:
        new_vote = GalleryVote(
            gallery_id=id,
            user_id=current_user.id,
            vote_type=vote_request.vote_type
        )
        db.add(new_vote)

        # 카운트 증가
        if vote_request.vote_type == "like":
            gallery.like_count += 1
        else:
            gallery.dislike_count += 1

        db.commit()
        db.refresh(gallery)

        return VoteResponse(
            vote_type=vote_request.vote_type,
            like_count=gallery.like_count,
            dislike_count=gallery.dislike_count
        )


@router.delete("/{id}/vote", status_code=status.HTTP_204_NO_CONTENT)
def cancel_vote(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    갤러리 투표 취소 (인증 필수)

    Args:
        id: 갤러리 ID
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Raises:
        HTTPException 404: 갤러리 또는 투표를 찾을 수 없는 경우
    """
    # 갤러리 존재 확인
    gallery = db.query(Gallery).filter(Gallery.id == id).first()
    if not gallery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="갤러리를 찾을 수 없습니다."
        )

    # 투표 조회
    vote = db.query(GalleryVote).filter(
        GalleryVote.gallery_id == id,
        GalleryVote.user_id == current_user.id
    ).first()

    if not vote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="투표를 찾을 수 없습니다."
        )

    # 카운트 감소
    if vote.vote_type == "like":
        gallery.like_count = max(0, gallery.like_count - 1)
    else:
        gallery.dislike_count = max(0, gallery.dislike_count - 1)

    # 투표 삭제
    db.delete(vote)
    db.commit()

    return None


@router.get("/{id}/vote/status", response_model=VoteStatusResponse)
def get_vote_status(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    현재 사용자의 갤러리 투표 상태 조회 (인증 필수)

    Args:
        id: 갤러리 ID
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Returns:
        투표 상태 (vote_type: like/dislike/null)

    Raises:
        HTTPException 404: 갤러리를 찾을 수 없는 경우
    """
    # 갤러리 존재 확인
    gallery = db.query(Gallery).filter(Gallery.id == id).first()
    if not gallery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="갤러리를 찾을 수 없습니다."
        )

    # 투표 조회
    vote = db.query(GalleryVote).filter(
        GalleryVote.gallery_id == id,
        GalleryVote.user_id == current_user.id
    ).first()

    return VoteStatusResponse(
        vote_type=vote.vote_type if vote else None
    )
