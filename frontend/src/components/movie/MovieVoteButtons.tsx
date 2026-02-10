"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/contexts/AuthContext";
import { voteMovie, deleteVote } from "@/lib/api/movie";

interface MovieVoteButtonsProps {
  movieId: number;
  initialLikeCount: number;
  initialDislikeCount: number;
  initialVoteType?: "like" | "dislike" | null;
}

/**
 * MovieVoteButtons 컴포넌트
 * - 추천/비추천 버튼
 * - 카운트 표시
 * - 토글 기능
 */
export default function MovieVoteButtons({
  movieId,
  initialLikeCount,
  initialDislikeCount,
  initialVoteType = null,
}: MovieVoteButtonsProps) {
  const router = useRouter();
  const { isAuthenticated } = useAuth();

  // 상태 관리
  const [likeCount, setLikeCount] = useState(initialLikeCount);
  const [dislikeCount, setDislikeCount] = useState(initialDislikeCount);
  const [currentVoteType, setCurrentVoteType] = useState<
    "like" | "dislike" | null
  >(initialVoteType);
  const [isLoading, setIsLoading] = useState(false);

  /**
   * 추천/비추천 클릭 핸들러
   */
  const handleVote = async (voteType: "like" | "dislike") => {
    // 로그인 확인
    if (!isAuthenticated) {
      alert("로그인이 필요합니다.");
      router.push("/login");
      return;
    }

    // 이미 로딩 중이면 무시
    if (isLoading) return;

    try {
      setIsLoading(true);

      // 같은 버튼 클릭 시 → 취소
      if (currentVoteType === voteType) {
        await deleteVote(movieId);

        // 카운트 감소
        if (voteType === "like") {
          setLikeCount((prev) => prev - 1);
        } else {
          setDislikeCount((prev) => prev - 1);
        }

        setCurrentVoteType(null);
      }
      // 다른 버튼 클릭 시 → 변경
      else {
        const response = await voteMovie(movieId, voteType);

        // 응답에서 받은 카운트로 업데이트
        setLikeCount(response.like_count);
        setDislikeCount(response.dislike_count);
        setCurrentVoteType(voteType);
      }
    } catch (error) {
      console.error("투표 처리 실패:", error);

      // 401 에러 시 로그인 페이지로 이동
      if (
        error instanceof Error &&
        error.message.includes("인증이 만료되었습니다")
      ) {
        alert("인증이 만료되었습니다. 다시 로그인해주세요.");
        router.push("/login");
      } else {
        alert(error instanceof Error ? error.message : "투표 처리에 실패했습니다.");
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex items-center gap-4">
      {/* 추천 버튼 */}
      <button
        onClick={() => handleVote("like")}
        disabled={isLoading}
        className={`
          flex items-center gap-2 px-4 py-2 rounded-lg font-medium
          transition-colors duration-200
          disabled:opacity-50 disabled:cursor-not-allowed
          ${
            currentVoteType === "like"
              ? "bg-purple-500 text-white hover:bg-purple-600"
              : "bg-gray-200 text-gray-700 hover:bg-gray-300"
          }
        `}
      >
        <span className="text-lg">👍</span>
        <span>{likeCount}</span>
      </button>

      {/* 비추천 버튼 */}
      <button
        onClick={() => handleVote("dislike")}
        disabled={isLoading}
        className={`
          flex items-center gap-2 px-4 py-2 rounded-lg font-medium
          transition-colors duration-200
          disabled:opacity-50 disabled:cursor-not-allowed
          ${
            currentVoteType === "dislike"
              ? "bg-red-500 text-white hover:bg-red-600"
              : "bg-gray-200 text-gray-700 hover:bg-gray-300"
          }
        `}
      >
        <span className="text-lg">👎</span>
        <span>{dislikeCount}</span>
      </button>
    </div>
  );
}
