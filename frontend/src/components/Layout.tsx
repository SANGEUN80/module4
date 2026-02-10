import { ReactNode } from "react";

interface LayoutProps {
  children: ReactNode;
}

/**
 * Layout 컴포넌트
 * - 전체 페이지 레이아웃 구조 (Header + Content + Footer)
 * - Header는 Navbar 컴포넌트로 구현됨 (ClientLayout에서 제공)
 * - Footer 포함
 */
export default function Layout({ children }: LayoutProps) {
  return (
    <div className="min-h-screen flex flex-col">
      {/* Main Content */}
      <main className="flex-grow">{children}</main>

      {/* Footer */}
      <footer className="bg-gray-800 text-white py-8 mt-12">
        <div className="container mx-auto px-4">
          <div className="text-center">
            <p className="text-sm">
              © 2026 SE GALLERY. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
