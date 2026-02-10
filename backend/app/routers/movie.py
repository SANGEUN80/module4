"""
영화 관련 API 라우터

영화 CRUD 엔드포인트를 제공합니다.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional, List

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.movie import Movie
from app.models.movie_category import MovieCategory
from app.models.movie_image import MovieImage
from app.models.user import User
from app.models.movie_vote import MovieVote
from app.schemas.movie import (
    MovieCreate,
    MovieUpdate,
    MovieResponse,
    MovieListResponse,
    MovieCategoryResponse,
)
from app.schemas.vote import (
    VoteRequest,
    VoteResponse,
    VoteStatusResponse,
)

router = APIRouter(prefix="/api/movies", tags=["movies"])


@router.get("/categories", response_model=List[MovieCategoryResponse])
def get_movie_categories(db: Session = Depends(get_db)):
    """
    영화 카테고리 목록 조회

    Args:
        db: 데이터베이스 세션

    Returns:
        영화 카테고리 목록
    """
    categories = db.query(MovieCategory).all()
    return categories


@router.get("", response_model=dict)
def get_movies(
    category: Optional[str] = Query(None, description="카테고리 slug"),
    page: int = Query(1, ge=1, description="페이지 번호"),
    limit: int = Query(20, ge=1, le=100, description="페이지당 항목 수"),
    sort: str = Query("latest", description="정렬 방식 (latest/popular/views)"),
    search: Optional[str] = Query(None, description="검색어 (제목)"),
    db: Session = Depends(get_db)
):
    """
    영화 목록 조회 (페이지네이션 + 필터링 + 정렬 + 검색)

    Args:
        category: 카테고리 slug (선택)
        page: 페이지 번호 (기본값: 1)
        limit: 페이지당 항목 수 (기본값: 20)
        sort: 정렬 방식 (latest/popular/views)
        search: 검색어 (제목)
        db: 데이터베이스 세션

    Returns:
        items: 영화 목록
        total: 전체 영화 수
        page: 현재 페이지
        limit: 페이지당 항목 수
    """
    # 쿼리 시작
    query = db.query(Movie)

    # 카테고리 필터링
    if category:
        category_obj = db.query(MovieCategory).filter(MovieCategory.slug == category).first()
        if not category_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="카테고리를 찾을 수 없습니다."
            )
        query = query.filter(Movie.category_id == category_obj.id)

    # 검색
    if search:
        query = query.filter(Movie.title.contains(search))

    # 정렬
    if sort == "popular":
        query = query.order_by(desc(Movie.like_count), desc(Movie.created_at))
    elif sort == "views":
        query = query.order_by(desc(Movie.view_count), desc(Movie.created_at))
    else:  # latest
        query = query.order_by(desc(Movie.created_at))

    # 전체 개수
    total = query.count()

    # 페이지네이션
    offset = (page - 1) * limit
    movies = query.offset(offset).limit(limit).all()

    # MovieListResponse로 변환 (thumbnail 추가)
    items = []
    for movie in movies:
        # 첫 번째 이미지를 thumbnail로 사용
        thumbnail = None
        if movie.images:
            thumbnail = movie.images[0].image_url

        items.append(
            MovieListResponse(
                id=movie.id,
                title=movie.title,
                thumbnail=thumbnail,
                view_count=movie.view_count,
                like_count=movie.like_count,
                created_at=movie.created_at,
                user=movie.user,
                category=movie.category,
            )
        )

    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
    }


@router.get("/{id}", response_model=MovieResponse)
def get_movie(id: int, db: Session = Depends(get_db)):
    """
    영화 상세 조회 (조회수 증가)

    Args:
        id: 영화 ID
        db: 데이터베이스 세션

    Returns:
        영화 상세 정보

    Raises:
        HTTPException 404: 영화를 찾을 수 없는 경우
    """
    movie = db.query(Movie).filter(Movie.id == id).first()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="영화를 찾을 수 없습니다."
        )

    # 조회수 증가
    movie.view_count += 1
    db.commit()
    db.refresh(movie)

    return movie


@router.post("", response_model=MovieResponse, status_code=status.HTTP_201_CREATED)
def create_movie(
    movie: MovieCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    영화 작성 (인증 필수)

    Args:
        movie: 영화 생성 정보
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Returns:
        생성된 영화 정보

    Raises:
        HTTPException 404: 카테고리를 찾을 수 없는 경우
    """
    # 카테고리 존재 확인
    category = db.query(MovieCategory).filter(MovieCategory.id == movie.category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="카테고리를 찾을 수 없습니다."
        )

    # 영화 생성
    db_movie = Movie(
        title=movie.title,
        content=movie.content,
        category_id=movie.category_id,
        user_id=current_user.id,
        view_count=0,
        like_count=0,
        dislike_count=0,
    )

    db.add(db_movie)
    db.commit()
    db.refresh(db_movie)

    # 이미지 추가
    for img in movie.images:
        db_image = MovieImage(
            movie_id=db_movie.id,
            image_url=img.image_url,
            order=img.order,
        )
        db.add(db_image)

    db.commit()
    db.refresh(db_movie)

    return db_movie


@router.put("/{id}", response_model=MovieResponse)
def update_movie(
    id: int,
    movie: MovieUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    영화 수정 (작성자 본인만 가능)

    Args:
        id: 영화 ID
        movie: 영화 수정 정보
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Returns:
        수정된 영화 정보

    Raises:
        HTTPException 404: 영화를 찾을 수 없는 경우
        HTTPException 403: 권한이 없는 경우
    """
    db_movie = db.query(Movie).filter(Movie.id == id).first()

    if not db_movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="영화를 찾을 수 없습니다."
        )

    # 권한 검증: 작성자 본인만 수정 가능
    if db_movie.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="영화를 수정할 권한이 없습니다."
        )

    # 제목 수정
    if movie.title is not None:
        db_movie.title = movie.title

    # 내용 수정
    if movie.content is not None:
        db_movie.content = movie.content

    # 카테고리 수정
    if movie.category_id is not None:
        category = db.query(MovieCategory).filter(MovieCategory.id == movie.category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="카테고리를 찾을 수 없습니다."
            )
        db_movie.category_id = movie.category_id

    # 이미지 수정
    if movie.images is not None:
        # 기존 이미지 삭제
        db.query(MovieImage).filter(MovieImage.movie_id == id).delete()

        # 새 이미지 추가
        for img in movie.images:
            db_image = MovieImage(
                movie_id=id,
                image_url=img.image_url,
                order=img.order,
            )
            db.add(db_image)

    db.commit()
    db.refresh(db_movie)

    return db_movie


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    영화 삭제 (작성자 본인만 가능)

    Args:
        id: 영화 ID
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Raises:
        HTTPException 404: 영화를 찾을 수 없는 경우
        HTTPException 403: 권한이 없는 경우
    """
    db_movie = db.query(Movie).filter(Movie.id == id).first()

    if not db_movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="영화를 찾을 수 없습니다."
        )

    # 권한 검증: 작성자 본인만 삭제 가능
    if db_movie.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="영화를 삭제할 권한이 없습니다."
        )

    # Cascade로 연관 이미지도 자동 삭제됨
    db.delete(db_movie)
    db.commit()

    return None


@router.post("/{id}/vote", response_model=VoteResponse)
def vote_movie(
    id: int,
    vote_request: VoteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    영화에 추천/비추천 투표 (인증 필수)

    Args:
        id: 영화 ID
        vote_request: 투표 타입 (like/dislike)
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Returns:
        투표 결과 (vote_type, like_count, dislike_count)

    Raises:
        HTTPException 404: 영화를 찾을 수 없는 경우
        HTTPException 400: 잘못된 vote_type인 경우

    동작:
        - 기존 투표가 없으면: 새 투표 생성, 카운트 증가
        - 같은 타입이면: 투표 삭제, 카운트 감소 (토글)
        - 다른 타입이면: vote_type 변경, 카운트 조정
    """
    # 영화 존재 확인
    movie = db.query(Movie).filter(Movie.id == id).first()
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="영화를 찾을 수 없습니다."
        )

    # vote_type 검증
    if vote_request.vote_type not in ["like", "dislike"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="vote_type은 'like' 또는 'dislike'만 가능합니다."
        )

    # 기존 투표 조회
    existing_vote = db.query(MovieVote).filter(
        MovieVote.movie_id == id,
        MovieVote.user_id == current_user.id
    ).first()

    if existing_vote:
        # 같은 타입이면: 투표 취소 (토글)
        if existing_vote.vote_type == vote_request.vote_type:
            db.delete(existing_vote)

            # 카운트 감소
            if vote_request.vote_type == "like":
                movie.like_count = max(0, movie.like_count - 1)
            else:
                movie.dislike_count = max(0, movie.dislike_count - 1)

            db.commit()
            db.refresh(movie)

            return VoteResponse(
                vote_type=None,
                like_count=movie.like_count,
                dislike_count=movie.dislike_count
            )

        # 다른 타입이면: 투표 변경
        else:
            # 이전 카운트 감소
            if existing_vote.vote_type == "like":
                movie.like_count = max(0, movie.like_count - 1)
            else:
                movie.dislike_count = max(0, movie.dislike_count - 1)

            # 새 카운트 증가
            if vote_request.vote_type == "like":
                movie.like_count += 1
            else:
                movie.dislike_count += 1

            # vote_type 변경
            existing_vote.vote_type = vote_request.vote_type

            db.commit()
            db.refresh(movie)

            return VoteResponse(
                vote_type=vote_request.vote_type,
                like_count=movie.like_count,
                dislike_count=movie.dislike_count
            )

    # 기존 투표가 없으면: 새 투표 생성
    else:
        new_vote = MovieVote(
            movie_id=id,
            user_id=current_user.id,
            vote_type=vote_request.vote_type
        )
        db.add(new_vote)

        # 카운트 증가
        if vote_request.vote_type == "like":
            movie.like_count += 1
        else:
            movie.dislike_count += 1

        db.commit()
        db.refresh(movie)

        return VoteResponse(
            vote_type=vote_request.vote_type,
            like_count=movie.like_count,
            dislike_count=movie.dislike_count
        )


@router.delete("/{id}/vote", status_code=status.HTTP_204_NO_CONTENT)
def cancel_vote(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    영화 투표 취소 (인증 필수)

    Args:
        id: 영화 ID
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Raises:
        HTTPException 404: 영화 또는 투표를 찾을 수 없는 경우
    """
    # 영화 존재 확인
    movie = db.query(Movie).filter(Movie.id == id).first()
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="영화를 찾을 수 없습니다."
        )

    # 투표 조회
    vote = db.query(MovieVote).filter(
        MovieVote.movie_id == id,
        MovieVote.user_id == current_user.id
    ).first()

    if not vote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="투표를 찾을 수 없습니다."
        )

    # 카운트 감소
    if vote.vote_type == "like":
        movie.like_count = max(0, movie.like_count - 1)
    else:
        movie.dislike_count = max(0, movie.dislike_count - 1)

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
    현재 사용자의 영화 투표 상태 조회 (인증 필수)

    Args:
        id: 영화 ID
        db: 데이터베이스 세션
        current_user: 현재 로그인한 사용자

    Returns:
        투표 상태 (vote_type: like/dislike/null)

    Raises:
        HTTPException 404: 영화를 찾을 수 없는 경우
    """
    # 영화 존재 확인
    movie = db.query(Movie).filter(Movie.id == id).first()
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="영화를 찾을 수 없습니다."
        )

    # 투표 조회
    vote = db.query(MovieVote).filter(
        MovieVote.movie_id == id,
        MovieVote.user_id == current_user.id
    ).first()

    return VoteStatusResponse(
        vote_type=vote.vote_type if vote else None
    )
