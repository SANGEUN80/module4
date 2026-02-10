"use client";

import { useAuth } from "@/contexts/AuthContext";
import ProtectedRoute from "@/components/ProtectedRoute";

/**
 * Dashboard 페이지
 * - 로그인한 사용자만 접근 가능
 * - 사용자 정보 표시
 */
export default function DashboardPage() {
  const { user } = useAuth();

  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto">
          {/* 헤더 */}
          <div className="bg-white shadow rounded-lg p-6 mb-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">대시보드</h1>
              <p className="mt-2 text-gray-600">환영합니다, {user?.username}님!</p>
            </div>
          </div>

          {/* 사용자 정보 카드 */}
          <div className="bg-white shadow rounded-lg p-6 mb-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">사용자 정보</h2>
            <div className="space-y-3">
              <div className="flex items-center justify-between border-b pb-3">
                <span className="text-gray-600 font-medium">사용자 ID</span>
                <span className="text-gray-900">{user?.id}</span>
              </div>
              <div className="flex items-center justify-between border-b pb-3">
                <span className="text-gray-600 font-medium">사용자명</span>
                <span className="text-gray-900">{user?.username}</span>
              </div>
              <div className="flex items-center justify-between border-b pb-3">
                <span className="text-gray-600 font-medium">이메일</span>
                <span className="text-gray-900">{user?.email}</span>
              </div>
              <div className="flex items-center justify-between border-b pb-3">
                <span className="text-gray-600 font-medium">이름</span>
                <span className="text-gray-900">{user?.full_name}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-600 font-medium">상태</span>
                <span
                  className={`px-3 py-1 rounded-full text-sm font-medium ${
                    user?.is_active
                      ? "bg-green-100 text-green-800"
                      : "bg-red-100 text-red-800"
                  }`}
                >
                  {user?.is_active ? "활성" : "비활성"}
                </span>
              </div>
            </div>
          </div>

          {/* 추가 기능 카드 */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">프로필 설정</h3>
              <p className="text-gray-600 mb-4">
                개인 정보 및 계정 설정을 관리하세요.
              </p>
              <button className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
                설정 바로가기
              </button>
            </div>

            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">활동 기록</h3>
              <p className="text-gray-600 mb-4">
                최근 활동 내역 및 로그를 확인하세요.
              </p>
              <button className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
                기록 보기
              </button>
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
}
