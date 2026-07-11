import type { Metadata } from "next";
import { Inter, Noto_Sans_KR } from "next/font/google";
import "katex/dist/katex.min.css";
import "./globals.css";
import { Chrome } from "@/components/site/Chrome";

// Paper & Ink 디자인 언어(design.md v2) — 라틴은 Inter, 한글은 Noto Sans KR.
const inter = Inter({
  weight: ["400", "500", "600", "700"],
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const notoSansKr = Noto_Sans_KR({
  weight: ["400", "500", "600", "700", "900"],
  subsets: ["latin"],
  variable: "--font-noto",
  display: "swap",
});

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
    <html lang="ko" className={`${inter.variable} ${notoSansKr.variable}`}>
      <body>
        <Chrome>{children}</Chrome>
      </body>
    </html>
  );
}
