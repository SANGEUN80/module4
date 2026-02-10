"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/contexts/AuthContext";
import { getComments, deleteComment, updateComment } from "@/lib/api/comment";
import type { Comment } from "@/types/comment";
import CommentForm from "./CommentForm";

interface CommentListProps {
  galleryId: number;
}

/**
 * CommentList 컴포넌트
 * - 댓글 목록 표시
 * - 대댓글 재귀 렌더링 (들여쓰기)
 * - 페이지네이션
 * - 작성자 본인: 수정/삭제 버튼
 * - 답글 버튼
 */
export default function CommentList({ galleryId }: CommentListProps) {
  const router = useRouter();
  const { user } = useAuth();

  // 상태 관리
  const [comments, setComments] = useState<Comment[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [limit] = useState(20);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // 답글 폼 표시 상태 (댓글 ID별)
  const [replyFormOpen, setReplyFormOpen] = useState<Record<number, boolean>>({});

  // 수정 모드 상태 (댓글 ID별)
  const [editingCommentId, setEditingCommentId] = useState<number | null>(null);
  const [editContent, setEditContent] = useState("");

  /**
   * 댓글 목록 불러오기
   */
  const loadComments = async () => {
    try {
      setIsLoading(true);
      setError(null);

      const response = await getComments(galleryId, { page, limit });

      setComments(response.items);
      setTotal(response.total);
    } catch (error) {
      console.error("댓글 목록 조회 실패:", error);
      setError(
        error instanceof Error
          ? error.message
          : "댓글 목록을 불러오는데 실패했습니다."
      );
    } finally {
      setIsLoading(false);
    }
  };

  // 컴포넌트 마운트 시 또는 page 변경 시 댓글 로드
  useEffect(() => {
    loadComments();
  }, [galleryId, page]);

  /**
   * 답글 폼 토글
   */
  const toggleReplyForm = (commentId: number) => {
    setReplyFormOpen((prev) => ({
      ...prev,
      [commentId]: !prev[commentId],
    }));
  };

  /**
   * 수정 모드 시작
   */
  const startEdit = (comment: Comment) => {
    setEditingCommentId(comment.id);
    setEditContent(comment.content);
  };

  /**
   * 수정 취소
   */
  const cancelEdit = () => {
    setEditingCommentId(null);
    setEditContent("");
  };

  /**
   * 댓글 수정 제출
   */
  const handleUpdate = async (commentId: number) => {
    if (!editContent.trim()) {
      alert("댓글 내용을 입력해주세요.");
      return;
    }

    try {
      await updateComment(commentId, editContent.trim());
      alert("댓글이 수정되었습니다.");

      // 수정 모드 종료 및 목록 새로고침
      cancelEdit();
      loadComments();
    } catch (error) {
      console.error("댓글 수정 실패:", error);

      if (
        error instanceof Error &&
        error.message.includes("인증이 만료되었습니다")
      ) {
        alert("인증이 만료되었습니다. 다시 로그인해주세요.");
        router.push("/login");
      } else {
        alert(error instanceof Error ? error.message : "댓글 수정에 실패했습니다.");
      }
    }
  };

  /**
   * 댓글 삭제
   */
  const handleDelete = async (commentId: number) => {
    if (!confirm("댓글을 삭제하시겠습니까?")) {
      return;
    }

    try {
      await deleteComment(commentId);
      alert("댓글이 삭제되었습니다.");

      // 목록 새로고침
      loadComments();
    } catch (error) {
      console.error("댓글 삭제 실패:", error);

      if (
        error instanceof Error &&
        error.message.includes("인증이 만료되었습니다")
      ) {
        alert("인증이 만료되었습니다. 다시 로그인해주세요.");
        router.push("/login");
      } else {
        alert(error instanceof Error ? error.message : "댓글 삭제에 실패했습니다.");
      }
    }
  };

  /**
   * 댓글 재귀 렌더링 (대댓글 들여쓰기)
   */
  const renderComment = (comment: Comment, depth: number = 0) => {
    const isAuthor = user?.id === comment.user_id;
    const isEditing = editingCommentId === comment.id;

    return (
      <div
        key={comment.id}
        className={`border-l-2 border-gray-200 ${depth > 0 ? "ml-8 pl-4" : "pl-4"}`}
      >
        {/* 댓글 내용 */}
        <div className="py-3">
          {/* 작성자 정보 */}
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <span className="font-medium text-gray-900">
                {comment.user.username}
              </span>
              <span className="text-xs text-gray-500">
                {new Date(comment.created_at).toLocaleString("ko-KR")}
              </span>
            </div>

            {/* 작성자 본인: 수정/삭제 버튼 */}
            {isAuthor && !isEditing && (
              <div className="flex items-center gap-2">
                <button
                  onClick={() => startEdit(comment)}
                  className="text-sm text-blue-500 hover:text-blue-600"
                >
                  수정
                </button>
                <button
                  onClick={() => handleDelete(comment.id)}
                  className="text-sm text-red-500 hover:text-red-600"
                >
                  삭제
                </button>
              </div>
            )}
          </div>

          {/* 댓글 내용 (수정 모드) */}
          {isEditing ? (
            <div className="space-y-2">
              <textarea
                value={editContent}
                onChange={(e) => setEditContent(e.target.value)}
                rows={3}
                className="
                  w-full px-3 py-2 border border-gray-300 rounded-lg
                  focus:outline-none focus:ring-2 focus:ring-blue-500
                  resize-none
                "
              />
              <div className="flex items-center gap-2">
                <button
                  onClick={() => handleUpdate(comment.id)}
                  className="px-3 py-1 bg-blue-500 text-white rounded-lg text-sm hover:bg-blue-600"
                >
                  저장
                </button>
                <button
                  onClick={cancelEdit}
                  className="px-3 py-1 bg-gray-200 text-gray-700 rounded-lg text-sm hover:bg-gray-300"
                >
                  취소
                </button>
              </div>
            </div>
          ) : (
            <>
              {/* 댓글 내용 (일반 모드) */}
              <p className="text-gray-700 whitespace-pre-wrap">{comment.content}</p>

              {/* 답글 버튼 */}
              <button
                onClick={() => toggleReplyForm(comment.id)}
                className="mt-2 text-sm text-gray-500 hover:text-gray-700"
              >
                답글
              </button>
            </>
          )}
        </div>

        {/* 답글 작성 폼 */}
        {replyFormOpen[comment.id] && (
          <div className="mb-4 pl-4">
            <CommentForm
              galleryId={galleryId}
              parentId={comment.id}
              onSuccess={() => {
                // 답글 작성 성공 시 폼 닫고 목록 새로고침
                setReplyFormOpen((prev) => ({
                  ...prev,
                  [comment.id]: false,
                }));
                loadComments();
              }}
            />
          </div>
        )}

        {/* 대댓글 재귀 렌더링 */}
        {comment.replies && comment.replies.length > 0 && (
          <div>
            {comment.replies.map((reply) => renderComment(reply, depth + 1))}
          </div>
        )}
      </div>
    );
  };

  // 로딩 상태
  if (isLoading) {
    return (
      <div className="py-8 text-center">
        <p className="text-gray-600">댓글을 불러오는 중...</p>
      </div>
    );
  }

  // 에러 상태
  if (error) {
    return (
      <div className="py-8">
        <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-red-600 text-center">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* 댓글 헤더 */}
      <div className="flex items-center justify-between border-b pb-3">
        <h3 className="text-lg font-bold text-gray-900">
          댓글 <span className="text-blue-500">{total}</span>
        </h3>
      </div>

      {/* 댓글 작성 폼 */}
      <CommentForm galleryId={galleryId} onSuccess={loadComments} />

      {/* 댓글 목록 */}
      {comments.length === 0 ? (
        <div className="py-8 text-center">
          <p className="text-gray-500">첫 댓글을 작성해보세요.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {comments.map((comment) => renderComment(comment))}
        </div>
      )}

      {/* 페이지네이션 */}
      {total > limit && (
        <div className="flex items-center justify-center gap-2 pt-4">
          <button
            onClick={() => setPage((prev) => Math.max(1, prev - 1))}
            disabled={page === 1}
            className="
              px-4 py-2 border border-gray-300 rounded-lg
              hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed
            "
          >
            이전
          </button>
          <span className="px-4 py-2 text-gray-700">
            {page} / {Math.ceil(total / limit)}
          </span>
          <button
            onClick={() => setPage((prev) => Math.min(Math.ceil(total / limit), prev + 1))}
            disabled={page >= Math.ceil(total / limit)}
            className="
              px-4 py-2 border border-gray-300 rounded-lg
              hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed
            "
          >
            다음
          </button>
        </div>
      )}
    </div>
  );
}
