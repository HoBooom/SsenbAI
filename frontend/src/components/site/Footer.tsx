/* eslint-disable @next/next/no-img-element */
import Link from "next/link";
import { MVP_PRICING_ENABLED } from "@/lib/mvp-scope";

/**
 * 흰색 4단 푸터 (Paper & Ink 시안 Home.dc.html 충실) — 브랜드 + 학습·계정·더 보기 링크 열 +
 * 하단 저작권 바. 홈에서만 렌더(Chrome). 링크는 실제 앱 라우트로 매핑.
 */
const FIRST_SECTION = "/lessons/math.linear-algebra-numerics/s/1";

const COLS: { head: string; links: { label: string; href: string }[] }[] = [
  {
    head: "학습",
    links: [
      { label: "실력 진단", href: "/diagnosis" },
      { label: "커리큘럼", href: "/curriculum" },
      { label: "수학 for 인공지능", href: "/curriculum" },
      { label: "레슨 미리 보기", href: FIRST_SECTION },
      { label: "Tech 뉴스", href: "/news" },
    ],
  },
  {
    head: "계정",
    links: [
      { label: "로그인", href: "/login" },
      { label: "회원가입", href: "/signup" },
      { label: "마이페이지", href: "/me" },
      // "Pro 가격"은 MVP에서 생략(lib/mvp-scope.ts) — 라우트가 홈으로 리다이렉트된다.
      ...(MVP_PRICING_ENABLED ? [{ label: "Pro 가격", href: "/pricing" }] : []),
    ],
  },
  {
    head: "더 보기",
    links: [
      // 관리 콘솔은 공개 푸터에서 뺀다(2026-08-05) — 일반 사용자에게 노출할 링크가
      // 아니고, 권한자는 계정 메뉴로 들어간다(GlobalNav의 ADMIN_ROLES 분기).
      { label: "커리큘럼 로드맵", href: "/curriculum" },
    ],
  },
];

export function Footer() {
  return (
    <footer className="border-t border-hairline bg-canvas">
      <div className="mx-auto grid max-w-[1200px] grid-cols-2 gap-8 px-6 pt-12 sm:grid-cols-[1.4fr_1fr_1fr_1fr]">
        <div className="col-span-2 sm:col-span-1">
          <div className="mb-3 flex items-center gap-2">
            <img
              src="/assets/SsenbAI_logo.png"
              alt=""
              className="h-6 w-6 rounded-[5px]"
            />
            <span className="text-[17px] font-bold tracking-[-0.3px] text-ink">
              SsenbAI
            </span>
          </div>
          <p className="m-0 text-[13px] leading-[1.5] text-[#787774]">
            체계적으로 체화하는
            <br />
            AI 교육 플랫폼
          </p>
        </div>
        {COLS.map((col) => (
          <div key={col.head}>
            <p className="m-0 mb-2.5 text-[13px] font-semibold text-ink">{col.head}</p>
            <div className="flex flex-col gap-2">
              {col.links.map((l) => (
                <Link
                  key={l.label}
                  href={l.href}
                  className="text-[13px] text-[#787774] transition-colors hover:text-coral"
                >
                  {l.label}
                </Link>
              ))}
            </div>
          </div>
        ))}
      </div>
      <div className="mx-auto mt-8 flex max-w-[1200px] flex-col gap-2 border-t border-hairline px-6 pb-6 pt-4 text-[13px] text-[#9B9A97] sm:flex-row sm:justify-between">
        <span>© SsenbAI · Incheon, Korea</span>
        <span className="flex flex-wrap items-center gap-x-2 gap-y-1">
          <span>
            문의{" "}
            <a
              href="mailto:fitpiggy@inha.edu"
              className="text-[#9B9A97] underline underline-offset-2 transition-colors hover:text-ink"
            >
              fitpiggy@inha.edu
            </a>
          </span>
          <span aria-hidden="true">·</span>
          <span>이용약관 · 개인정보처리방침</span>
        </span>
      </div>
    </footer>
  );
}
