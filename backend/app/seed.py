"""
더미 데이터 생성 스크립트

실행 방법:
cd backend
python -m app.seed
"""
import sys
import io
import random
from datetime import datetime, timedelta
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine, Base
from app.models import User, Category, Gallery, GalleryImage, GalleryVote, Comment

# Windows 환경에서 UTF-8 출력 설정
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


# 비밀번호 해싱
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """비밀번호를 해싱합니다."""
    return pwd_context.hash(password)


# 카테고리 데이터
CATEGORIES = [
    {"name": "여행", "slug": "travel", "description": "여행 관련 게시글"},
    {"name": "캠핑", "slug": "camping", "description": "캠핑 및 아웃도어 활동"},
    {"name": "요리", "slug": "cooking", "description": "요리 레시피 및 맛집"},
    {"name": "야구", "slug": "baseball", "description": "야구 관련 이야기"},
    {"name": "축구", "slug": "soccer", "description": "축구 관련 이야기"},
    {"name": "자유게시판", "slug": "free", "description": "자유로운 주제의 게시글"},
]


# 갤러리 제목 템플릿
GALLERY_TITLES = {
    "travel": [
        "제주도 3박 4일 여행 후기",
        "유럽 배낭여행 꿀팁 공유",
        "부산 여행 추천 코스",
        "일본 도쿄 여행 사진",
        "강원도 겨울 여행지",
        "국내 힐링 여행지 추천",
        "동남아 여행 준비물",
        "서울 근교 드라이브 코스",
    ],
    "camping": [
        "캠핑 초보자 장비 추천",
        "가을 캠핑 명소 소개",
        "차박 캠핑 준비물",
        "캠핑 요리 레시피",
        "캠핑장 예약 팁",
        "백패킹 코스 추천",
        "캠핑용 텐트 비교",
        "캠핑장 후기 공유",
    ],
    "cooking": [
        "집에서 만드는 파스타",
        "초간단 한끼 레시피",
        "다이어트 식단 추천",
        "맛있는 김치찌개 만들기",
        "홈베이킹 도전기",
        "주말 브런치 메뉴",
        "에어프라이어 요리",
        "건강한 샐러드 레시피",
    ],
    "baseball": [
        "올 시즌 MVP 예상",
        "우리 팀 경기 후기",
        "야구장 관람 팁",
        "역대 최고의 경기",
        "선수 트레이드 소식",
        "야구 룰 질문",
        "직관 후기 및 사진",
        "시즌 전망 분석",
    ],
    "soccer": [
        "월드컵 경기 리뷰",
        "우리 팀 전술 분석",
        "프리미어리그 순위 예상",
        "축구화 추천",
        "축구 경기 하이라이트",
        "축구 유망주 소개",
        "국가대표 경기 후기",
        "축구 관련 질문",
    ],
    "free": [
        "오늘 있었던 일",
        "요즘 관심사 공유",
        "추천할 만한 영화",
        "주말에 뭐하셨나요?",
        "좋은 책 추천해주세요",
        "일상 사진 공유",
        "취미 생활 이야기",
        "궁금한 것 있어요",
    ],
}


# Lorem Ipsum 텍스트
LOREM_PARAGRAPHS = [
    "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.",
    "Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.",
    "Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur.",
    "Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.",
    "Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudantium.",
    "Nemo enim ipsam voluptatem quia voluptas sit aspernatur aut odit aut fugit.",
    "Neque porro quisquam est, qui dolorem ipsum quia dolor sit amet, consectetur, adipisci velit.",
    "At vero eos et accusamus et iusto odio dignissimos ducimus qui blanditiis praesentium voluptatum deleniti atque corrupti.",
]


# 댓글 텍스트
COMMENT_TEXTS = [
    "좋은 정보 감사합니다!",
    "저도 다음에 가보고 싶네요.",
    "정말 유익한 글이에요.",
    "사진이 정말 멋지네요!",
    "공감합니다.",
    "궁금한 점이 있는데요...",
    "도움이 많이 되었습니다.",
    "저도 비슷한 경험이 있어요.",
    "추천합니다!",
    "다음 편도 기대할게요.",
    "질문이 하나 있습니다.",
    "정말 대단하시네요.",
    "저는 좀 다르게 생각하는데...",
    "좋은 글 잘 읽었습니다.",
    "구체적인 정보 부탁드려요.",
]


def generate_html_content(category_slug: str) -> str:
    """HTML 형식의 갤러리 콘텐츠를 생성합니다."""
    num_paragraphs = random.randint(3, 6)
    paragraphs = random.sample(LOREM_PARAGRAPHS, min(num_paragraphs, len(LOREM_PARAGRAPHS)))

    html_parts = ["<h2>소개</h2>"]

    for i, para in enumerate(paragraphs):
        if i == 0:
            html_parts.append(f"<p><strong>{para}</strong></p>")
        else:
            html_parts.append(f"<p>{para}</p>")

        # 랜덤하게 소제목 추가
        if random.random() > 0.7 and i < len(paragraphs) - 1:
            html_parts.append(f"<h2>세부 내용 {i + 1}</h2>")

    return "\n".join(html_parts)


def seed_categories(db: Session):
    """카테고리 데이터를 생성합니다."""
    print("🌱 카테고리 생성 중...")

    existing_count = db.query(Category).count()
    if existing_count > 0:
        print(f"   ⚠ 이미 {existing_count}개의 카테고리가 존재합니다. 건너뜁니다.")
        return

    for cat_data in CATEGORIES:
        category = Category(**cat_data)
        db.add(category)

    db.commit()
    print(f"   ✅ {len(CATEGORIES)}개의 카테고리 생성 완료")


def seed_users(db: Session, count: int = 10):
    """테스트 사용자를 생성합니다."""
    print(f"👤 사용자 {count}명 생성 중...")

    existing_count = db.query(User).count()
    if existing_count > 0:
        print(f"   ⚠ 이미 {existing_count}명의 사용자가 존재합니다. 건너뜁니다.")
        return

    hashed_pw = hash_password("password123")

    for i in range(1, count + 1):
        user = User(
            username=f"user{i}",
            email=f"user{i}@example.com",
            hashed_password=hashed_pw,
            is_active=True,
        )
        db.add(user)

    db.commit()
    print(f"   ✅ {count}명의 사용자 생성 완료 (비밀번호: password123)")


def seed_galleries(db: Session, count: int = 75):
    """갤러리 데이터를 생성합니다."""
    print(f"🖼️  갤러리 {count}개 생성 중...")

    existing_count = db.query(Gallery).count()
    if existing_count > 0:
        print(f"   ⚠ 이미 {existing_count}개의 갤러리가 존재합니다. 건너뜁니다.")
        return

    categories = db.query(Category).all()
    users = db.query(User).all()

    if not categories or not users:
        print("   ❌ 카테고리 또는 사용자가 없습니다. 먼저 생성해주세요.")
        return

    galleries_created = 0

    for i in range(count):
        category = random.choice(categories)
        user = random.choice(users)

        # 제목 선택
        titles = GALLERY_TITLES.get(category.slug, ["게시글 제목"])
        title = random.choice(titles)
        if random.random() > 0.5:
            title = f"{title} #{i + 1}"

        # 콘텐츠 생성
        content = generate_html_content(category.slug)

        # 랜덤한 과거 날짜
        days_ago = random.randint(1, 90)
        created_at = datetime.now() - timedelta(days=days_ago)

        # 갤러리 생성
        gallery = Gallery(
            title=title,
            content=content,
            category_id=category.id,
            user_id=user.id,
            view_count=random.randint(0, 1000),
            like_count=0,  # Vote에서 업데이트 예정
            dislike_count=0,
            created_at=created_at,
            updated_at=created_at,
        )
        db.add(gallery)
        db.flush()  # gallery.id를 얻기 위해

        # 이미지 추가 (1-3개) - Lorem Picsum 사용
        num_images = random.randint(1, 3)
        for img_idx in range(num_images):
            # Lorem Picsum - 안정적이고 확실히 작동하는 이미지 서비스
            # 각 이미지마다 고유한 ID를 사용하여 다른 이미지 표시
            image_id = random.randint(1, 1000)
            image_url = f"https://picsum.photos/id/{image_id}/800/600"

            gallery_image = GalleryImage(
                gallery_id=gallery.id,
                image_url=image_url,
                order=img_idx,
            )
            db.add(gallery_image)

        galleries_created += 1

        if (i + 1) % 10 == 0:
            db.commit()
            print(f"   진행 중... {i + 1}/{count}")

    db.commit()
    print(f"   ✅ {galleries_created}개의 갤러리 생성 완료")


def seed_votes(db: Session, count: int = 150):
    """랜덤 추천/비추천을 생성합니다."""
    print(f"👍 추천/비추천 {count}개 생성 중...")

    existing_count = db.query(GalleryVote).count()
    if existing_count > 0:
        print(f"   ⚠ 이미 {existing_count}개의 투표가 존재합니다. 건너뜁니다.")
        return

    galleries = db.query(Gallery).all()
    users = db.query(User).all()

    if not galleries or not users:
        print("   ❌ 갤러리 또는 사용자가 없습니다.")
        return

    votes_created = 0
    vote_pairs = set()  # (gallery_id, user_id) 중복 방지

    while votes_created < count:
        gallery = random.choice(galleries)
        user = random.choice(users)
        pair = (gallery.id, user.id)

        if pair in vote_pairs:
            continue

        vote_pairs.add(pair)
        vote_type = random.choice(["like", "dislike"])

        vote = GalleryVote(
            gallery_id=gallery.id,
            user_id=user.id,
            vote_type=vote_type,
        )
        db.add(vote)

        # Gallery의 카운트 업데이트
        if vote_type == "like":
            gallery.like_count += 1
        else:
            gallery.dislike_count += 1

        votes_created += 1

        if votes_created % 50 == 0:
            db.commit()
            print(f"   진행 중... {votes_created}/{count}")

    db.commit()
    print(f"   ✅ {votes_created}개의 투표 생성 완료")


def seed_comments(db: Session, count: int = 250):
    """랜덤 댓글을 생성합니다."""
    print(f"💬 댓글 {count}개 생성 중...")

    existing_count = db.query(Comment).count()
    if existing_count > 0:
        print(f"   ⚠ 이미 {existing_count}개의 댓글이 존재합니다. 건너뜁니다.")
        return

    galleries = db.query(Gallery).all()
    users = db.query(User).all()

    if not galleries or not users:
        print("   ❌ 갤러리 또는 사용자가 없습니다.")
        return

    comments_created = 0
    all_comments = []

    # 1차: 일반 댓글 생성
    for i in range(count):
        gallery = random.choice(galleries)
        user = random.choice(users)
        content = random.choice(COMMENT_TEXTS)

        # 랜덤한 과거 시간 (갤러리 생성 이후)
        days_ago = random.randint(0, 30)
        created_at = gallery.created_at + timedelta(days=days_ago)

        comment = Comment(
            gallery_id=gallery.id,
            user_id=user.id,
            content=content,
            parent_id=None,
            created_at=created_at,
            updated_at=created_at,
        )
        db.add(comment)
        all_comments.append(comment)
        comments_created += 1

        if (i + 1) % 50 == 0:
            db.commit()
            db.flush()
            print(f"   진행 중... {i + 1}/{count}")

    db.commit()
    db.flush()

    # 2차: 대댓글 생성 (30% 정도)
    reply_count = int(count * 0.3)
    print(f"   대댓글 {reply_count}개 추가 생성 중...")

    all_comment_ids = [c.id for c in db.query(Comment).all()]

    for i in range(reply_count):
        parent_comment_id = random.choice(all_comment_ids)
        parent_comment = db.query(Comment).filter(Comment.id == parent_comment_id).first()

        if not parent_comment:
            continue

        user = random.choice(users)
        content = random.choice(COMMENT_TEXTS)

        # 원댓글 이후 시간
        hours_after = random.randint(1, 72)
        created_at = parent_comment.created_at + timedelta(hours=hours_after)

        reply = Comment(
            gallery_id=parent_comment.gallery_id,
            user_id=user.id,
            content=content,
            parent_id=parent_comment_id,
            created_at=created_at,
            updated_at=created_at,
        )
        db.add(reply)
        comments_created += 1

    db.commit()
    print(f"   ✅ {comments_created}개의 댓글 생성 완료 (대댓글 포함)")


def seed_data(db: Session):
    """모든 더미 데이터를 생성합니다."""
    print("\n" + "=" * 50)
    print("🚀 더미 데이터 생성 시작")
    print("=" * 50 + "\n")

    try:
        seed_categories(db)
        seed_users(db, count=10)
        seed_galleries(db, count=75)
        seed_votes(db, count=150)
        seed_comments(db, count=250)

        print("\n" + "=" * 50)
        print("✨ 모든 더미 데이터 생성 완료!")
        print("=" * 50 + "\n")

        # 최종 통계
        print("📊 최종 통계:")
        print(f"   - 카테고리: {db.query(Category).count()}개")
        print(f"   - 사용자: {db.query(User).count()}명")
        print(f"   - 갤러리: {db.query(Gallery).count()}개")
        print(f"   - 이미지: {db.query(GalleryImage).count()}개")
        print(f"   - 추천/비추천: {db.query(GalleryVote).count()}개")
        print(f"   - 댓글: {db.query(Comment).count()}개")
        print()

    except Exception as e:
        print(f"\n❌ 에러 발생: {e}")
        db.rollback()
        raise


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="더미 데이터 생성 스크립트")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="기존 데이터를 삭제하고 새로 생성합니다"
    )
    args = parser.parse_args()

    print("\n더미 데이터 생성 스크립트 실행\n")

    if args.reset:
        print("⚠️  기존 데이터 삭제 중...")
        Base.metadata.drop_all(bind=engine)
        print("   ✅ 기존 데이터 삭제 완료\n")

    # 테이블 생성
    print("📋 테이블 생성 중...")
    Base.metadata.create_all(bind=engine)
    print("   ✅ 테이블 생성 완료\n")

    # 데이터 생성
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()
