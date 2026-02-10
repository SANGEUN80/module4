'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuth } from '@/contexts/AuthContext';
import { getMovie, deleteMovie } from '@/lib/api/movie';
import MovieVoteButtons from '@/components/movie/MovieVoteButtons';
import type { Movie } from '@/types/movie';

export default function MovieDetailPage({ params }: { params: { id: string } }) {
  const router = useRouter();
  const { user } = useAuth();
  const [movie, setMovie] = useState<Movie | null>(null);
  const [loading, setLoading] = useState(true);
  const [currentVideoIndex, setCurrentVideoIndex] = useState(0);

  useEffect(() => {
    fetchMovieDetail();
  }, [params.id]);

  const fetchMovieDetail = async () => {
    try {
      const data = await getMovie(Number(params.id));
      setMovie(data);
    } catch (error) {
      console.error('Error:', error);
      alert(error instanceof Error ? error.message : 'Movie를 불러오는데 실패했습니다.');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!confirm('정말 삭제하시겠습니까?')) return;

    try {
      await deleteMovie(Number(params.id));
      alert('삭제되었습니다.');
      router.push('/movie');
    } catch (error) {
      console.error('Error:', error);
      alert(error instanceof Error ? error.message : '삭제에 실패했습니다.');
    }
  };

  if (loading) {
    return (
      <div className="container mx-auto p-8">
        <div className="flex items-center justify-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600"></div>
        </div>
      </div>
    );
  }

  if (!movie) {
    return (
      <div className="container mx-auto p-8">
        <div className="text-center py-12">
          <p className="text-gray-600 mb-4">Movie를 찾을 수 없습니다.</p>
          <Link href="/movie" className="text-purple-600 hover:underline">
            목록으로 돌아가기
          </Link>
        </div>
      </div>
    );
  }

  // 작성자 확인
  const isAuthor = user?.id === movie.user_id;

  return (
    <div className="container mx-auto p-8 max-w-4xl">
      {/* 헤더 */}
      <div className="mb-6 pb-6 border-b">
        <div className="flex justify-between items-start mb-4">
          <div className="flex-1">
            <h1 className="text-3xl font-bold mb-3">{movie.title}</h1>
            <div className="flex flex-wrap gap-3 text-sm text-gray-600">
              <span className="inline-flex items-center px-3 py-1 rounded-full bg-purple-100 text-purple-700 font-medium">
                {movie.category.name}
              </span>
              <span>작성자: {movie.user.username}</span>
              <span>조회수: {movie.view_count}</span>
              <span>{new Date(movie.created_at).toLocaleString('ko-KR')}</span>
            </div>
          </div>

          {/* 수정/삭제 버튼 (작성자만) */}
          {isAuthor && (
            <div className="flex gap-2 ml-4">
              <Link
                href={`/movie/${params.id}/edit`}
                className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
              >
                수정
              </Link>
              <button
                onClick={handleDelete}
                className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
              >
                삭제
              </button>
            </div>
          )}
        </div>
      </div>

      {/* 동영상 플레이어 */}
      {movie.images.length > 0 && (
        <div className="mb-8">
          <h2 className="text-xl font-semibold mb-4">동영상</h2>

          {/* 메인 비디오 플레이어 */}
          <div className="mb-4">
            <video
              key={currentVideoIndex}
              src={movie.images[currentVideoIndex].image_url}
              controls
              className="w-full max-w-4xl rounded-lg mx-auto"
              style={{ maxHeight: '600px' }}
            >
              브라우저가 비디오 재생을 지원하지 않습니다.
            </video>
          </div>

          {/* 동영상 목록 (2개 이상일 때만 표시) */}
          {movie.images.length > 1 && (
            <div>
              <h3 className="text-sm font-medium mb-2 text-gray-700">
                동영상 목록 ({movie.images.length}개)
              </h3>
              <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
                {movie.images.map((image, index) => (
                  <button
                    key={image.id}
                    onClick={() => setCurrentVideoIndex(index)}
                    className={`relative group overflow-hidden rounded-lg border-2 transition-all ${
                      currentVideoIndex === index
                        ? 'border-purple-600 shadow-lg'
                        : 'border-gray-200 hover:border-purple-400'
                    }`}
                  >
                    <div className="aspect-video bg-gray-100 flex items-center justify-center">
                      {/* 비디오 아이콘 */}
                      <svg
                        className={`h-12 w-12 ${
                          currentVideoIndex === index ? 'text-purple-600' : 'text-gray-400'
                        }`}
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z"
                        />
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                        />
                      </svg>
                    </div>
                    <div className="absolute bottom-0 left-0 right-0 bg-black bg-opacity-50 text-white text-xs py-1 px-2 text-center">
                      동영상 {index + 1}
                    </div>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* 내용 (HTML 렌더링) */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold mb-4">내용</h2>
        <div
          className="prose prose-sm md:prose-base max-w-none border rounded-lg p-6 bg-white"
          dangerouslySetInnerHTML={{ __html: movie.content }}
        />
      </div>

      {/* 추천/비추천 */}
      <div className="mb-8 flex justify-center py-6 border-y">
        <MovieVoteButtons
          movieId={movie.id}
          initialLikeCount={movie.like_count}
          initialDislikeCount={movie.dislike_count}
        />
      </div>

      {/* 하단 버튼 */}
      <div className="flex justify-between pt-6">
        <Link
          href="/movie"
          className="px-6 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-colors"
        >
          목록으로
        </Link>
      </div>
    </div>
  );
}
