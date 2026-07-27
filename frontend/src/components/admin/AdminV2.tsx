"use client";

/**
 * 관리 콘솔 (/admin) — Claude Design "Admin.dc.html" 충실 구현(Paper & Ink, Notion식 보드).
 *
 * 구성: 콘솔 상단바 → 보드 헤더(📮 콘텐츠 검수 현황) → 크림(#F7F6F3) 3열 칸반(초안/검수 중/발행됨)
 *       → 최근 편집 표. 페이지 배경 = 크림. 전역 Chrome(nav/footer)은 그대로 두고, 시안의
 *       콘솔 상단바 요소는 페이지 본문 상단에 렌더한다.
 *
 * 데이터: 콘텐츠 상태 목록 API가 아직 없어 시안과 동일한 대표 데이터를 컴포넌트 상수로 두고
 *         정적 렌더한다(데이터/뷰 분리 — 추후 content-pipeline 상태머신 API 연결 가능).
 *
 * 뷰 전환: 콘솔 상단바 세그먼트 — "콘텐츠 검수"(기본, 현 칸반) ↔ "진단 문항"(DiagItemsPanel,
 *          GET/PUT /admin/diagnostics/items 소비).
 *
 * 가드: instructor/org_admin/super_admin만 접근. 비로그인 → /login, 권한 없음 → / (홈으로).
 *       mock 모드는 세션이 없어 읽기 전용 콘솔로 렌더(진단 문항 뷰 = diag-core-v1 뱅크
 *       읽기 전용, 상태 전이 버튼 비활성).
 */
import { useEffect, useState } from "react";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { AUTH_EVENT, getStoredUser, type Role, type StoredUser } from "@/lib/auth";
import { BRAND } from "@/lib/assets";
import { DATA_SOURCE } from "@/lib/config";
import { DiagItemsPanel } from "./DiagItemsPanel";

const ADMIN_ROLES = new Set<Role>(["instructor", "org_admin", "super_admin"]);

/* ══════════════════ 색상 스펙(Admin.dc.html) ══════════════════ */

type Tone = { bg: string; tx: string };

/** 트랙/영역·보조 태그 톤. */
const TAG: Record<string, Tone> = {
  기초: { bg: "#DDEBF1", tx: "#0B6E99" },
  코어: { bg: "#FAEBDD", tx: "#D9730D" },
  수학: { bg: "#EAE4F2", tx: "#6940A5" },
  CV: { bg: "#DDEBF1", tx: "#0B6E99" },
  커리큘럼: { bg: "#DDEBF1", tx: "#0B6E99" },
  "수학·챕터2": { bg: "#EAE4F2", tx: "#6940A5" },
  "수학·시각자료": { bg: "#EAE4F2", tx: "#6940A5" },
  중요: { bg: "#F4DFEB", tx: "#AD1A72" },
  neutral: { bg: "#EBECED", tx: "#64645F" },
  green: { bg: "#DDEDEA", tx: "#0F7B6C" },
};

/** 상태 컬럼 스펙: 상태 칩 톤. */
type StatusKey = "draft" | "review" | "published";
const STATUS: Record<StatusKey, { label: string; chip: Tone }> = {
  draft: { label: "초안", chip: { bg: "#EBECED", tx: "#64645F" } },
  review: { label: "검수 중", chip: { bg: "#FBF3DB", tx: "#DFAB01" } },
  published: { label: "발행됨", chip: { bg: "#DDEDEA", tx: "#0F7B6C" } },
};

/** 카드별 작성자 아바타(역할 기준 — 시안은 컬럼이 아닌 카드 단위로 톤이 다름). */
type AvatarKey = "author" | "reviewer" | "publisher";
const AVATAR: Record<AvatarKey, { tone: Tone; initial: string }> = {
  author: { tone: { bg: "#FAEBDD", tx: "#D9730D" }, initial: "저" },
  reviewer: { tone: { bg: "#DDEDEA", tx: "#0F7B6C" }, initial: "검" },
  publisher: { tone: { bg: "#DDEBF1", tx: "#0B6E99" }, initial: "발" },
};

/** 역할칩 톤(super_admin = 시안 명시값). */
const ROLE_CHIP: Record<Role, Tone> = {
  super_admin: { bg: "#EAE4F2", tx: "#6940A5" },
  org_admin: { bg: "#DDEBF1", tx: "#0B6E99" },
  instructor: { bg: "#DDEDEA", tx: "#0F7B6C" },
  learner: { bg: "#EBECED", tx: "#64645F" },
};

/* ══════════════════ 대표 데이터(정적 — 추후 API 연결) ══════════════════ */

type TagRef = { label: string; tone: keyof typeof TAG };
type Card = { id: string; title: string; tags: TagRef[]; avatar: AvatarKey; byline: string;
  /** 있으면 카드 전체가 링크가 된다 — 예: 커리큘럼 페이지의 해당 과목으로 이동. */
  href?: string };
type Column = { status: StatusKey; count: number; cards: Card[]; more?: string };

const BOARD: Column[] = [
  {
    status: "draft",
    count: 1,
    cards: [
      {
        id: "d1",
        title: "프로그래밍·데이터 for 인공지능",
        tags: [{ label: "기초", tone: "기초" }, { label: "10챕터", tone: "neutral" }],
        avatar: "author",
        byline: "curriculum-author · 7월 11일",
      },
    ],
  },
  {
    status: "review",
    count: 12,
    more: "수학 트랙 7개 더 보기 …",
    cards: [
      {
        id: "r0",
        title: "머신러닝 — 15챕터 커리큘럼",
        tags: [
          { label: "코어", tone: "코어" },
          { label: "커리큘럼", tone: "커리큘럼" },
          { label: "15챕터", tone: "neutral" },
          { label: "100목차", tone: "neutral" },
        ],
        avatar: "author",
        byline: "curriculum-author · 7월 24일",
        href: "/curriculum?subject=machine-learning",
      },
      {
        id: "r1",
        title: "선형대수 기초와 수치계산",
        tags: [
          { label: "수학", tone: "수학" },
          { label: "중요", tone: "중요" },
          { label: "6목차", tone: "neutral" },
        ],
        avatar: "reviewer",
        byline: "content-reviewer · 7월 11일",
      },
      {
        id: "r2",
        title: "데이터의 수학적 표현",
        tags: [{ label: "수학", tone: "수학" }, { label: "6목차", tone: "neutral" }],
        avatar: "reviewer",
        byline: "content-reviewer · 7월 9일",
      },
      {
        id: "r3",
        title: "함수와 미분",
        tags: [{ label: "수학", tone: "수학" }, { label: "6목차", tone: "neutral" }],
        avatar: "author",
        byline: "curriculum-author · 7월 9일",
      },
      {
        id: "r4",
        title: "최적화",
        tags: [{ label: "수학", tone: "수학" }, { label: "6목차", tone: "neutral" }],
        avatar: "reviewer",
        byline: "content-reviewer · 7월 7일",
      },
    ],
  },
  {
    status: "published",
    count: 1,
    cards: [
      {
        id: "p1",
        title: "CNN 이미지 분류기 (CIFAR-10)",
        tags: [
          { label: "CV", tone: "CV" },
          { label: "모델 레슨", tone: "green" },
        ],
        avatar: "publisher",
        byline: "content_version 1 · 6월 26일",
      },
    ],
  },
];

type EditRow = { change: string; target: TagRef; date: string };
const RECENT_EDITS: EditRow[] = [
  {
    change: "2.4 코드 블록을 Log-Sum-Exp trick 구현으로 교체",
    target: { label: "수학 · 챕터 2", tone: "수학·챕터2" },
    date: "7월 11일",
  },
  {
    change: "커리큘럼 흐름 맵 — AI 엔지니어 10과목 로드맵 반영",
    target: { label: "커리큘럼", tone: "커리큘럼" },
    date: "7월 11일",
  },
  {
    change: "2.2 rank 시각화를 Manim 3D 그림자 투영으로 교체",
    target: { label: "수학 · 시각자료", tone: "수학·시각자료" },
    date: "7월 10일",
  },
];

/* ══════════════════ 프리미티브 ══════════════════ */

function Chip({ tone, size = 11, children }: { tone: Tone; size?: number; children: React.ReactNode }) {
  return (
    <span
      className="inline-flex items-center rounded-[3px] font-medium leading-none"
      style={{ background: tone.bg, color: tone.tx, fontSize: size, padding: "2px 8px", letterSpacing: 0 }}
    >
      {children}
    </span>
  );
}

function Tag({ t }: { t: TagRef }) {
  const tone = TAG[t.tone] ?? TAG.neutral;
  return (
    <span
      className="inline-flex items-center rounded-[3px] font-medium leading-none"
      style={{ background: tone.bg, color: tone.tx, fontSize: 11, padding: "2px 6px" }}
    >
      {t.label}
    </span>
  );
}

/* ══════════════════ 콘솔 상단바 ══════════════════ */

/** 콘솔 뷰 — content = 콘텐츠 검수 칸반(기본), diag = 진단 문항 검수 */
type ConsoleView = "content" | "diag";
const VIEW_LABEL: Record<ConsoleView, string> = { content: "콘텐츠 검수", diag: "진단 문항" };

function ViewSegment({
  view,
  onChange,
}: {
  view: ConsoleView;
  onChange: (v: ConsoleView) => void;
}) {
  return (
    <div
      className="flex items-center"
      style={{ background: "#F1F0EE", borderRadius: 4, padding: 2, gap: 2, marginLeft: 6 }}
      role="tablist"
      aria-label="콘솔 뷰 전환"
    >
      {(["content", "diag"] as const).map((v) => {
        const active = view === v;
        return (
          <button
            key={v}
            type="button"
            role="tab"
            aria-selected={active}
            onClick={() => onChange(v)}
            className="rounded-[3px] text-[13px] font-medium leading-none"
            style={{
              padding: "5px 10px",
              background: active ? "#FFFFFF" : "transparent",
              color: active ? "#37352F" : "#787774",
              boxShadow: active
                ? "rgba(15,15,15,0.06) 0 0 0 1px, rgba(15,15,15,0.04) 0 1px 2px"
                : "none",
            }}
          >
            {VIEW_LABEL[v]}
          </button>
        );
      })}
    </div>
  );
}

function ConsoleBar({
  user,
  view,
  onViewChange,
}: {
  user: StoredUser | null; // null = mock 모드(세션 없음 — 읽기 전용)
  view: ConsoleView;
  onViewChange: (v: ConsoleView) => void;
}) {
  const roleTone = user ? ROLE_CHIP[user.role] : TAG.neutral;
  return (
    <div
      className="sticky top-0 z-50"
      style={{ background: "#FFFFFF", borderBottom: "1px solid #E9E9E7" }}
    >
      <div className="mx-auto flex max-w-[1200px] items-center" style={{ gap: 14, padding: "12px 24px" }}>
        <a href="/" className="flex shrink-0 items-center">
          <Image
            src={BRAND.icon}
            alt="SsenbAI"
            width={26}
            height={26}
            className="block h-[26px] w-[26px] rounded-[5px] object-contain"
          />
        </a>
        <span className="text-[15px] font-bold" style={{ color: "#37352F" }}>
          관리 콘솔
        </span>
        <span
          className="inline-flex items-center rounded-[3px] text-[12px] font-medium leading-none"
          style={{ background: roleTone.bg, color: roleTone.tx, padding: "2px 8px" }}
        >
          {user ? user.role : "mock · 읽기 전용"}
        </span>
        <ViewSegment view={view} onChange={onViewChange} />
        <div className="ml-auto flex items-center" style={{ gap: 14 }}>
          <a href="/curriculum" className="text-[13px]" style={{ color: "#787774" }}>
            커리큘럼 →
          </a>
          <a href="/me" className="text-[13px]" style={{ color: "#787774" }}>
            내 계정
          </a>
          <a href="/" className="text-[13px]" style={{ color: "#787774" }}>
            홈페이지로 →
          </a>
        </div>
      </div>
    </div>
  );
}

/* ══════════════════ 보드 헤더 ══════════════════ */

function toolbarItemCls() {
  return "rounded-[3px] text-[14px] transition-colors";
}

function BoardHeader() {
  return (
    <div style={{ background: "#FFFFFF", borderBottom: "1px solid #E9E9E7" }}>
      <div className="mx-auto max-w-[1200px]" style={{ padding: "32px 24px 0" }}>
        <h1
          className="text-[28px] font-bold"
          style={{ color: "#37352F", letterSpacing: "-0.25px", marginBottom: 6 }}
        >
          📮 콘텐츠 검수 현황
        </h1>
        <p className="text-[14px]" style={{ color: "#9B9A97", lineHeight: 1.5, marginBottom: 20 }}>
          카드를 클릭해 상세를 확인하세요. 발행은 사람 검수 100% 통과 후에만 가능합니다.
        </p>
        <div className="flex items-center" style={{ gap: 4, paddingBottom: 10 }}>
          <button
            type="button"
            className="tb-item flex items-center gap-[6px] rounded-[3px] text-[14px] font-semibold"
            style={{ color: "#37352F", padding: "6px 8px" }}
          >
            ▦ 상태별 보드 <span style={{ color: "#9B9A97" }}>⌄</span>
          </button>
          <span className="flex-1" />
          {["속성", "필터", "정렬", "🔍 검색"].map((label) => (
            <button
              key={label}
              type="button"
              className={`${toolbarItemCls()} tb-item`}
              style={{ color: "#787774", padding: "6px 8px" }}
            >
              {label}
            </button>
          ))}
          <button
            type="button"
            className="rounded-[3px] text-[14px] font-medium leading-none new-lesson-btn"
            style={{ background: "#2EAADC", color: "#FFFFFF", padding: "8px 12px", marginLeft: 6 }}
          >
            새 레슨
          </button>
        </div>
      </div>
    </div>
  );
}

/* ══════════════════ 칸반 카드 / 컬럼 ══════════════════ */

function BoardCard({ card }: { card: Card }) {
  const av = AVATAR[card.avatar];
  const body = (
    <div
      className="board-card cursor-pointer"
      style={{
        background: "#FFFFFF",
        borderRadius: 3,
        boxShadow: "rgba(15,15,15,0.06) 0 0 0 1px, rgba(15,15,15,0.06) 0 2px 4px",
        padding: "10px 12px",
      }}
    >
      <div className="text-[13px] font-medium" style={{ color: "#37352F", lineHeight: 1.4, marginBottom: 8 }}>
        📄 {card.title}
      </div>
      <div className="flex flex-wrap" style={{ gap: 4, marginBottom: 8 }}>
        {card.tags.map((t) => (
          <Tag key={t.label} t={t} />
        ))}
      </div>
      <div className="flex items-center" style={{ gap: 6 }}>
        <span
          className="inline-flex shrink-0 items-center justify-center rounded-full font-bold"
          style={{ width: 18, height: 18, background: av.tone.bg, color: av.tone.tx, fontSize: 9 }}
          aria-hidden
        >
          {av.initial}
        </span>
        <span className="text-[11px]" style={{ color: "#9B9A97" }}>
          {card.byline}
        </span>
      </div>
    </div>
  );
  /* href 가 있는 카드는 통째로 링크가 된다(머신러닝 → 커리큘럼 페이지). */
  return card.href ? (
    <a href={card.href} className="block no-underline">
      {body}
    </a>
  ) : (
    body
  );
}

function BoardColumn({ column }: { column: Column }) {
  const s = STATUS[column.status];
  return (
    <div>
      <div className="flex items-center" style={{ gap: 8, marginBottom: 10 }}>
        <Chip tone={s.chip} size={12}>
          {s.label}
        </Chip>
        <span className="text-[12px]" style={{ color: "#9B9A97" }}>
          {column.count}
        </span>
        <span className="ml-auto text-[14px]" style={{ color: "#C4C3C0" }}>
          ⋯ ＋
        </span>
      </div>
      <div className="flex flex-col" style={{ gap: 8 }}>
        {column.cards.map((c) => (
          <BoardCard key={c.id} card={c} />
        ))}
        {column.more ? (
          <div className="text-[12px]" style={{ color: "#9B9A97", padding: "4px 2px" }}>
            {column.more}
          </div>
        ) : (
          <div className="text-[12px]" style={{ color: "#C4C3C0", padding: "4px 2px" }}>
            ＋ 항목 추가
          </div>
        )}
      </div>
    </div>
  );
}

/* ══════════════════ 최근 편집 표 ══════════════════ */

function RecentEdits() {
  return (
    <div className="mx-auto max-w-[1200px]" style={{ padding: "0 24px 64px" }}>
      <div style={{ background: "#FFFFFF", border: "1px solid #E9E9E7", borderRadius: 8, overflow: "hidden" }}>
        <div className="flex items-center" style={{ gap: 10, padding: "14px 20px", borderBottom: "1px solid #E9E9E7" }}>
          <h2 className="text-[17px] font-semibold" style={{ color: "#37352F" }}>
            최근 편집
          </h2>
          <span className="text-[12px]" style={{ color: "#9B9A97" }}>
            git dual-write — UI 편집이 저장소에 동시 반영됩니다
          </span>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr auto auto", columnGap: 24 }}>
          {/* 헤더행 */}
          {["변경 내용", "대상", "일자"].map((h) => (
            <div
              key={h}
              className="text-[11px] font-semibold uppercase"
              style={{
                background: "#F7F6F3",
                borderBottom: "1px solid #E9E9E7",
                padding: "10px 20px",
                letterSpacing: 1,
                color: "#9B9A97",
              }}
            >
              {h}
            </div>
          ))}
          {/* 각 행 */}
          {RECENT_EDITS.map((row, i) => {
            const last = i === RECENT_EDITS.length - 1;
            const cellStyle = {
              padding: "12px 20px",
              borderBottom: last ? "none" : "1px solid #E9E9E7",
              display: "flex",
              alignItems: "center",
            } as const;
            return (
              <div key={row.change} style={{ display: "contents" }}>
                <div className="text-[14px]" style={{ ...cellStyle, color: "#37352F" }}>
                  {row.change}
                </div>
                <div style={{ ...cellStyle, justifySelf: "start" }}>
                  <Tag t={row.target} />
                </div>
                <div className="text-[13px]" style={{ ...cellStyle, color: "#9B9A97", whiteSpace: "nowrap" }}>
                  {row.date}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/* ══════════════════ 콘솔 본문 ══════════════════ */

function Console({ user }: { user: StoredUser | null }) {
  const [view, setView] = useState<ConsoleView>("content"); // 기본 = 기존 콘텐츠 검수 뷰
  return (
    <div style={{ background: "#F7F6F3", minHeight: "100%" }}>
      <ConsoleBar user={user} view={view} onViewChange={setView} />
      {view === "content" ? (
        <>
          <BoardHeader />
          {/* 칸반 보드 */}
          <div
            className="mx-auto grid max-w-[1200px]"
            style={{
              padding: "20px 24px 40px",
              gridTemplateColumns: "repeat(3, 1fr)",
              gap: 20,
              alignItems: "start",
            }}
          >
            {BOARD.map((col) => (
              <BoardColumn key={col.status} column={col} />
            ))}
          </div>
          <RecentEdits />
        </>
      ) : (
        <DiagItemsPanel />
      )}
      {/* 로컬 hover 스타일 — 전역 globals.css 수정 없이 컴포넌트 스코프 */}
      <style>{`
        .tb-item:hover { background: #F7F6F3; }
        .new-lesson-btn:hover { background: #2795C2; }
      `}</style>
    </div>
  );
}

/* ══════════════════ 역할 가드 + 진입점 ══════════════════ */

export function AdminV2() {
  const router = useRouter();
  const [checked, setChecked] = useState(false);
  const [user, setUser] = useState<StoredUser | null>(null);

  useEffect(() => {
    if (DATA_SOURCE !== "api") return;
    const sync = () => {
      const u = getStoredUser();
      setUser(u);
      setChecked(true);
      if (!u) {
        router.replace("/login");
      } else if (!ADMIN_ROLES.has(u.role)) {
        router.replace("/");
      }
    };
    sync();
    window.addEventListener(AUTH_EVENT, sync);
    return () => window.removeEventListener(AUTH_EVENT, sync);
  }, [router]);

  // mock 모드 — 세션 개념이 없어 읽기 전용 콘솔로 렌더(진단 문항 뷰 = 정적 뱅크
  // 목록 표시, 상태 전이 버튼 비활성 — "API 모드에서 사용 가능")
  if (DATA_SOURCE !== "api") {
    return <Console user={null} />;
  }

  // 가드 판정 전 / 리다이렉트 중 — 콘텐츠 플래시 방지
  if (!checked || !user || !ADMIN_ROLES.has(user.role)) {
    return (
      <div className="mx-auto max-w-[680px] px-6 py-24 text-center">
        <p className="text-[14px]" style={{ color: "#9B9A97" }}>
          불러오는 중…
        </p>
      </div>
    );
  }

  return <Console user={user} />;
}
