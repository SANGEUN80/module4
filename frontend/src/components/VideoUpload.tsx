"use client";

import { useState, useRef, useEffect } from "react";
import { uploadVideo, uploadVideos } from "@/lib/api/upload";

interface VideoUploadProps {
  onUploadComplete: (videoUrls: string[]) => void;
  maxFiles?: number;
  multiple?: boolean;
}

interface PreviewVideo {
  id: string;
  file: File;
  previewUrl: string;
  uploadedUrl?: string;
  status: "pending" | "uploading" | "success" | "error";
  error?: string;
  progress?: number;
}

export default function VideoUpload({
  onUploadComplete,
  maxFiles = 5,
  multiple = true,
}: VideoUploadProps) {
  const [videos, setVideos] = useState<PreviewVideo[]>([]);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // 파일 검증
  const validateFile = (file: File): string | null => {
    const maxSize = 100 * 1024 * 1024; // 100MB
    const allowedTypes = [
      "video/mp4",
      "video/mov",
      "video/quicktime",
      "video/x-msvideo",
      "video/avi",
      "video/x-matroska",
      "video/mkv",
      "video/webm",
    ];

    if (file.size > maxSize) {
      return "파일 크기는 100MB를 초과할 수 없습니다.";
    }

    if (!allowedTypes.includes(file.type)) {
      return "지원하지 않는 파일 형식입니다. (mp4, mov, avi, mkv, webm만 가능)";
    }

    return null;
  };

  // 파일 추가
  const addFiles = (files: FileList | File[]) => {
    const fileArray = Array.from(files);
    const remainingSlots = maxFiles - videos.length;

    if (fileArray.length > remainingSlots) {
      alert(`최대 ${maxFiles}개의 파일만 업로드할 수 있습니다.`);
      return;
    }

    const newVideos: PreviewVideo[] = [];

    for (const file of fileArray) {
      const error = validateFile(file);

      if (error) {
        alert(`${file.name}: ${error}`);
        continue;
      }

      const id = `${Date.now()}-${Math.random()}`;
      const previewUrl = URL.createObjectURL(file);

      newVideos.push({
        id,
        file,
        previewUrl,
        status: "pending",
      });
    }

    setVideos((prev) => [...prev, ...newVideos]);
  };

  // 파일 선택
  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      addFiles(e.target.files);
    }
  };

  // 드래그앤드롭
  const handleDragEnter = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      addFiles(e.dataTransfer.files);
    }
  };

  // 파일 제거
  const removeVideo = (id: string) => {
    setVideos((prev) => {
      const video = prev.find((vid) => vid.id === id);
      if (video) {
        URL.revokeObjectURL(video.previewUrl);
      }
      return prev.filter((vid) => vid.id !== id);
    });
  };

  // 업로드 실행
  const handleUpload = async () => {
    const pendingVideos = videos.filter((vid) => vid.status === "pending");

    if (pendingVideos.length === 0) {
      alert("업로드할 파일이 없습니다.");
      return;
    }

    setIsUploading(true);

    try {
      // 각 동영상 업로드
      const uploadPromises = pendingVideos.map(async (video) => {
        setVideos((prev) =>
          prev.map((vid) =>
            vid.id === video.id ? { ...vid, status: "uploading" as const, progress: 0 } : vid
          )
        );

        try {
          const uploadedUrl = await uploadVideo(video.file);

          setVideos((prev) =>
            prev.map((vid) =>
              vid.id === video.id
                ? {
                    ...vid,
                    status: "success" as const,
                    uploadedUrl,
                    progress: 100,
                  }
                : vid
            )
          );

          return uploadedUrl;
        } catch (error) {
          const errorMessage =
            error instanceof Error ? error.message : "업로드 실패";

          setVideos((prev) =>
            prev.map((vid) =>
              vid.id === video.id
                ? {
                    ...vid,
                    status: "error" as const,
                    error: errorMessage,
                  }
                : vid
            )
          );

          return null;
        }
      });

      const results = await Promise.all(uploadPromises);
      const successUrls = results.filter((url): url is string => url !== null);

      if (successUrls.length > 0) {
        onUploadComplete(successUrls);
      }

      if (successUrls.length < pendingVideos.length) {
        alert(
          `${successUrls.length}/${pendingVideos.length}개 동영상이 업로드되었습니다.`
        );
      }
    } catch (error) {
      alert("업로드 중 오류가 발생했습니다.");
    } finally {
      setIsUploading(false);
    }
  };

  // 메모리 누수 방지
  useEffect(() => {
    return () => {
      videos.forEach((video) => {
        URL.revokeObjectURL(video.previewUrl);
      });
    };
  }, []);

  return (
    <div className="space-y-4">
      {/* 드래그앤드롭 영역 */}
      <div
        onDragEnter={handleDragEnter}
        onDragLeave={handleDragLeave}
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        className={`
          border-2 border-dashed rounded-lg p-8 text-center transition-colors
          ${
            isDragging
              ? "border-blue-500 bg-blue-50"
              : "border-gray-300 hover:border-gray-400"
          }
          ${videos.length >= maxFiles ? "opacity-50 cursor-not-allowed" : "cursor-pointer"}
        `}
        onClick={() => {
          if (videos.length < maxFiles) {
            fileInputRef.current?.click();
          }
        }}
      >
        {/* 비디오 아이콘 */}
        <svg
          className="mx-auto h-12 w-12 text-gray-400"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"
          />
        </svg>

        <p className="mt-2 text-sm text-gray-600">
          {isDragging
            ? "여기에 놓으세요"
            : "동영상을 드래그하거나 클릭하여 선택하세요"}
        </p>
        <p className="mt-1 text-xs text-gray-500">
          MP4, MOV, AVI, MKV, WEBM (최대 100MB, {maxFiles}개까지)
        </p>

        <input
          ref={fileInputRef}
          type="file"
          accept="video/mp4,video/mov,video/quicktime,video/x-msvideo,video/avi,video/x-matroska,video/mkv,video/webm"
          multiple={multiple}
          onChange={handleFileSelect}
          className="hidden"
          disabled={videos.length >= maxFiles}
        />
      </div>

      {/* 미리보기 */}
      {videos.length > 0 && (
        <div className="space-y-4">
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
            {videos.map((video) => (
              <div key={video.id} className="relative group">
                {/* 비디오 프리뷰 */}
                <div className="aspect-square bg-gray-100 rounded-lg overflow-hidden flex items-center justify-center">
                  {/* 비디오 아이콘 표시 */}
                  <svg
                    className="h-16 w-16 text-gray-400"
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

                {/* 상태 오버레이 */}
                {video.status === "uploading" && (
                  <div className="absolute inset-0 bg-black bg-opacity-50 flex items-center justify-center rounded-lg flex-col">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-white mb-2"></div>
                    {video.progress !== undefined && (
                      <p className="text-white text-xs">{video.progress}%</p>
                    )}
                  </div>
                )}

                {video.status === "success" && (
                  <div className="absolute top-2 right-2 bg-green-500 text-white rounded-full p-1">
                    <svg
                      className="h-4 w-4"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M5 13l4 4L19 7"
                      />
                    </svg>
                  </div>
                )}

                {video.status === "error" && (
                  <div className="absolute inset-0 bg-red-500 bg-opacity-50 flex items-center justify-center rounded-lg">
                    <p className="text-white text-xs px-2 text-center">
                      {video.error}
                    </p>
                  </div>
                )}

                {/* 제거 버튼 */}
                {(video.status === "pending" || video.status === "error") && (
                  <button
                    onClick={() => removeVideo(video.id)}
                    className="absolute top-2 right-2 bg-red-500 text-white rounded-full p-1 opacity-0 group-hover:opacity-100 transition-opacity"
                    disabled={isUploading}
                  >
                    <svg
                      className="h-4 w-4"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M6 18L18 6M6 6l12 12"
                      />
                    </svg>
                  </button>
                )}

                {/* 파일명 */}
                <p className="mt-1 text-xs text-gray-600 truncate">
                  {video.file.name}
                </p>
                <p className="text-xs text-gray-400">
                  {(video.file.size / 1024 / 1024).toFixed(1)} MB
                </p>
              </div>
            ))}
          </div>

          {/* 업로드 버튼 */}
          <div className="flex gap-2">
            <button
              onClick={handleUpload}
              disabled={
                isUploading ||
                videos.every((vid) => vid.status !== "pending")
              }
              className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {isUploading ? (
                <span className="flex items-center justify-center gap-2">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  업로드 중...
                </span>
              ) : (
                `업로드 (${videos.filter((vid) => vid.status === "pending").length}개)`
              )}
            </button>

            <button
              onClick={() => {
                videos.forEach((video) => {
                  URL.revokeObjectURL(video.previewUrl);
                });
                setVideos([]);
              }}
              disabled={isUploading}
              className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              전체 삭제
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
