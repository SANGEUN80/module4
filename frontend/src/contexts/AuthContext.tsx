"use client";

import React, { createContext, useContext, useState, useEffect, ReactNode } from "react";
import type { User } from "@/types/user";
import { loginUser, getCurrentUser } from "@/lib/api/auth";
import { getToken, setToken, removeToken } from "@/lib/utils/token";

// AuthContext 타입 정의
interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  checkAuth: () => Promise<void>;
}

// Context 생성
const AuthContext = createContext<AuthContextType | undefined>(undefined);

// Provider Props
interface AuthProviderProps {
  children: ReactNode;
}

/**
 * AuthProvider 컴포넌트
 * - 전역 인증 상태 관리
 * - 컴포넌트 마운트 시 자동으로 토큰 검증 및 사용자 정보 로드
 */
export function AuthProvider({ children }: AuthProviderProps) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  /**
   * 토큰으로 사용자 정보 로드
   */
  const checkAuth = async () => {
    try {
      const token = getToken();

      if (!token) {
        setUser(null);
        return;
      }

      // 토큰이 있으면 사용자 정보 조회
      const userData = await getCurrentUser();
      setUser(userData);
    } catch (error) {
      console.error("인증 확인 실패:", error);
      // 토큰이 유효하지 않으면 제거
      removeToken();
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * 로그인
   */
  const login = async (username: string, password: string) => {
    try {
      setIsLoading(true);

      // 로그인 API 호출
      const authResponse = await loginUser({ username, password });

      // 토큰 저장
      setToken(authResponse.access_token);

      // 사용자 정보 로드
      const userData = await getCurrentUser();
      setUser(userData);
    } catch (error) {
      console.error("로그인 실패:", error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * 로그아웃
   */
  const logout = () => {
    removeToken();
    setUser(null);
  };

  // 컴포넌트 마운트 시 자동으로 인증 확인
  useEffect(() => {
    checkAuth();
  }, []);

  const value: AuthContextType = {
    user,
    isAuthenticated: !!user,
    isLoading,
    login,
    logout,
    checkAuth,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

/**
 * useAuth 커스텀 훅
 * - AuthContext를 사용하기 위한 훅
 * - Provider 외부에서 사용 시 에러 발생
 */
export function useAuth(): AuthContextType {
  const context = useContext(AuthContext);

  if (context === undefined) {
    throw new Error("useAuth는 AuthProvider 내부에서 사용해야 합니다.");
  }

  return context;
}
