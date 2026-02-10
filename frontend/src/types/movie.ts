// Movie 카테고리
export interface MovieCategory {
  id: number;
  name: string;
  slug: string;
  description?: string;
}

// Movie 이미지
export interface MovieImage {
  id: number;
  movie_id: number;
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

// Movie (전체)
export interface Movie {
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
  category: MovieCategory;
  images: MovieImage[];
}

// Movie 목록용 (간략)
export interface MovieListItem {
  id: number;
  title: string;
  thumbnail?: string;  // 첫 번째 이미지 URL
  view_count: number;
  like_count: number;
  created_at: string;
  user: UserBasicInfo;
  category: MovieCategory;
}

// Movie 생성 요청
export interface MovieCreateRequest {
  title: string;
  content: string;
  category_id: number;
  images: Array<{
    image_url: string;
    order: number;
  }>;
}

// Movie 수정 요청
export interface MovieUpdateRequest {
  title?: string;
  content?: string;
  category_id?: number;
}
