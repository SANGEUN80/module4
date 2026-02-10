'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import Lightbox from 'yet-another-react-lightbox';
import 'yet-another-react-lightbox/styles.css';
import { useAuth } from '@/contexts/AuthContext';
import { getGallery, deleteGallery } from '@/lib/api/gallery';
import VoteButtons from '@/components/VoteButtons';
import CommentList from '@/components/CommentList';
import type { Gallery } from '@/types/gallery';

export default function GalleryDetailPage({ params }: { params: { id: string } }) {
  const router = useRouter();
  const { user } = useAuth();
  const [gallery, setGallery] = useState<Gallery | null>(null);
  const [loading, setLoading] = useState(true);
  const [lightboxOpen, setLightboxOpen] = useState(false);
  const [lightboxIndex, setLightboxIndex] = useState(0);

  useEffect(() => {
    fetchGalleryDetail();
  }, [params.id]);

  const fetchGalleryDetail = async () => {
    try {
      const data = await getGallery(Number(params.id));
      setGallery(data);
    } catch (error) {
      console.error('Error:', error);
      alert(error instanceof Error ? error.message : '갤러리를 불러오는데 실패했습니다.');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!confirm('정말 삭제하시겠습니까?')) return;

    try {
      await deleteGallery(Number(params.id));
      alert('삭제되었습니다.');
      router.push('/gallery');
    } catch (error) {
      console.error('Error:', error);
      alert(error instanceof Error ? error.message : '삭제에 실패했습니다.');
    }
  };

  const openLightbox = (index: number) => {
    setLightboxIndex(index);
    setLightboxOpen(true);
  };

  if (loading) {
    return (
      <div className="container mx-auto p-8">
        <div className="flex items-center justify-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      </div>
    );
  }

  if (!gallery) {
    return (
      <div className="container mx-auto p-8">
        <div className="text-center py-12">
          <p className="text-gray-600 mb-4">갤러리를 찾을 수 없습니다.</p>
          <Link href="/gallery" className="text-blue-600 hover:underline">
            목록으로 돌아가기
          </Link>
        </div>
      </div>
    );
  }

  // 작성자 확인
  const isAuthor = user?.id === gallery.user_id;

  // Lightbox용 이미지 배열
  const lightboxSlides = gallery.images.map((img) => ({
    src: img.image_url,
  }));

  return (
    <div className="container mx-auto p-8 max-w-4xl">
      {/* 헤더 */}
      <div className="mb-6 pb-6 border-b">
        <div className="flex justify-between items-start mb-4">
          <div className="flex-1">
            <h1 className="text-3xl font-bold mb-3">{gallery.title}</h1>
            <div className="flex flex-wrap gap-3 text-sm text-gray-600">
              <span className="inline-flex items-center px-3 py-1 rounded-full bg-blue-100 text-blue-700 font-medium">
                {gallery.category.name}
              </span>
              <span>작성자: {gallery.user.username}</span>
              <span>조회수: {gallery.view_count}</span>
              <span>{new Date(gallery.created_at).toLocaleString('ko-KR')}</span>
            </div>
          </div>

          {/* 수정/삭제 버튼 (작성자만) */}
          {isAuthor && (
            <div className="flex gap-2 ml-4">
              <Link
                href={`/gallery/${params.id}/edit`}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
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

      {/* 이미지 갤러리 */}
      {gallery.images.length > 0 && (
        <div className="mb-8">
          <h2 className="text-xl font-semibold mb-4">첨부 이미지</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {gallery.images.map((image, index) => (
              <div
                key={image.id}
                className="relative group cursor-pointer overflow-hidden rounded-lg"
                onClick={() => openLightbox(index)}
              >
                <img
                  src={image.image_url}
                  alt={`Gallery image ${index + 1}`}
                  className="w-full h-auto transition-transform duration-300 group-hover:scale-105"
                />
                <div className="absolute inset-0 bg-black opacity-0 group-hover:opacity-30 transition-opacity duration-300"></div>
                <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                  <svg
                    className="h-12 w-12 text-white"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0zM10 7v3m0 0v3m0-3h3m-3 0H7"
                    />
                  </svg>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Lightbox */}
      <Lightbox
        open={lightboxOpen}
        close={() => setLightboxOpen(false)}
        slides={lightboxSlides}
        index={lightboxIndex}
      />

      {/* 내용 (HTML 렌더링) */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold mb-4">내용</h2>
        <div
          className="prose prose-sm md:prose-base max-w-none border rounded-lg p-6 bg-white"
          dangerouslySetInnerHTML={{ __html: gallery.content }}
        />
      </div>

      {/* 추천/비추천 */}
      <div className="mb-8 flex justify-center py-6 border-y">
        <VoteButtons
          galleryId={gallery.id}
          initialLikeCount={gallery.like_count}
          initialDislikeCount={gallery.dislike_count}
        />
      </div>

      {/* 댓글 */}
      <div className="mb-8">
        <CommentList galleryId={gallery.id} />
      </div>

      {/* 하단 버튼 */}
      <div className="flex justify-between pt-6">
        <Link
          href="/gallery"
          className="px-6 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-colors"
        >
          목록으로
        </Link>
      </div>
    </div>
  );
}
