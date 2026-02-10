'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { getMovie, updateMovie, getMovieCategories } from '@/lib/api/movie';
import RichTextEditor from '@/components/RichTextEditor';
import VideoUpload from '@/components/VideoUpload';
import type { Movie, MovieCategory } from '@/types/movie';

export default function EditMoviePage({ params }: { params: { id: string } }) {
  const router = useRouter();
  const { user, isAuthenticated, isLoading: authLoading } = useAuth();
  const [movie, setMovie] = useState<Movie | null>(null);
  const [categories, setCategories] = useState<MovieCategory[]>([]);
  const [formData, setFormData] = useState({
    title: '',
    category_id: 0,
    content: '',
  });
  const [existingImages, setExistingImages] = useState<string[]>([]);
  const [newImages, setNewImages] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // 인증 확인
  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      alert('로그인이 필요합니다.');
      router.push('/login');
    }
  }, [isAuthenticated, authLoading, router]);

  // Movie 데이터 로드
  useEffect(() => {
    const fetchData = async () => {
      try {
        const [movieData, categoriesData] = await Promise.all([
          getMovie(Number(params.id)),
          getMovieCategories(),
        ]);

        setMovie(movieData);
        setCategories(categoriesData);
        setFormData({
          title: movieData.title,
          category_id: movieData.category_id,
          content: movieData.content,
        });
        setExistingImages(movieData.images.map((img) => img.image_url));
      } catch (error) {
        console.error('Error:', error);
        alert(error instanceof Error ? error.message : 'Movie를 불러오는데 실패했습니다.');
        router.push('/movie');
      } finally {
        setLoading(false);
      }
    };

    if (isAuthenticated) {
      fetchData();
    }
  }, [params.id, isAuthenticated, router]);

  // 작성자 확인
  useEffect(() => {
    if (movie && user && movie.user_id !== user.id) {
      alert('수정 권한이 없습니다.');
      router.push(`/movie/${params.id}`);
    }
  }, [movie, user, params.id, router]);

  const handleNewVideoUpload = (videoUrls: string[]) => {
    setNewImages((prev) => [...prev, ...videoUrls]);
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

    if (!formData.content.trim()) {
      alert('내용을 입력하세요.');
      return;
    }

    setIsSubmitting(true);

    try {
      // 기존 이미지 + 새 이미지를 합쳐서 전송
      const allImages = [...existingImages, ...newImages].map((url, index) => ({
        image_url: url,
        order: index
      }));

      const updateData = {
        title: formData.title.trim(),
        content: formData.content,
        category_id: formData.category_id,
        images: allImages
      };

      await updateMovie(Number(params.id), updateData);

      alert('수정되었습니다!');
      router.push(`/movie/${params.id}`);
    } catch (error) {
      console.error('Error:', error);
      alert(error instanceof Error ? error.message : '수정에 실패했습니다.');
    } finally {
      setIsSubmitting(false);
    }
  };

  // 로딩 중
  if (authLoading || loading) {
    return (
      <div className="container mx-auto p-8">
        <div className="flex items-center justify-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600"></div>
        </div>
      </div>
    );
  }

  // 로그인 필요
  if (!isAuthenticated || !movie) {
    return null;
  }

  return (
    <div className="container mx-auto p-8 max-w-4xl">
      <h1 className="text-3xl font-bold mb-6">Movie 수정</h1>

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

        {/* 기존 동영상 */}
        {existingImages.length > 0 && (
          <div>
            <label className="block text-sm font-medium mb-2 text-gray-700">
              기존 동영상
            </label>
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4 mb-4">
              {existingImages.map((url, index) => (
                <div key={index} className="relative group">
                  <video
                    src={url}
                    className="w-full aspect-square object-cover rounded-lg"
                    controls
                  />
                  <button
                    type="button"
                    onClick={() => setExistingImages(existingImages.filter((_, i) => i !== index))}
                    className="absolute top-2 right-2 bg-red-500 text-white rounded-full w-8 h-8 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity hover:bg-red-600"
                    title="동영상 삭제"
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>
            <p className="text-sm text-gray-500">
              동영상을 클릭하여 삭제하거나, 아래에서 새 동영상을 추가할 수 있습니다.
            </p>
          </div>
        )}

        {/* 새 동영상 추가 */}
        <div>
          <label className="block text-sm font-medium mb-2 text-gray-700">
            동영상 추가
          </label>
          <VideoUpload
            onUploadComplete={handleNewVideoUpload}
            maxFiles={5 - existingImages.length - newImages.length}
            multiple={true}
          />
          {newImages.length > 0 && (
            <div className="mt-4">
              <p className="text-sm text-green-600 mb-2">
                {newImages.length}개의 새 동영상이 업로드되었습니다.
              </p>
              <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
                {newImages.map((url, index) => (
                  <div key={index} className="relative group">
                    <video
                      src={url}
                      className="w-full aspect-square object-cover rounded-lg"
                      controls
                    />
                    <button
                      type="button"
                      onClick={() => setNewImages(newImages.filter((_, i) => i !== index))}
                      className="absolute top-2 right-2 bg-red-500 text-white rounded-full w-8 h-8 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity hover:bg-red-600"
                      title="동영상 삭제"
                    >
                      ×
                    </button>
                  </div>
                ))}
              </div>
            </div>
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
            {isSubmitting ? '수정 중...' : '수정하기'}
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
