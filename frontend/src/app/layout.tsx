import type { Metadata } from "next";
import { Black_Han_Sans, Noto_Sans_KR } from "next/font/google";
import "katex/dist/katex.min.css";
import "./globals.css";
import { GlobalNav } from "@/components/nav/GlobalNav";
import { SubNav } from "@/components/nav/SubNav";
import { Footer } from "@/components/site/Footer";

const blackHanSans = Black_Han_Sans({
  weight: "400",
  subsets: ["latin"],
  variable: "--font-black-han",
  display: "swap",
});

const notoSansKr = Noto_Sans_KR({
  weight: ["400", "500", "700", "900"],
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
    <html lang="ko" className={`${blackHanSans.variable} ${notoSansKr.variable}`}>
      <body className="flex min-h-screen flex-col">
        <GlobalNav />
        <SubNav />
        <main className="flex-1">{children}</main>
        <Footer />
      </body>
    </html>
  );
}
