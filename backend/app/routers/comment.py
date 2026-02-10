from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.comment import Comment
from app.models.gallery import Gallery
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentUpdate, CommentResponse, CommentListResponse
from app.routers.auth import get_current_user

router = APIRouter(prefix="/api", tags=["comments"])


@router.get("/galleries/{gallery_id}/comments", response_model=CommentListResponse)
def get_comments(
    gallery_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    특정 갤러리의 댓글 목록 조회 (페이지네이션)
    - 최신순 정렬
    - user 정보 포함
    - 인증 불필요
    """
    # 갤러리 존재 확인
    gallery = db.query(Gallery).filter(Gallery.id == gallery_id).first()
    if not gallery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gallery with id {gallery_id} not found"
        )

    # 댓글 조회 (부모 댓글만, 대댓글은 제외)
    query = db.query(Comment).filter(
        Comment.gallery_id == gallery_id,
        Comment.parent_id.is_(None)
    ).options(
        joinedload(Comment.user),
        joinedload(Comment.replies).joinedload(Comment.user)
    )

    # 전체 개수
    total = query.count()

    # 페이지네이션 적용 및 정렬
    comments = query.order_by(Comment.created_at.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "items": comments,
        "total": total,
        "page": page,
        "limit": limit
    }


@router.post("/galleries/{gallery_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    gallery_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    댓글 작성
    - 인증 필수
    - parent_id가 있으면 대댓글로 처리
    """
    # 갤러리 존재 확인
    gallery = db.query(Gallery).filter(Gallery.id == gallery_id).first()
    if not gallery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gallery with id {gallery_id} not found"
        )

    # 부모 댓글 존재 확인 (대댓글인 경우)
    if comment_data.parent_id is not None:
        parent_comment = db.query(Comment).filter(Comment.id == comment_data.parent_id).first()
        if not parent_comment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Parent comment with id {comment_data.parent_id} not found"
            )
        # 부모 댓글이 같은 갤러리에 속하는지 확인
        if parent_comment.gallery_id != gallery_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Parent comment does not belong to this gallery"
            )

    # 댓글 생성
    new_comment = Comment(
        gallery_id=gallery_id,
        user_id=current_user.id,
        content=comment_data.content,
        parent_id=comment_data.parent_id
    )
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    # user 정보를 포함하여 반환
    return new_comment


@router.put("/comments/{comment_id}", response_model=CommentResponse)
def update_comment(
    comment_id: int,
    comment_data: CommentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    댓글 수정
    - 작성자 본인만 수정 가능
    """
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Comment with id {comment_id} not found"
        )

    # 작성자 확인
    if comment.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own comments"
        )

    # 댓글 수정
    comment.content = comment_data.content
    db.commit()
    db.refresh(comment)

    return comment


@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    댓글 삭제
    - 작성자 본인만 삭제 가능
    - Cascade로 대댓글도 함께 삭제
    """
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Comment with id {comment_id} not found"
        )

    # 작성자 확인
    if comment.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own comments"
        )

    # 댓글 삭제 (cascade로 대댓글도 함께 삭제됨)
    db.delete(comment)
    db.commit()

    return None
