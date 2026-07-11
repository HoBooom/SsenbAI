import type { Metadata } from "next";
import "katex/dist/katex.min.css";
import "./globals.css";
import { Chrome } from "@/components/site/Chrome";

export const metadata: Metadata = {
  title: "SsenbAI — GPU 없이 체화하는 AI 교육",
  description:
    "개념과 블록 배치형 실습을 한 화면에서. GPU 없이 ML을 손으로 익히는 학습 플랫폼.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ko">
      {/* Paper & Ink 폰트 — Claude Design 프로토타입과 동일: Inter·Noto Sans KR은
          Google Fonts 직접 로드, Pretendard는 self-host(globals.css @font-face). */}
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+KR:wght@400;500;600;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body>
        <Chrome>{children}</Chrome>
      </body>
    </html>
  );
}
