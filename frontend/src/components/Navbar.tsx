"use client";

import { useAuth } from "@/contexts/AuthContext";
import { useRouter } from "next/navigation";
import Link from "next/link";

/**
 * Navbar 컴포넌트
 * - 전역 네비게이션 바 (단순화된 1단 구조)
 * - 인증 상태에 따른 조건부 렌더링
 * - 로고, HOME, GALLERY 메뉴만 표시
 */
export default function Navbar() {
  const { user, isAuthenticated, logout } = useAuth();
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  return (
    <nav className="bg-white shadow-md">
      <div className="container mx-auto px-4">
        <div className="flex justify-between items-center h-16">
          {/* 왼쪽: 로고 + 주요 메뉴 */}
          <div className="flex items-center gap-8">
            {/* 로고 */}
            <Link
              href="/"
              className="text-2xl font-bold text-blue-600 hover:text-blue-700 transition-colors"
            >
              SE GALLERY
            </Link>

            {/* 메인 메뉴 */}
            <div className="flex items-center gap-6">
              <Link
                href="/"
                className="text-gray-700 hover:text-blue-600 transition-colors font-medium"
              >
                HOME
              </Link>
              <Link
                href="/gallery"
                className="text-gray-700 hover:text-blue-600 transition-colors font-medium"
              >
                GALLERY
              </Link>
              <Link
                href="/movie"
                className="text-gray-700 hover:text-blue-600 transition-colors font-medium"
              >
                MOVIE
              </Link>
              <Link
                href="/search"
                className="text-gray-700 hover:text-blue-600 transition-colors font-medium"
              >
                SEARCH
              </Link>
            </div>
          </div>

          {/* 오른쪽: 사용자 메뉴 */}
          <div className="flex items-center gap-4">
            {isAuthenticated ? (
              // 인증된 경우
              <>
                <span className="text-gray-700">
                  <span className="font-semibold">{user?.username}</span>
                </span>
                <Link
                  href="/dashboard"
                  className="text-gray-700 hover:text-blue-600 transition-colors"
                >
                  대시보드
                </Link>
                <button
                  onClick={handleLogout}
                  className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 transition-colors"
                >
                  로그아웃
                </button>
              </>
            ) : (
              // 미인증된 경우
              <>
                <Link
                  href="/login"
                  className="px-4 py-2 text-blue-600 hover:text-blue-700 transition-colors"
                >
                  로그인
                </Link>
                <Link
                  href="/register"
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
                >
                  회원가입
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
