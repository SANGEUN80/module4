"use client";

import { AuthProvider } from "@/contexts/AuthContext";
import Navbar from "@/components/Navbar";
import Layout from "@/components/Layout";
import { ReactNode } from "react";

interface ClientLayoutProps {
  children: ReactNode;
}

/**
 * ClientLayout 컴포넌트
 * - AuthProvider로 children을 감싸는 클라이언트 컴포넌트
 * - Navbar를 포함하여 모든 페이지에서 네비게이션 표시
 * - Layout 컴포넌트로 Header/Content/Footer 구조 제공
 * - layout.tsx는 Server Component로 유지하면서 Context 제공
 */
export default function ClientLayout({ children }: ClientLayoutProps) {
  return (
    <AuthProvider>
      <Navbar />
      <Layout>{children}</Layout>
    </AuthProvider>
  );
}
