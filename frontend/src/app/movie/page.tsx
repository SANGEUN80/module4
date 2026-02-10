'use client';

import { useEffect, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import { getMovies, getMovieCategories } from '@/lib/api/movie';
import type { MovieListItem, MovieCategory } from '@/types/movie';
import ListView from '@/components/movie/ListView';
import CardView from '@/components/movie/CardView';

type ViewMode = 'list' | 'card';
type SortOption = 'latest' | 'popular' | 'views';

export default function MovieListPage() {
  const router = useRouter();
  const searchParams = useSearchParams();

  // URL 쿼리 파라미터에서 초기 상태 읽기
  const initialCategory = searchParams.get('category') || '';
  const initialSort = (searchParams.get('sort') as SortOption) || 'latest';
  const initialPage = parseInt(searchParams.get('page') || '1');

  // 상태
  const [movies, setMovies] = useState<MovieListItem[]>([]);
  const [categories, setCategories] = useState<MovieCategory[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>(initialCategory);
  const [viewMode, setViewMode] = useState<ViewMode>('card');
  const [sortOption, setSortOption] = useState<SortOption>(initialSort);
  const [currentPage, setCurrentPage] = useState<number>(initialPage);
  const [totalPages, setTotalPages] = useState<number>(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const ITEMS_PER_PAGE = 12;

  // localStorage에서 뷰 모드 복원
  useEffect(() => {
    const savedViewMode = localStorage.getItem('movieViewMode') as ViewMode;
    if (savedViewMode === 'list' || savedViewMode === 'card') {
      setViewMode(savedViewMode);
    }
  }, []);

  // 카테고리 목록 로드
  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const data = await getMovieCategories();
        setCategories(data);
      } catch (err) {
        console.error('카테고리 로드 실패:', err);
      }
    };
    fetchCategories();
  }, []);

  // Movie 목록 로드
  useEffect(() => {
    fetchMovies();
  }, [selectedCategory, sortOption, currentPage]);

  const fetchMovies = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await getMovies({
        category: selectedCategory || undefined,
        page: currentPage,
        limit: ITEMS_PER_PAGE,
        sort: sortOption,
      });

      setMovies(response.items);
      setTotalPages(Math.ceil(response.total / ITEMS_PER_PAGE));
    } catch (err) {
      console.error('Movie 목록 로드 실패:', err);
      setError('Movie 목록을 불러오는데 실패했습니다.');
    } finally {
      setLoading(false);
    }
  };

  // URL 쿼리 파라미터 업데이트
  const updateURL = (params: { category?: string; sort?: string; page?: number }) => {
    const queryParams = new URLSearchParams();
    if (params.category) queryParams.set('category', params.category);
    if (params.sort) queryParams.set('sort', params.sort);
    if (params.page && params.page > 1) queryParams.set('page', params.page.toString());

    const queryString = queryParams.toString();
    router.push(`/movie${queryString ? `?${queryString}` : ''}`, { scroll: false });
  };

  // 카테고리 변경
  const handleCategoryChange = (categorySlug: string) => {
    setSelectedCategory(categorySlug);
    setCurrentPage(1);
    updateURL({ category: categorySlug, sort: sortOption, page: 1 });
  };

  // 정렬 변경
  const handleSortChange = (sort: SortOption) => {
    setSortOption(sort);
    setCurrentPage(1);
    updateURL({ category: selectedCategory, sort, page: 1 });
  };

  // 뷰 모드 변경
  const handleViewModeChange = (mode: ViewMode) => {
    setViewMode(mode);
    localStorage.setItem('movieViewMode', mode);
  };

  // 페이지 변경
  const handlePageChange = (page: number) => {
    setCurrentPage(page);
    updateURL({ category: selectedCategory, sort: sortOption, page });
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="container mx-auto p-8">
      {/* 헤더 */}
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Movie</h1>
        <Link
          href="/movie/create"
          className="px-6 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
        >
          새 글 작성
        </Link>
      </div>

      {/* 카테고리 탭 */}
      <div className="mb-6 border-b">
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => handleCategoryChange('')}
            className={`px-4 py-2 font-medium transition-colors ${
              selectedCategory === ''
                ? 'border-b-2 border-purple-600 text-purple-600'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            전체
          </button>
          {categories.map((category) => (
            <button
              key={category.id}
              onClick={() => handleCategoryChange(category.slug)}
              className={`px-4 py-2 font-medium transition-colors ${
                selectedCategory === category.slug
                  ? 'border-b-2 border-purple-600 text-purple-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              {category.name}
            </button>
          ))}
        </div>
      </div>

      {/* 필터 및 뷰 모드 */}
      <div className="flex justify-between items-center mb-6">
        {/* 정렬 옵션 */}
        <div className="flex gap-2">
          <button
            onClick={() => handleSortChange('latest')}
            className={`px-4 py-2 rounded-lg transition-colors ${
              sortOption === 'latest'
                ? 'bg-purple-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            최신순
          </button>
          <button
            onClick={() => handleSortChange('popular')}
            className={`px-4 py-2 rounded-lg transition-colors ${
              sortOption === 'popular'
                ? 'bg-purple-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            인기순
          </button>
          <button
            onClick={() => handleSortChange('views')}
            className={`px-4 py-2 rounded-lg transition-colors ${
              sortOption === 'views'
                ? 'bg-purple-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            조회순
          </button>
        </div>

        {/* 뷰 모드 전환 */}
        <div className="flex gap-2">
          <button
            onClick={() => handleViewModeChange('list')}
            className={`p-2 rounded-lg transition-colors ${
              viewMode === 'list'
                ? 'bg-purple-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
            title="목록 보기"
          >
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 6h16M4 12h16M4 18h16"
              />
            </svg>
          </button>
          <button
            onClick={() => handleViewModeChange('card')}
            className={`p-2 rounded-lg transition-colors ${
              viewMode === 'card'
                ? 'bg-purple-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
            title="카드 보기"
          >
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"
              />
            </svg>
          </button>
        </div>
      </div>

      {/* 로딩 상태 */}
      {loading && (
        <div className="flex justify-center items-center py-20">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600"></div>
        </div>
      )}

      {/* 에러 상태 */}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6">
          {error}
        </div>
      )}

      {/* Movie 목록 */}
      {!loading && !error && (
        <>
          {movies.length === 0 ? (
            <div className="text-center py-20">
              <p className="text-gray-500 text-lg">등록된 Movie가 없습니다.</p>
            </div>
          ) : (
            <>
              {viewMode === 'list' ? (
                <ListView movies={movies} />
              ) : (
                <CardView movies={movies} />
              )}

              {/* 페이지네이션 */}
              {totalPages > 1 && (
                <div className="flex justify-center items-center gap-2 mt-8">
                  <button
                    onClick={() => handlePageChange(currentPage - 1)}
                    disabled={currentPage === 1}
                    className="px-4 py-2 rounded-lg bg-gray-200 text-gray-700 hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    이전
                  </button>

                  {Array.from({ length: totalPages }, (_, i) => i + 1).map((page) => {
                    // 현재 페이지 근처만 표시
                    if (
                      page === 1 ||
                      page === totalPages ||
                      (page >= currentPage - 2 && page <= currentPage + 2)
                    ) {
                      return (
                        <button
                          key={page}
                          onClick={() => handlePageChange(page)}
                          className={`px-4 py-2 rounded-lg transition-colors ${
                            currentPage === page
                              ? 'bg-purple-600 text-white'
                              : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                          }`}
                        >
                          {page}
                        </button>
                      );
                    } else if (page === currentPage - 3 || page === currentPage + 3) {
                      return <span key={page}>...</span>;
                    }
                    return null;
                  })}

                  <button
                    onClick={() => handlePageChange(currentPage + 1)}
                    disabled={currentPage === totalPages}
                    className="px-4 py-2 rounded-lg bg-gray-200 text-gray-700 hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    다음
                  </button>
                </div>
              )}
            </>
          )}
        </>
      )}
    </div>
  );
}
