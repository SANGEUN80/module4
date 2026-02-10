# 백엔드 테스트 가이드

## 개요

FastAPI 백엔드의 유닛 테스트 및 통합 테스트를 포함합니다.

## 테스트 구조

```
backend/
├── conftest.py           # pytest 설정 및 공통 fixture
├── pytest.ini            # pytest 설정 파일
└── tests/
    ├── __init__.py
    ├── test_utils.py     # 유틸리티 함수 테스트
    └── test_auth.py      # 인증 API 테스트
```

## 테스트 환경

- **테스트 프레임워크**: pytest 7.4.3
- **데이터베이스**: SQLite (in-memory 또는 test.db)
- **HTTP 클라이언트**: FastAPI TestClient (httpx 기반)

## 테스트 실행

### 1. 의존성 설치

```bash
cd backend
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. 전체 테스트 실행

```bash
# 기본 실행
pytest tests/

# 자세한 출력 (-v)
pytest tests/ -v

# 간결한 출력 (-q)
pytest tests/ -q
```

### 3. 특정 테스트 파일 실행

```bash
# 유틸리티 테스트만
pytest tests/test_utils.py -v

# 인증 테스트만
pytest tests/test_auth.py -v
```

### 4. 특정 테스트 클래스/함수 실행

```bash
# 특정 클래스
pytest tests/test_auth.py::TestRegisterAPI -v

# 특정 함수
pytest tests/test_auth.py::TestRegisterAPI::test_register_user_success -v
```

### 5. 코드 커버리지 확인

```bash
# 커버리지 리포트와 함께 실행
pytest tests/ --cov=app --cov-report=term-missing

# HTML 리포트 생성
pytest tests/ --cov=app --cov-report=html
# 결과: htmlcov/index.html
```

## 테스트 구성

### conftest.py

공통 fixture를 제공합니다:

- **db**: 테스트용 데이터베이스 세션 (각 테스트마다 초기화)
- **client**: FastAPI TestClient (의존성 오버라이드 포함)

### test_utils.py

유틸리티 함수 테스트:

- **TestPasswordUtils**: 비밀번호 해싱/검증 테스트
  - `test_hash_password()` - 비밀번호 해싱
  - `test_verify_password_correct()` - 올바른 비밀번호 검증
  - `test_verify_password_incorrect()` - 잘못된 비밀번호 검증

- **TestJWTUtils**: JWT 토큰 생성/검증 테스트
  - `test_create_access_token()` - 토큰 생성
  - `test_decode_access_token_valid()` - 유효한 토큰 디코딩
  - `test_decode_access_token_invalid()` - 잘못된 토큰 처리

### test_auth.py

인증 API 엔드포인트 테스트:

- **TestRegisterAPI**: 회원가입 테스트
  - `test_register_user_success()` - 회원가입 성공 (201)
  - `test_register_duplicate_username()` - 중복 username (409)
  - `test_register_duplicate_email()` - 중복 email (409)

- **TestLoginAPI**: 로그인 테스트
  - `test_login_success()` - 로그인 성공 (200)
  - `test_login_wrong_password()` - 잘못된 비밀번호 (401)
  - `test_login_nonexistent_user()` - 존재하지 않는 사용자 (401)
  - `test_login_inactive_user()` - 비활성 사용자 (403)

- **TestGetCurrentUserAPI**: 현재 사용자 조회 테스트
  - `test_get_current_user_success()` - 인증 성공 (200)
  - `test_get_current_user_no_token()` - 토큰 없음 (401)
  - `test_get_current_user_invalid_token()` - 잘못된 토큰 (401)

## 테스트 작성 규칙

1. **독립성**: 각 테스트는 독립적으로 실행 가능해야 합니다.
2. **명확성**: 테스트 함수명은 `test_` 접두사와 명확한 설명을 포함합니다.
3. **AAA 패턴**: Arrange(준비) - Act(실행) - Assert(검증) 패턴을 따릅니다.
4. **Fixture 사용**: 공통 설정은 fixture로 분리합니다.
5. **DB 초기화**: 각 테스트 전에 DB가 초기화됩니다 (conftest.py의 db fixture).

## 코드 커버리지

현재 코드 커버리지: **87%**

주요 커버리지:
- `app/routers/auth.py`: 100%
- `app/utils/jwt.py`: 100%
- `app/utils/security.py`: 100%
- `app/schemas/user.py`: 100%
- `app/models/user.py`: 100%

## 문제 해결

### 테스트 DB 파일 정리

테스트 후 test.db 파일이 남아있을 수 있습니다:

```bash
rm test.db  # Linux/Mac
del test.db # Windows
```

### Import 에러

모듈을 찾을 수 없는 경우:

```bash
# backend 디렉토리에서 실행했는지 확인
cd backend
pytest tests/
```

### 가상 환경 활성화 확인

```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

## 참고 자료

- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [pytest Documentation](https://docs.pytest.org/)
- [pytest-cov Documentation](https://pytest-cov.readthedocs.io/)
