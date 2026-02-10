"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/contexts/AuthContext";
import { createComment } from "@/lib/api/comment";

interface CommentFormProps {
  galleryId: number;
  parentId?: number;
  onSuccess?: () => void;
}

/**
 * CommentForm 컴포넌트
 * - 댓글 작성 폼
 * - 로그인 확인
 * - 작성 완료 시 onSuccess 콜백 실행
 */
export default function CommentForm({
  galleryId,
  parentId,
  onSuccess,
}: CommentFormProps) {
  const router = useRouter();
  const { isAuthenticated, user } = useAuth();

  const [content, setContent] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  /**
   * 댓글 작성 제출 핸들러
   */
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    // 로그인 확인
    if (!isAuthenticated) {
      alert("로그인이 필요합니다.");
      router.push("/login");
      return;
    }

    // 유효성 검사
    if (!content.trim()) {
      setError("댓글 내용을 입력해주세요.");
      return;
    }

    try {
      setIsLoading(true);
      setError(null);

      // 댓글 작성 API 호출
      await createComment(galleryId, content.trim(), parentId);

      // 성공 시 폼 초기화
      setContent("");

      // 콜백 실행 (목록 새로고침 등)
      if (onSuccess) {
        onSuccess();
      }
    } catch (error) {
      console.error("댓글 작성 실패:", error);

      // 401 에러 시 로그인 페이지로 이동
      if (
        error instanceof Error &&
        error.message.includes("인증이 만료되었습니다")
      ) {
        alert("인증이 만료되었습니다. 다시 로그인해주세요.");
        router.push("/login");
      } else {
        setError(
          error instanceof Error ? error.message : "댓글 작성에 실패했습니다."
        );
      }
    } finally {
      setIsLoading(false);
    }
  };

  // 로그인하지 않은 경우 안내 메시지
  if (!isAuthenticated) {
    return (
      <div className="p-4 bg-gray-50 rounded-lg border border-gray-200">
        <p className="text-gray-600 text-center">
          댓글을 작성하려면{" "}
          <button
            onClick={() => router.push("/login")}
            className="text-blue-500 hover:text-blue-600 underline font-medium"
          >
            로그인
          </button>
          이 필요합니다.
        </p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-3">
      {/* 댓글 입력 */}
      <div>
        <label htmlFor="comment-content" className="sr-only">
          {parentId ? "답글" : "댓글"}
        </label>
        <textarea
          id="comment-content"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder={parentId ? "답글을 입력하세요..." : "댓글을 입력하세요..."}
          rows={3}
          disabled={isLoading}
          className="
            w-full px-4 py-2 border border-gray-300 rounded-lg
            focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent
            disabled:bg-gray-100 disabled:cursor-not-allowed
            resize-none
          "
        />
      </div>

      {/* 에러 메시지 */}
      {error && (
        <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-red-600 text-sm">{error}</p>
        </div>
      )}

      {/* 작성자 정보 및 버튼 */}
      <div className="flex items-center justify-between">
        <span className="text-sm text-gray-600">
          작성자: <span className="font-medium">{user?.username}</span>
        </span>
        <button
          type="submit"
          disabled={isLoading || !content.trim()}
          className="
            px-4 py-2 bg-blue-500 text-white rounded-lg font-medium
            hover:bg-blue-600 transition-colors duration-200
            disabled:bg-gray-300 disabled:cursor-not-allowed
          "
        >
          {isLoading ? "작성 중..." : parentId ? "답글 작성" : "댓글 작성"}
        </button>
      </div>
    </form>
  );
}
