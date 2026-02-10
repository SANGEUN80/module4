import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

from app.database import engine, Base
from app.routers import examples, auth, category, gallery, upload, comment, movie, search

# 환경 변수 로드
load_dotenv()

# 데이터베이스 테이블 생성
Base.metadata.create_all(bind=engine)

# 절대 경로 계산
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"

# uploads 디렉토리가 없으면 생성
UPLOAD_DIR.mkdir(exist_ok=True)
(UPLOAD_DIR / "images").mkdir(exist_ok=True)
(UPLOAD_DIR / "videos").mkdir(exist_ok=True)

app = FastAPI(title="Module 5 API", version="1.0.0")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(examples.router)
app.include_router(auth.router)
app.include_router(category.router)
app.include_router(gallery.router)
app.include_router(upload.router)
app.include_router(comment.router)
app.include_router(movie.router)
app.include_router(search.router)

# Static 파일 서빙 (업로드된 이미지) - 절대 경로 사용
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "FastAPI 서버가 정상 작동 중입니다."}


@app.get("/api/test-image")
def test_image():
    """업로드 디렉토리 상태를 확인하는 테스트 엔드포인트"""
    upload_images_path = UPLOAD_DIR / "images"

    files = []
    if upload_images_path.exists():
        files = [f for f in os.listdir(upload_images_path) if os.path.isfile(upload_images_path / f)]

    return {
        "upload_dir": str(UPLOAD_DIR),
        "images_dir": str(upload_images_path),
        "exists": upload_images_path.exists(),
        "files_count": len(files),
        "sample_files": files[:5],
        "base_dir": str(BASE_DIR)
    }
