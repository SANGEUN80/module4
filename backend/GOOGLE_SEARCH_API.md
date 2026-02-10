# Google Custom Search API 설정 가이드

## 개요
이 문서는 백엔드에 구현된 Google Custom Search API의 설정 방법을 안내합니다.

## 기능
- `/api/search/google` 엔드포인트를 통한 구글 검색
- 검색어와 결과 수를 파라미터로 받아 검색 결과 반환
- API 키가 없어도 개발 가능 (빈 결과 반환)

## 설정 방법

### 1. Google API 키 발급

1. [Google Cloud Console](https://console.cloud.google.com/) 접속
2. 새 프로젝트 생성 또는 기존 프로젝트 선택
3. **API 및 서비스 > 라이브러리** 메뉴 이동
4. "Custom Search API" 검색 후 **사용 설정** 클릭
5. **API 및 서비스 > 사용자 인증 정보** 메뉴 이동
6. **사용자 인증 정보 만들기 > API 키** 선택
7. 생성된 API 키 복사

### 2. Search Engine ID 생성

1. [Programmable Search Engine](https://programmablesearchengine.google.com/controlpanel/all) 접속
2. **새 검색 엔진 추가** 클릭
3. 검색 설정:
   - **검색할 사이트**: "웹 전체 검색" 선택
   - **검색 엔진 이름**: 원하는 이름 입력 (예: My Search Engine)
4. **만들기** 클릭
5. 생성된 **검색 엔진 ID(cx)** 복사

### 3. 환경 변수 설정

1. `backend/.env.example` 파일을 복사하여 `backend/.env` 파일 생성
2. 발급받은 키로 값 교체:

```env
GOOGLE_API_KEY=여기에_발급받은_API_키_붙여넣기
GOOGLE_SEARCH_ENGINE_ID=여기에_발급받은_Search_Engine_ID_붙여넣기
```

## API 사용법

### 엔드포인트
```
GET /api/search/google
```

### 파라미터
- `q` (필수): 검색어
- `num` (선택): 결과 수 (1~10, 기본값: 10)

### 요청 예시
```bash
curl "http://localhost:8000/api/search/google?q=FastAPI&num=5"
```

### 응답 예시
```json
{
  "query": "FastAPI",
  "totalResults": 12500000,
  "results": [
    {
      "title": "FastAPI",
      "link": "https://fastapi.tiangolo.com/",
      "snippet": "FastAPI framework, high performance, easy to learn...",
      "displayLink": "fastapi.tiangolo.com"
    }
  ]
}
```

## API 문서
서버 실행 후 자동 생성되는 Swagger UI에서 테스트 가능:
- http://localhost:8000/docs

## 할당량 및 제한사항

### 무료 티어
- **하루 100회** 쿼리 제공
- 초과 시 **429 에러** 발생

### 유료 티어
더 많은 쿼리가 필요한 경우:
1. [Google Cloud Console](https://console.cloud.google.com/) 접속
2. **결제 > 결제 계정** 생성
3. Custom Search API 할당량 증가 (최대 10,000회/일)

## 에러 처리

| 상태 코드 | 설명 | 해결 방법 |
|-----------|------|-----------|
| 200 | 정상 응답 (API 키 없으면 빈 배열) | - |
| 403 | API 키 유효하지 않음 | API 키 재발급 및 확인 |
| 429 | 일일 할당량 초과 | 다음날 재시도 또는 유료 플랜 |
| 504 | 타임아웃 (10초) | 네트워크 확인 후 재시도 |
| 500 | 서버 오류 | 서버 로그 확인 |

## 개발 모드
API 키가 설정되지 않은 경우:
- 에러 없이 빈 결과 반환 (`totalResults: 0`, `results: []`)
- 프론트엔드 개발 시 API 키 없이도 테스트 가능

## 보안 주의사항
- `.env` 파일은 절대 Git에 커밋하지 마세요 (`.gitignore`에 포함됨)
- API 키를 코드에 직접 작성하지 마세요
- 프론트엔드에 API 키를 노출하지 마세요 (백엔드에서만 사용)

## 참고 링크
- [Custom Search JSON API 공식 문서](https://developers.google.com/custom-search/v1/overview)
- [API 키 관리 Best Practices](https://cloud.google.com/docs/authentication/api-keys)
