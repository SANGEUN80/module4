// 댓글 사용자 정보
export interface CommentUser {
  id: number;
  username: string;
  email: string;
}

// 댓글
export interface Comment {
  id: number;
  gallery_id: number;
  user_id: number;
  content: string;
  parent_id?: number;
  created_at: string;
  updated_at: string;
  user: CommentUser;
  replies: Comment[];
}

// 댓글 작성 요청
export interface CommentCreateRequest {
  content: string;
  parent_id?: number;
}

// 댓글 수정 요청
export interface CommentUpdateRequest {
  content: string;
}
