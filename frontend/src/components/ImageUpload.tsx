"use client";

import { useState, useRef, useEffect } from "react";
import { uploadImage, uploadImages } from "@/lib/api/upload";

interface ImageUploadProps {
  onUploadComplete: (imageUrls: string[]) => void;
  maxFiles?: number;
  multiple?: boolean;
}

interface PreviewImage {
  id: string;
  file: File;
  previewUrl: string;
  uploadedUrl?: string;
  status: "pending" | "uploading" | "success" | "error";
  error?: string;
}

export default function ImageUpload({
  onUploadComplete,
  maxFiles = 10,
  multiple = true,
}: ImageUploadProps) {
  const [images, setImages] = useState<PreviewImage[]>([]);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // 파일 검증
  const validateFile = (file: File): string | null => {
    const maxSize = 10 * 1024 * 1024; // 10MB
    const allowedTypes = ["image/jpeg", "image/png", "image/gif", "image/webp"];

    if (file.size > maxSize) {
      return "파일 크기는 10MB를 초과할 수 없습니다.";
    }

    if (!allowedTypes.includes(file.type)) {
      return "지원하지 않는 파일 형식입니다. (jpg, png, gif, webp만 가능)";
    }

    return null;
  };

  // 파일 추가
  const addFiles = (files: FileList | File[]) => {
    const fileArray = Array.from(files);
    const remainingSlots = maxFiles - images.length;

    if (fileArray.length > remainingSlots) {
      alert(`최대 ${maxFiles}개의 파일만 업로드할 수 있습니다.`);
      return;
    }

    const newImages: PreviewImage[] = [];

    for (const file of fileArray) {
      const error = validateFile(file);

      if (error) {
        alert(`${file.name}: ${error}`);
        continue;
      }

      const id = `${Date.now()}-${Math.random()}`;
      const previewUrl = URL.createObjectURL(file);

      newImages.push({
        id,
        file,
        previewUrl,
        status: "pending",
      });
    }

    setImages((prev) => [...prev, ...newImages]);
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
  const removeImage = (id: string) => {
    setImages((prev) => {
      const image = prev.find((img) => img.id === id);
      if (image) {
        URL.revokeObjectURL(image.previewUrl);
      }
      return prev.filter((img) => img.id !== id);
    });
  };

  // 업로드 실행
  const handleUpload = async () => {
    const pendingImages = images.filter((img) => img.status === "pending");

    if (pendingImages.length === 0) {
      alert("업로드할 파일이 없습니다.");
      return;
    }

    setIsUploading(true);

    try {
      // 각 이미지 업로드
      const uploadPromises = pendingImages.map(async (image) => {
        setImages((prev) =>
          prev.map((img) =>
            img.id === image.id ? { ...img, status: "uploading" as const } : img
          )
        );

        try {
          const uploadedUrl = await uploadImage(image.file);

          setImages((prev) =>
            prev.map((img) =>
              img.id === image.id
                ? {
                    ...img,
                    status: "success" as const,
                    uploadedUrl,
                  }
                : img
            )
          );

          return uploadedUrl;
        } catch (error) {
          const errorMessage =
            error instanceof Error ? error.message : "업로드 실패";

          setImages((prev) =>
            prev.map((img) =>
              img.id === image.id
                ? {
                    ...img,
                    status: "error" as const,
                    error: errorMessage,
                  }
                : img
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

      if (successUrls.length < pendingImages.length) {
        alert(
          `${successUrls.length}/${pendingImages.length}개 이미지가 업로드되었습니다.`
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
      images.forEach((image) => {
        URL.revokeObjectURL(image.previewUrl);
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
          ${images.length >= maxFiles ? "opacity-50 cursor-not-allowed" : "cursor-pointer"}
        `}
        onClick={() => {
          if (images.length < maxFiles) {
            fileInputRef.current?.click();
          }
        }}
      >
        <svg
          className="mx-auto h-12 w-12 text-gray-400"
          stroke="currentColor"
          fill="none"
          viewBox="0 0 48 48"
        >
          <path
            d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
            strokeWidth={2}
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>

        <p className="mt-2 text-sm text-gray-600">
          {isDragging
            ? "여기에 놓으세요"
            : "이미지를 드래그하거나 클릭하여 선택하세요"}
        </p>
        <p className="mt-1 text-xs text-gray-500">
          JPG, PNG, GIF, WEBP (최대 10MB, {maxFiles}개까지)
        </p>

        <input
          ref={fileInputRef}
          type="file"
          accept="image/jpeg,image/png,image/gif,image/webp"
          multiple={multiple}
          onChange={handleFileSelect}
          className="hidden"
          disabled={images.length >= maxFiles}
        />
      </div>

      {/* 미리보기 */}
      {images.length > 0 && (
        <div className="space-y-4">
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
            {images.map((image) => (
              <div key={image.id} className="relative group">
                {/* 이미지 */}
                <div className="aspect-square bg-gray-100 rounded-lg overflow-hidden">
                  <img
                    src={image.previewUrl}
                    alt={image.file.name}
                    className="w-full h-full object-cover"
                  />
                </div>

                {/* 상태 오버레이 */}
                {image.status === "uploading" && (
                  <div className="absolute inset-0 bg-black bg-opacity-50 flex items-center justify-center rounded-lg">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
                  </div>
                )}

                {image.status === "success" && (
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

                {image.status === "error" && (
                  <div className="absolute inset-0 bg-red-500 bg-opacity-50 flex items-center justify-center rounded-lg">
                    <p className="text-white text-xs px-2 text-center">
                      {image.error}
                    </p>
                  </div>
                )}

                {/* 제거 버튼 */}
                {(image.status === "pending" || image.status === "error") && (
                  <button
                    onClick={() => removeImage(image.id)}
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
                  {image.file.name}
                </p>
                <p className="text-xs text-gray-400">
                  {(image.file.size / 1024).toFixed(1)} KB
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
                images.every((img) => img.status !== "pending")
              }
              className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {isUploading ? (
                <span className="flex items-center justify-center gap-2">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  업로드 중...
                </span>
              ) : (
                `업로드 (${images.filter((img) => img.status === "pending").length}개)`
              )}
            </button>

            <button
              onClick={() => {
                images.forEach((image) => {
                  URL.revokeObjectURL(image.previewUrl);
                });
                setImages([]);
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
