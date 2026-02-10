'use client';

import { useState } from 'react';
import RichTextEditor from '@/components/RichTextEditor';

export default function EditorPage() {
  const [content, setContent] = useState('<p>여기에 내용을 입력하세요...</p>');
  const [savedContent, setSavedContent] = useState('');

  const handleSave = () => {
    setSavedContent(content);
    alert('저장되었습니다!');
  };

  return (
    <div className="container mx-auto p-8 max-w-4xl">
      <h1 className="text-3xl font-bold mb-6">WYSIWYG 에디터 테스트</h1>

      <div className="mb-4">
        <RichTextEditor
          content={content}
          onChange={setContent}
          placeholder="여기에 내용을 입력하세요..."
        />
      </div>

      <div className="flex gap-4 mb-8">
        <button
          onClick={handleSave}
          className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
        >
          저장
        </button>
        <button
          onClick={() => setContent('')}
          className="px-6 py-2 bg-gray-500 text-white rounded hover:bg-gray-600"
        >
          초기화
        </button>
      </div>

      {savedContent && (
        <div className="mt-8">
          <h2 className="text-2xl font-bold mb-4">저장된 HTML:</h2>
          <div className="p-4 bg-gray-100 rounded">
            <pre className="whitespace-pre-wrap text-sm">{savedContent}</pre>
          </div>

          <h2 className="text-2xl font-bold mb-4 mt-8">렌더링 결과:</h2>
          <div
            className="p-4 border rounded prose max-w-none"
            dangerouslySetInnerHTML={{ __html: savedContent }}
          />
        </div>
      )}
    </div>
  );
}
