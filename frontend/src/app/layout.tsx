import type { Metadata } from "next";
import "katex/dist/katex.min.css";
import "./globals.css";
import { Chrome } from "@/components/site/Chrome";
import { Analytics } from "@vercel/analytics/next";

const SITE_URL = "https://www.ssenbai.com";
const TITLE = "SsenbAI — 체계적으로 체화하는 AI 교육";
const DESCRIPTION =
  "개념과 블록 배치형 실습을 한 화면에서. 체계적으로 ML을 손으로 익히는 학습 플랫폼.";

/**
 * 링크 미리보기(Open Graph) — 카카오톡·슬랙·X 등이 읽는다.
 *
 * og:image가 없으면 각 앱이 페이지에서 아무 이미지나 주워 쓴다. 예전에는 정사각
 * 아이콘이 잡혀 1.91:1 미리보기 틀에서 뭉개졌다. 전용 1200×630 이미지를 지정한다.
 *
 * metadataBase가 있어야 상대 경로가 절대 URL로 바뀐다 — OG는 절대 URL만 받는다.
 */
export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: TITLE,
  description: DESCRIPTION,
  openGraph: {
    type: "website",
    locale: "ko_KR",
    url: SITE_URL,
    siteName: "SsenbAI",
    title: TITLE,
    description: DESCRIPTION,
    images: [{ url: "/og-image.png", width: 1200, height: 630, alt: TITLE }],
  },
  twitter: {
    card: "summary_large_image",
    title: TITLE,
    description: DESCRIPTION,
    images: ["/og-image.png"],
  },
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
        {/* Vercel Web Analytics — 방문자·페이지뷰. Vercel 배포에서만 수집되고
            로컬·다른 호스트에서는 아무것도 보내지 않는다(패키지가 알아서 판별).
            쿠키를 쓰지 않아 동의 배너 없이도 쓸 수 있다. */}
        <Analytics />
      </body>
    </html>
  );
}
