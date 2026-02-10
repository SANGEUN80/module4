"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { getPopularGalleries } from "@/lib/api/gallery";
import type { GalleryListItem } from "@/types/gallery";

export default function Home() {
  const [popularGalleries, setPopularGalleries] = useState<GalleryListItem[]>(
    []
  );
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchPopularGalleries = async () => {
      try {
        setLoading(true);
        const data = await getPopularGalleries(10);
        setPopularGalleries(data);
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "갤러리를 불러오는데 실패했습니다."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchPopularGalleries();
  }, []);

  // 카테고리 바로가기
  const categories = [
    { name: "여행", slug: "travel", icon: "✈️" },
    { name: "캠핑", slug: "camping", icon: "⛺" },
    { name: "요리", slug: "cooking", icon: "🍳" },
    { name: "야구", slug: "baseball", icon: "⚾" },
    { name: "축구", slug: "soccer", icon: "⚽" },
    { name: "자유게시판", slug: "free", icon: "💬" },
  ];

  return (
    <div className="bg-gray-50">
      {/* Hero Section */}
      <section className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white py-20">
        <div className="container mx-auto px-4 text-center">
          <h1 className="text-5xl font-bold mb-4">SE GALLERY</h1>
          <p className="text-xl mb-8">
            다양한 주제의 사진과 이야기를 공유하세요
          </p>
          <Link
            href="/gallery"
            className="inline-block px-8 py-3 bg-white text-blue-600 font-semibold rounded-lg hover:bg-gray-100 transition-colors"
          >
            전체 갤러리 보기
          </Link>
        </div>
      </section>

      {/* Popular Galleries Section */}
      <section className="container mx-auto px-4 py-12">
        <h2 className="text-3xl font-bold text-gray-800 mb-8">인기 갤러리</h2>

        {loading ? (
          <div className="flex items-center justify-center py-20">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : error ? (
          <div className="bg-red-50 text-red-700 p-4 rounded-lg text-center">
            {error}
          </div>
        ) : popularGalleries.length === 0 ? (
          <div className="bg-gray-100 text-gray-600 p-8 rounded-lg text-center">
            <p className="text-lg">아직 갤러리가 없습니다.</p>
            <Link
              href="/gallery/new"
              className="inline-block mt-4 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              첫 갤러리 작성하기
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {popularGalleries.map((gallery) => (
              <Link
                key={gallery.id}
                href={`/gallery/${gallery.id}`}
                className="group bg-white rounded-lg shadow-md overflow-hidden hover:shadow-xl transition-shadow"
              >
                {/* 썸네일 이미지 */}
                <div className="aspect-video bg-gray-200 relative overflow-hidden">
                  {gallery.thumbnail ? (
                    <img
                      src={gallery.thumbnail}
                      alt={gallery.title}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                    />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center text-gray-400">
                      <span className="text-4xl">📷</span>
                    </div>
                  )}
                </div>

                {/* 갤러리 정보 */}
                <div className="p-4">
                  <h3 className="text-lg font-semibold text-gray-800 mb-2 line-clamp-2 group-hover:text-blue-600 transition-colors">
                    {gallery.title}
                  </h3>

                  <div className="flex items-center justify-between text-sm text-gray-600">
                    <span className="flex items-center gap-1">
                      <span className="text-blue-600">👍</span>
                      {gallery.like_count}
                    </span>
                    <span className="flex items-center gap-1">
                      <span className="text-gray-500">👁️</span>
                      {gallery.view_count}
                    </span>
                  </div>

                  <div className="mt-2 flex items-center justify-between text-xs text-gray-500">
                    <span className="bg-blue-100 text-blue-700 px-2 py-1 rounded">
                      {gallery.category.name}
                    </span>
                    <span>{gallery.user.username}</span>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}

        {/* 전체 갤러리 보기 버튼 */}
        {!loading && !error && popularGalleries.length > 0 && (
          <div className="text-center mt-12">
            <Link
              href="/gallery"
              className="inline-block px-8 py-3 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700 transition-colors"
            >
              전체 갤러리 보기
            </Link>
          </div>
        )}
      </section>

      {/* Category Quick Links Section */}
      <section className="bg-white py-12">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-gray-800 mb-8 text-center">
            카테고리 바로가기
          </h2>

          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4">
            {categories.map((category) => (
              <Link
                key={category.slug}
                href={`/gallery?category=${category.slug}`}
                className="flex flex-col items-center justify-center p-6 bg-gray-50 rounded-lg hover:bg-blue-50 hover:shadow-md transition-all group"
              >
                <span className="text-4xl mb-2 group-hover:scale-110 transition-transform">
                  {category.icon}
                </span>
                <span className="text-gray-700 font-medium group-hover:text-blue-600 transition-colors">
                  {category.name}
                </span>
              </Link>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
