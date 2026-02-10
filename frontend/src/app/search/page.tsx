"use client";

import { useState } from "react";
import Link from "next/link";
import { googleSearch, SearchResult } from "@/lib/api/search";

/**
 * Search 페이지
 * Google Search API 연동
 */
export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [searchPerformed, setSearchPerformed] = useState(false);
  const [results, setResults] = useState<SearchResult[]>([]);
  const [totalResults, setTotalResults] = useState(0);
  const [isSearching, setIsSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);

  /**
   * 검색 실행 (Google Search API 호출)
   */
  const handleSearch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();

    if (!query.trim()) {
      alert("검색어를 입력해주세요.");
      return;
    }

    setIsSearching(true);
    setError(null);
    setSearchPerformed(true);

    try {
      const data = await googleSearch(query.trim());
      setResults(data.results);
      setTotalResults(data.totalResults);
    } catch (error) {
      setError(error instanceof Error ? error.message : "검색에 실패했습니다.");
      setResults([]);
      setTotalResults(0);
    } finally {
      setIsSearching(false);
    }
  };

  /**
   * Enter 키 처리
   */
  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      handleSearch();
    }
  };

  /**
   * 검색 전 초기 화면
   */
  if (!searchPerformed) {
    return (
      <div className="min-h-screen bg-white flex flex-col items-center justify-center px-4">
        {/* 로고/타이틀 */}
        <div className="mb-8">
          <h1 className="text-6xl font-bold text-blue-600 mb-2">Search</h1>
          <p className="text-gray-600 text-center">
            Google Search API로 검색하세요
          </p>
        </div>

        {/* 검색창 */}
        <form onSubmit={handleSearch} className="w-full max-w-2xl">
          <div className="flex items-center border border-gray-300 rounded-full shadow-lg hover:shadow-xl transition-shadow px-6 py-3 bg-white">
            <svg
              className="w-5 h-5 text-gray-400 mr-3"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
              />
            </svg>
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="검색어를 입력하세요"
              className="flex-1 outline-none text-lg"
              autoFocus
              disabled={isSearching}
            />
          </div>

          {/* 검색 버튼 */}
          <div className="flex justify-center gap-4 mt-8">
            <button
              type="submit"
              disabled={isSearching}
              className="px-6 py-3 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors shadow-md disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isSearching ? "검색 중..." : "검색"}
            </button>
            <Link
              href="/"
              className="px-6 py-3 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 transition-colors shadow-md"
            >
              홈으로
            </Link>
          </div>
        </form>
      </div>
    );
  }

  /**
   * 검색 후 결과 화면
   */
  return (
    <div className="min-h-screen bg-white">
      {/* 상단 검색바 */}
      <header className="border-b border-gray-200 bg-white sticky top-0 z-10">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center gap-6">
            {/* 로고 */}
            <Link href="/search" onClick={() => setSearchPerformed(false)}>
              <h1 className="text-2xl font-bold text-blue-600 hover:text-blue-700 cursor-pointer">
                Search
              </h1>
            </Link>

            {/* 작은 검색창 */}
            <form onSubmit={handleSearch} className="flex-1 max-w-2xl">
              <div className="flex items-center border border-gray-300 rounded-full shadow-sm hover:shadow-md transition-shadow px-4 py-2 bg-white">
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="검색어를 입력하세요"
                  className="flex-1 outline-none"
                  disabled={isSearching}
                />
                <button
                  type="submit"
                  disabled={isSearching}
                  className="ml-3 text-blue-600 hover:text-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {isSearching ? (
                    <svg
                      className="w-5 h-5 animate-spin"
                      fill="none"
                      viewBox="0 0 24 24"
                    >
                      <circle
                        className="opacity-25"
                        cx="12"
                        cy="12"
                        r="10"
                        stroke="currentColor"
                        strokeWidth="4"
                      />
                      <path
                        className="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                      />
                    </svg>
                  ) : (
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
                        d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                      />
                    </svg>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      </header>

      {/* 검색 결과 */}
      <main className="container mx-auto px-4 py-6">
        <div className="max-w-3xl">
          {/* 에러 메시지 */}
          {error && (
            <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
              <div className="flex items-start gap-3">
                <svg
                  className="w-5 h-5 text-red-500 mt-0.5 flex-shrink-0"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
                <div>
                  <p className="text-red-800 font-medium">오류 발생</p>
                  <p className="text-red-700 text-sm mt-1">{error}</p>
                </div>
              </div>
            </div>
          )}

          {/* 로딩 중 */}
          {isSearching && (
            <div className="flex items-center justify-center py-12">
              <div className="text-center">
                <svg
                  className="w-12 h-12 animate-spin text-blue-600 mx-auto mb-4"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  />
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  />
                </svg>
                <p className="text-gray-600">검색 중입니다...</p>
              </div>
            </div>
          )}

          {/* 결과 수 표시 */}
          {!isSearching && !error && results.length > 0 && (
            <p className="text-sm text-gray-600 mb-6">
              검색결과 약 {totalResults.toLocaleString()}개
            </p>
          )}

          {/* 결과 없음 */}
          {!isSearching && !error && results.length === 0 && (
            <div className="text-center py-12">
              <svg
                className="w-16 h-16 text-gray-400 mx-auto mb-4"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                />
              </svg>
              <p className="text-gray-600 text-lg">
                &ldquo;{query}&rdquo;에 대한 검색 결과가 없습니다.
              </p>
              <p className="text-gray-500 text-sm mt-2">
                다른 검색어를 시도해보세요.
              </p>
            </div>
          )}

          {/* 결과 목록 */}
          {!isSearching && !error && results.length > 0 && (
            <div className="space-y-8">
              {results.map((result, index) => (
                <div key={index} className="group">
                  {/* URL */}
                  <div className="flex items-center gap-2 mb-1">
                    <svg
                      className="w-4 h-4 text-gray-400"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9"
                      />
                    </svg>
                    <span className="text-sm text-green-700">
                      {result.displayLink}
                    </span>
                  </div>

                  {/* 제목 */}
                  <a
                    href={result.link}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-xl text-blue-600 hover:underline font-medium block mb-1"
                  >
                    {result.title}
                  </a>

                  {/* 설명 */}
                  <p className="text-sm text-gray-600 leading-relaxed">
                    {result.snippet}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
