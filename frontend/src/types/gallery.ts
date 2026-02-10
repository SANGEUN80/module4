// 카테고리
export interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
}

// 갤러리 이미지
export interface GalleryImage {
  id: number;
  gallery_id: number;
  image_url: string;
  order: number;
  created_at: string;
}

// 사용자 기본 정보 (nested)
export interface UserBasicInfo {
  id: number;
  username: string;
  email: string;
}

// 갤러리 (전체)
export interface Gallery {
  id: number;
  title: string;
  content: string;
  category_id: number;
  user_id: number;
  view_count: number;
  like_count: number;
  dislike_count: number;
  created_at: string;
  updated_at: string;
  user: UserBasicInfo;
  category: Category;
  images: GalleryImage[];
}

// 갤러리 목록용 (간략)
export interface GalleryListItem {
  id: number;
  title: string;
  thumbnail?: string;  // 첫 번째 이미지 URL
  view_count: number;
  like_count: number;
  created_at: string;
  user: UserBasicInfo;
  category: Category;
}

// 갤러리 생성 요청
export interface GalleryCreateRequest {
  title: string;
  content: string;
  category_id: number;
  images: Array<{
    image_url: string;
    order: number;
  }>;
}

// 갤러리 수정 요청
export interface GalleryUpdateRequest {
  title?: string;
  content?: string;
  category_id?: number;
}
