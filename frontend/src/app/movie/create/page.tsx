'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { getMovieCategories, createMovie } from '@/lib/api/movie';
import RichTextEditor from '@/components/RichTextEditor';
import VideoUpload from '@/components/VideoUpload';
import type { MovieCategory } from '@/types/movie';

export default function CreateMoviePage() {
  const router = useRouter();
  const { user, isAuthenticated, isLoading } = useAuth();
  const [categories, setCategories] = useState<MovieCategory[]>([]);
  const [formData, setFormData] = useState({
    title: '',
    category_id: 0,
    content: '<p>내용을 입력하세요...</p>',
  });
  const [uploadedImages, setUploadedImages] = useState<string[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // 인증 확인
  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      alert('로그인이 필요합니다.');
      router.push('/login');
    }
  }, [isAuthenticated, isLoading, router]);

  // 카테고리 목록 로드
  useEffect(() => {
    const loadCategories = async () => {
      try {
        const data = await getMovieCategories();
        setCategories(data);
      } catch (error) {
        console.error('카테고리 로드 실패:', error);
      }
    };

    if (isAuthenticated) {
      loadCategories();
    }
  }, [isAuthenticated]);

  const handleVideoUploadComplete = (videoUrls: string[]) => {
    setUploadedImages((prev) => [...prev, ...videoUrls]);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.title.trim()) {
      alert('제목을 입력하세요.');
      return;
    }

    if (!formData.category_id) {
      alert('카테고리를 선택하세요.');
      return;
    }

    if (!formData.content.trim() || formData.content === '<p>내용을 입력하세요...</p>') {
      alert('내용을 입력하세요.');
      return;
    }

    setIsSubmitting(true);

    try {
      // Movie 생성
      const movieData = {
        title: formData.title.trim(),
        content: formData.content,
        category_id: formData.category_id,
        images: uploadedImages.map((url, index) => ({
          image_url: url,
          order: index,
        })),
      };

      const movie = await createMovie(movieData);

      alert('Movie가 작성되었습니다!');
      router.push(`/movie/${movie.id}`);
    } catch (error) {
      console.error('Error:', error);
      alert(error instanceof Error ? error.message : 'Movie 작성에 실패했습니다.');
    } finally {
      setIsSubmitting(false);
    }
  };

  // 로딩 중
  if (isLoading) {
    return (
      <div className="container mx-auto p-8">
        <div className="flex items-center justify-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600"></div>
        </div>
      </div>
    );
  }

  // 로그인 필요
  if (!isAuthenticated) {
    return null;
  }

  return (
    <div className="container mx-auto p-8 max-w-4xl">
      <h1 className="text-3xl font-bold mb-6">Movie 작성</h1>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* 제목 */}
        <div>
          <label htmlFor="title" className="block text-sm font-medium mb-2 text-gray-700">
            제목 <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            id="title"
            required
            value={formData.title}
            onChange={(e) => setFormData({ ...formData, title: e.target.value })}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
            placeholder="제목을 입력하세요"
          />
        </div>

        {/* 카테고리 */}
        <div>
          <label htmlFor="category" className="block text-sm font-medium mb-2 text-gray-700">
            카테고리 <span className="text-red-500">*</span>
          </label>
          <select
            id="category"
            required
            value={formData.category_id}
            onChange={(e) => setFormData({ ...formData, category_id: Number(e.target.value) })}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
          >
            <option value={0}>선택하세요</option>
            {categories.map((category) => (
              <option key={category.id} value={category.id}>
                {category.name}
              </option>
            ))}
          </select>
        </div>

        {/* 동영상 업로드 */}
        <div>
          <label className="block text-sm font-medium mb-2 text-gray-700">
            동영상 업로드
          </label>
          <VideoUpload
            onUploadComplete={handleVideoUploadComplete}
            maxFiles={5}
            multiple={true}
          />
          {uploadedImages.length > 0 && (
            <p className="mt-2 text-sm text-green-600">
              {uploadedImages.length}개의 동영상이 업로드되었습니다.
            </p>
          )}
        </div>

        {/* 내용 (WYSIWYG 에디터) */}
        <div>
          <label className="block text-sm font-medium mb-2 text-gray-700">
            내용 <span className="text-red-500">*</span>
          </label>
          <RichTextEditor
            content={formData.content}
            onChange={(html) => setFormData({ ...formData, content: html })}
            placeholder="내용을 입력하세요..."
          />
        </div>

        {/* 버튼 */}
        <div className="flex gap-4 pt-4">
          <button
            type="submit"
            disabled={isSubmitting}
            className="px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
          >
            {isSubmitting ? '작성 중...' : '작성하기'}
          </button>
          <button
            type="button"
            onClick={() => router.back()}
            disabled={isSubmitting}
            className="px-6 py-3 bg-gray-500 text-white rounded-lg hover:bg-gray-600 disabled:opacity-50 transition-colors font-medium"
          >
            취소
          </button>
        </div>
      </form>
    </div>
  );
}
