# 갤러리 CRUD API 문서

## 개요
갤러리 게시물과 카테고리를 관리하는 REST API 엔드포인트입니다.

## 1. 카테고리 API

### GET /api/categories
전체 카테고리 목록을 조회합니다.

**인증**: 불필요

**응답 예시**:
```json
[
  {
    "id": 1,
    "name": "Nature",
    "slug": "nature",
    "description": "Beautiful nature photos",
    "created_at": "2026-02-10T10:00:00Z"
  }
]
```

---

## 2. 갤러리 API

### GET /api/galleries
갤러리 목록을 조회합니다 (페이지네이션, 필터링, 정렬 지원).

**인증**: 불필요

**쿼리 파라미터**:
- `category` (optional): 카테고리 slug로 필터링
- `page` (default: 1): 페이지 번호
- `limit` (default: 20, max: 100): 페이지당 항목 수
- `sort` (default: "latest"): 정렬 방식
  - `latest`: 최신순 (created_at DESC)
  - `popular`: 인기순 (like_count DESC)
  - `views`: 조회수순 (view_count DESC)

**응답 예시**:
```json
{
  "items": [
    {
      "id": 1,
      "title": "Beautiful Sunset",
      "thumbnail": "https://example.com/image1.jpg",
      "view_count": 150,
      "like_count": 25,
      "created_at": "2026-02-10T10:00:00Z",
      "user": {
        "id": 1,
        "username": "john",
        "email": "john@example.com"
      },
      "category": {
        "id": 1,
        "name": "Nature",
        "slug": "nature",
        "description": "Beautiful nature photos",
        "created_at": "2026-02-09T10:00:00Z"
      }
    }
  ],
  "total": 50,
  "page": 1,
  "limit": 20
}
```

**사용 예시**:
```bash
# 최신 갤러리 20개
GET /api/galleries?page=1&limit=20&sort=latest

# Nature 카테고리의 인기 갤러리
GET /api/galleries?category=nature&sort=popular

# 조회수순 정렬
GET /api/galleries?sort=views
```

---

### GET /api/galleries/{id}
갤러리 상세 정보를 조회합니다. 조회 시 view_count가 자동으로 1 증가합니다.

**인증**: 불필요

**응답 예시**:
```json
{
  "id": 1,
  "title": "Beautiful Sunset",
  "content": "<p>Amazing sunset at the beach...</p>",
  "category_id": 1,
  "user_id": 1,
  "view_count": 151,
  "like_count": 25,
  "dislike_count": 2,
  "created_at": "2026-02-10T10:00:00Z",
  "updated_at": "2026-02-10T10:30:00Z",
  "user": {
    "id": 1,
    "username": "john",
    "email": "john@example.com"
  },
  "category": {
    "id": 1,
    "name": "Nature",
    "slug": "nature",
    "description": "Beautiful nature photos",
    "created_at": "2026-02-09T10:00:00Z"
  },
  "images": [
    {
      "id": 1,
      "gallery_id": 1,
      "image_url": "https://example.com/image1.jpg",
      "order": 0,
      "created_at": "2026-02-10T10:00:00Z"
    }
  ]
}
```

**에러 응답**:
```json
{
  "detail": "갤러리를 찾을 수 없습니다."
}
```

---

### POST /api/galleries
새 갤러리를 작성합니다.

**인증**: 필수 (Bearer Token)

**요청 본문**:
```json
{
  "title": "Beautiful Sunset",
  "content": "<p>Amazing sunset at the beach...</p>",
  "category_id": 1,
  "images": [
    {
      "image_url": "https://example.com/image1.jpg",
      "order": 0
    },
    {
      "image_url": "https://example.com/image2.jpg",
      "order": 1
    }
  ]
}
```

**응답 (201 Created)**:
```json
{
  "id": 1,
  "title": "Beautiful Sunset",
  "content": "<p>Amazing sunset at the beach...</p>",
  "category_id": 1,
  "user_id": 1,
  "view_count": 0,
  "like_count": 0,
  "dislike_count": 0,
  "created_at": "2026-02-10T10:00:00Z",
  "updated_at": "2026-02-10T10:00:00Z",
  "user": { ... },
  "category": { ... },
  "images": [ ... ]
}
```

**에러 응답**:
```json
// 401 Unauthorized
{
  "detail": "인증 정보를 확인할 수 없습니다."
}

// 404 Not Found
{
  "detail": "카테고리를 찾을 수 없습니다."
}
```

---

### PUT /api/galleries/{id}
기존 갤러리를 수정합니다. 작성자 본인만 수정할 수 있습니다.

**인증**: 필수 (Bearer Token)

**권한**: 작성자 본인만

**요청 본문** (모든 필드 optional):
```json
{
  "title": "Updated Title",
  "content": "<p>Updated content...</p>",
  "category_id": 2,
  "images": [
    {
      "image_url": "https://example.com/new_image.jpg",
      "order": 0
    }
  ]
}
```

**응답**:
```json
{
  "id": 1,
  "title": "Updated Title",
  // ... 나머지 필드
}
```

**에러 응답**:
```json
// 403 Forbidden
{
  "detail": "갤러리를 수정할 권한이 없습니다."
}

// 404 Not Found
{
  "detail": "갤러리를 찾을 수 없습니다."
}
```

---

### DELETE /api/galleries/{id}
갤러리를 삭제합니다. 작성자 본인만 삭제할 수 있습니다. Cascade 설정으로 연관된 이미지도 자동 삭제됩니다.

**인증**: 필수 (Bearer Token)

**권한**: 작성자 본인만

**응답 (204 No Content)**:
```
(빈 응답)
```

**에러 응답**:
```json
// 403 Forbidden
{
  "detail": "갤러리를 삭제할 권한이 없습니다."
}

// 404 Not Found
{
  "detail": "갤러리를 찾을 수 없습니다."
}
```

---

## 인증 헤더 형식

인증이 필요한 엔드포인트는 다음 헤더를 포함해야 합니다:

```
Authorization: Bearer <access_token>
```

토큰은 `/api/auth/login` 엔드포인트에서 획득할 수 있습니다.

---

## 테스트 방법

### 1. Swagger UI 사용
서버 실행 후 http://localhost:8000/docs 에서 대화형 API 문서를 확인할 수 있습니다.

### 2. curl 예시

```bash
# 카테고리 목록
curl -X GET "http://localhost:8000/api/categories"

# 갤러리 목록 (최신순)
curl -X GET "http://localhost:8000/api/galleries?sort=latest&limit=10"

# 갤러리 상세
curl -X GET "http://localhost:8000/api/galleries/1"

# 갤러리 작성 (인증 필요)
curl -X POST "http://localhost:8000/api/galleries" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Gallery",
    "content": "Test content",
    "category_id": 1,
    "images": []
  }'

# 갤러리 수정 (인증 필요)
curl -X PUT "http://localhost:8000/api/galleries/1" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Updated Title"
  }'

# 갤러리 삭제 (인증 필요)
curl -X DELETE "http://localhost:8000/api/galleries/1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 구현된 기능

### ✅ 완료된 기능
- [x] 카테고리 목록 조회
- [x] 갤러리 목록 조회 (페이지네이션)
- [x] 갤러리 상세 조회 (조회수 증가)
- [x] 갤러리 작성 (인증)
- [x] 갤러리 수정 (권한 검증)
- [x] 갤러리 삭제 (권한 검증)
- [x] 카테고리별 필터링
- [x] 정렬 (최신/인기/조회수)
- [x] 썸네일 자동 추출 (첫 번째 이미지)
- [x] Cascade 삭제 (갤러리 삭제 시 이미지 자동 삭제)

### 📝 주요 검증 로직
1. **권한 검증**: 갤러리 수정/삭제는 작성자 본인만 가능
2. **카테고리 존재 확인**: 갤러리 작성/수정 시 카테고리 유효성 검사
3. **조회수 자동 증가**: 상세 조회 시 view_count 자동 증가
4. **이미지 관리**: 갤러리 수정 시 기존 이미지 삭제 후 새 이미지 추가

---

## 데이터베이스 스키마

### Gallery 테이블
- `id`: Primary Key
- `title`: 제목 (최대 200자)
- `content`: 내용 (Text)
- `category_id`: 카테고리 FK
- `user_id`: 작성자 FK
- `view_count`: 조회수 (기본값: 0)
- `like_count`: 추천 수 (기본값: 0)
- `dislike_count`: 비추천 수 (기본값: 0)
- `created_at`: 생성일시
- `updated_at`: 수정일시

### GalleryImage 테이블
- `id`: Primary Key
- `gallery_id`: 갤러리 FK (Cascade Delete)
- `image_url`: 이미지 URL (최대 500자)
- `order`: 정렬 순서 (기본값: 0)
- `created_at`: 생성일시

### Category 테이블
- `id`: Primary Key
- `name`: 이름 (최대 50자, unique)
- `slug`: URL 슬러그 (최대 50자, unique)
- `description`: 설명 (최대 200자, optional)
- `created_at`: 생성일시
