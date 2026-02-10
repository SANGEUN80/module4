// User 인터페이스
export interface User {
  id: number;
  username: string;
  email: string;
  is_active: boolean;
  created_at: string;
}

// 로그인 요청 타입
export interface LoginRequest {
  username: string;
  password: string;
}

// 회원가입 요청 타입
export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}

// 인증 응답 타입
export interface AuthResponse {
  access_token: string;
  token_type: string;
}
