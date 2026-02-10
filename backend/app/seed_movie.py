"""
Movie 시드 데이터 생성 스크립트

4개 카테고리에 각각 15~20개씩 총 75개 정도의 Movie 더미 데이터를 생성합니다.
각 Movie에는 1~5개의 이미지가 추가됩니다.
"""

import random
from faker import Faker
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine, Base
from app.models.movie_category import MovieCategory
from app.models.movie import Movie
from app.models.movie_image import MovieImage
from app.models.user import User

# Faker 인스턴스 생성 (한국어)
fake = Faker('ko_KR')
Faker.seed(42)
random.seed(42)


def create_movie_categories(db: Session):
    """영화 카테고리 생성"""
    categories_data = [
        {"name": "영화", "slug": "movie", "description": "영화 콘텐츠"},
        {"name": "뉴스", "slug": "news", "description": "뉴스 및 시사"},
        {"name": "강좌", "slug": "lecture", "description": "강의 및 교육"},
        {"name": "캠핑", "slug": "camping", "description": "캠핑 및 아웃도어"},
    ]

    categories = []
    for cat_data in categories_data:
        # 이미 존재하는지 확인
        existing = db.query(MovieCategory).filter(
            MovieCategory.slug == cat_data["slug"]
        ).first()

        if existing:
            categories.append(existing)
            print(f"카테고리 '{cat_data['name']}'이(가) 이미 존재합니다.")
        else:
            category = MovieCategory(**cat_data)
            db.add(category)
            categories.append(category)
            print(f"카테고리 '{cat_data['name']}'을(를) 생성했습니다.")

    db.commit()
    return categories


def create_movies(db: Session, categories: list, users: list):
    """각 카테고리별 15~20개의 영화 생성"""
    movie_count_per_category = {
        "영화": 20,
        "뉴스": 15,
        "강좌": 18,
        "캠핑": 17,
    }

    # 카테고리별 제목 키워드
    title_keywords = {
        "영화": ["영화", "시네마", "극장", "무비", "필름", "작품", "개봉", "상영"],
        "뉴스": ["뉴스", "속보", "리포트", "뉴스속보", "헤드라인", "특집", "단독"],
        "강좌": ["강좌", "강의", "튜토리얼", "배우기", "교육", "수업", "실습", "가이드"],
        "캠핑": ["캠핑", "야영", "텐트", "아웃도어", "등산", "백패킹", "차박", "캠핑카"],
    }

    total_created = 0

    for category in categories:
        count = movie_count_per_category.get(category.name, 15)

        for i in range(count):
            # 랜덤 사용자 선택
            user = random.choice(users)

            # 카테고리별 키워드를 사용한 제목 생성
            keywords = title_keywords.get(category.name, ["콘텐츠"])
            keyword = random.choice(keywords)
            title = f"{keyword} - {fake.catch_phrase()}"

            # 내용 생성 (2~5 문장)
            content_sentences = [fake.text(max_nb_chars=100) for _ in range(random.randint(2, 5))]
            content = "\n\n".join(content_sentences)

            # 조회수 랜덤 설정
            view_count = random.randint(10, 5000)
            like_count = random.randint(0, int(view_count * 0.3))
            dislike_count = random.randint(0, int(like_count * 0.2))

            # Movie 생성
            movie = Movie(
                title=title,
                content=content,
                category_id=category.id,
                user_id=user.id,
                view_count=view_count,
                like_count=like_count,
                dislike_count=dislike_count,
            )

            db.add(movie)
            db.flush()  # ID 할당을 위해 flush

            # 동영상 1~3개 추가 (실제 접근 가능한 샘플 동영상)
            # Google Cloud Storage의 샘플 동영상 사용
            sample_videos = [
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerEscapes.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerFun.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerJoyrides.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/Sintel.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/SubaruOutbackOnStreetAndDirt.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/TearsOfSteel.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/VolkswagenGTIReview.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/WeAreGoingOnBullrun.mp4",
                "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/WhatCarCanYouGetForAGrand.mp4",
            ]

            num_videos = random.randint(1, 3)
            selected_videos = random.sample(sample_videos, min(num_videos, len(sample_videos)))

            for j, video_url in enumerate(selected_videos):
                movie_image = MovieImage(
                    movie_id=movie.id,
                    image_url=video_url,
                    order=j,
                )
                db.add(movie_image)

            total_created += 1

        print(f"카테고리 '{category.name}'에 {count}개의 영화를 생성했습니다.")

    db.commit()
    print(f"\n총 {total_created}개의 영화가 생성되었습니다.")


def main():
    """메인 실행 함수"""
    print("=" * 60)
    print("Movie 시드 데이터 생성 시작")
    print("=" * 60)

    # 테이블 생성 (존재하지 않는 경우)
    Base.metadata.create_all(bind=engine)

    # 데이터베이스 세션 생성
    db = SessionLocal()

    try:
        # 사용자 확인
        users = db.query(User).all()
        if not users:
            print("오류: 사용자가 존재하지 않습니다. 먼저 사용자를 생성해주세요.")
            return

        print(f"사용자 {len(users)}명을 찾았습니다.")

        # 1. 영화 카테고리 생성
        print("\n[1] 영화 카테고리 생성 중...")
        categories = create_movie_categories(db)

        # 2. 영화 생성
        print("\n[2] 영화 생성 중...")
        create_movies(db, categories, users)

        print("\n" + "=" * 60)
        print("Movie 시드 데이터 생성 완료")
        print("=" * 60)

    except Exception as e:
        print(f"\n오류 발생: {e}")
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
