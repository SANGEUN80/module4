# Module 4 - Full Stack Gallery & Movie Platform

풀스택 웹 애플리케이션으로 갤러리, 동영상, 검색 기능을 제공합니다.

## 🚀 주요 기능

### Gallery
- 이미지 갤러리 CRUD
- 카테고리별 분류 (여행, 캠핑, 요리, 야구, 축구, 자유게시판)
- 댓글 및 대댓글
- 추천/비추천 투표
- WYSIWYG 에디터

### Movie
- 동영상 업로드 및 재생
- 동영상 썸네일 표시
- 카테고리별 분류 (영화, 뉴스, 강좌, 캠핑)
- 댓글 및 투표 기능

### Search
- 구글 검색 API 연동
- 실시간 검색 결과 표시
- 구글 스타일 UI

### Authentication
- JWT 기반 인증
- 회원가입/로그인
- 보호된 라우트

## 🛠️ 기술 스택

### Frontend
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS
- Tiptap (WYSIWYG Editor)

### Backend
- Python 3.12
- FastAPI
- SQLAlchemy ORM
- SQLite
- Google Custom Search API

## 📦 설치 및 실행

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### 환경 변수 설정
`backend/.env` 파일 생성:
```env
GOOGLE_API_KEY=your_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here
```

Google API 키 발급 방법은 `backend/GOOGLE_SEARCH_API.md` 참고

## 📚 API 문서

백엔드 서버 실행 후:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🌐 접속 주소

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000

## 📝 더미 데이터 생성

```bash
cd backend
python -m app.seed        # Gallery 데이터
python -m app.seed_movie  # Movie 데이터
```

## 🧪 테스트

```bash
cd backend
pytest
```

## 📄 라이선스

MIT License
