/**
 * 홈 (Paper & Ink 재설계, design.md v2 — 2026-07-11).
 * 사용자 제공 레퍼런스 HTML/이미지를 React로 백지 재구축. 마케팅 CTA는 코랄,
 * 히어로 비주얼은 mac 창 칸반 보드, 범주 색은 tag-chip 페어, 하이라이트 칩은 살짝 회전.
 * 라운드는 3~8px, 표면은 흰 종이 + 크림, 구조는 헤어라인.
 */
import Link from "next/link";

/* ---- 원자 ---- */
function Tag({ tone, children }: { tone: string; children: React.ReactNode }) {
  return (
    <span
      className={`inline-block rounded-[3px] px-1.5 py-0.5 text-[12px] font-medium leading-[1.2] ${tone}`}
    >
      {children}
    </span>
  );
}
const TAG = {
  blue: "bg-tag-blue-bg text-tag-blue-text",
  orange: "bg-tag-orange-bg text-tag-orange-text",
  green: "bg-tag-green-bg text-tag-green-text",
  purple: "bg-tag-purple-bg text-tag-purple-text",
  pink: "bg-tag-pink-bg text-tag-pink-text",
  yellow: "bg-tag-yellow-bg text-tag-yellow-text",
  gray: "bg-tag-gray-bg text-tag-gray-text",
};

function WinDots({ size = 10 }: { size?: number }) {
  const s = { width: size, height: size };
  return (
    <div className="flex gap-1.5">
      <span className="rounded-full bg-[#eb5757]" style={s} />
      <span className="rounded-full bg-[#f2c94c]" style={s} />
      <span className="rounded-full bg-[#27ae60]" style={s} />
    </div>
  );
}

function KCard({
  title,
  tags,
  meta,
}: {
  title: string;
  tags: React.ReactNode;
  meta: string;
}) {
  return (
    <div className="mb-2 rounded-[3px] bg-canvas p-2 px-2.5 shadow-card">
      <p className="mb-1.5 text-[13px] font-medium leading-[1.35] text-ink">{title}</p>
      <div className="mb-1.5 flex flex-wrap gap-1">{tags}</div>
      <div className="flex items-center gap-1.5">
        <span className="flex h-[18px] w-[18px] items-center justify-center rounded-full bg-tag-gray-bg text-[9px] font-semibold text-tag-gray-text">
          쎈
        </span>
        <span className="text-[11px] text-muted">{meta}</span>
      </div>
    </div>
  );
}

function Col({
  head,
  count,
  headTone,
  children,
  add,
}: {
  head: string;
  count: number;
  headTone: string;
  children: React.ReactNode;
  add?: boolean;
}) {
  return (
    <div className="min-w-0 flex-1">
      <div className="mb-2 flex items-center gap-1.5">
        <Tag tone={headTone}>{head}</Tag>
        <span className="text-[12px] text-muted">{count}</span>
      </div>
      {children}
      {add && <div className="px-0.5 py-1 text-[12px] text-faint">＋ 레슨 추가</div>}
    </div>
  );
}

/* ---- 히어로 ---- */
function Hero() {
  return (
    <header className="bg-hero">
      <div className="mx-auto max-w-[1080px] px-6 pb-[104px] pt-[88px]">
        <div className="grid grid-cols-1 items-center gap-14 lg:grid-cols-[1.05fr_1fr]">
          {/* copy */}
          <div>
            <h1 className="mb-6 font-heading text-[40px] font-bold leading-[1.05] tracking-[-0.875px] text-ink sm:text-[56px] sm:tracking-[-1.25px]">
              SsenbAI가 알려주는
              <br />
              가장 효율적인{" "}
              <span className="inline-block -rotate-1 rounded-[6px] bg-chip-blue px-[0.28em] py-[0.02em] text-white">
                AI공부
              </span>
            </h1>
            <p className="mb-7 text-[18px] leading-[1.5] text-secondary">
              LLM? 컴퓨터 비전?
              <br />
              따라가기만 하면 성장하는 체계적인 커리큘럼
            </p>
            <p className="mb-4 text-[16px] text-ink">
              지금 <b className="font-semibold">첫 걸음</b>을 시작하세요
            </p>
            <div className="flex gap-3">
              <Link
                href="/curriculum"
                className="inline-flex items-center justify-center rounded-[4px] bg-coral px-6 py-3 text-[16px] font-medium text-on-dark active:bg-coral-active"
              >
                학습하기
              </Link>
              <Link
                href="/curriculum"
                className="inline-flex items-center justify-center rounded-[4px] border border-border-input bg-canvas px-[23px] py-[11px] text-[16px] font-medium text-ink"
              >
                커리큘럼 보기
              </Link>
            </div>
          </div>

          {/* visual — mac window kanban */}
          <div className="relative">
            <div className="absolute -right-2 -top-6 z-10 flex flex-col gap-1.5 rounded-[6px] bg-canvas px-3 py-2 shadow-raised">
              <WinDots size={7} />
              <span className="whitespace-nowrap text-[13px] font-semibold text-ink">
                Machine Learning
              </span>
            </div>
            <div className="absolute -bottom-6 -left-4 z-10 flex flex-col gap-1.5 rounded-[6px] bg-canvas px-3 py-2 shadow-raised">
              <WinDots size={7} />
              <span className="whitespace-nowrap text-[13px] font-semibold text-ink">
                All about AI study
              </span>
            </div>

            <div className="overflow-hidden rounded-[8px] bg-canvas shadow-raised">
              <div className="flex items-center gap-1.5 border-b border-hairline px-3 py-2.5">
                <WinDots />
                <span className="ml-1.5 text-[12px] font-medium text-muted">
                  SsenbAI — 나의 학습 보드
                </span>
              </div>
              <div className="flex gap-3 overflow-hidden bg-canvas-soft p-3.5">
                <Col head="학습 예정" count={3} headTone={TAG.yellow} add>
                  <KCard
                    title="Transformer 구조 뜯어보기"
                    tags={<><Tag tone={TAG.purple}>LLM</Tag><Tag tone={TAG.gray}>L2</Tag></>}
                    meta="4월 12일"
                  />
                  <KCard
                    title="CNN 첫걸음"
                    tags={<><Tag tone={TAG.blue}>CV</Tag><Tag tone={TAG.gray}>L1</Tag></>}
                    meta="4월 15일"
                  />
                </Col>
                <Col head="학습 중" count={2} headTone={TAG.blue}>
                  <KCard
                    title="경사하강법 완전 정복"
                    tags={<><Tag tone={TAG.orange}>ML</Tag><Tag tone={TAG.pink}>중요</Tag></>}
                    meta="진행률 60%"
                  />
                  <KCard
                    title="파이썬으로 배우는 선형대수"
                    tags={<><Tag tone={TAG.orange}>ML</Tag><Tag tone={TAG.gray}>L1</Tag></>}
                    meta="진행률 35%"
                  />
                </Col>
                <Col head="완료" count={5} headTone={TAG.green}>
                  <KCard title="AI 공부, 뭐부터 시작하지?" tags={<Tag tone={TAG.green}>기초</Tag>} meta="완료 ✓" />
                  <KCard title="개발 환경 세팅" tags={<Tag tone={TAG.green}>기초</Tag>} meta="완료 ✓" />
                </Col>
              </div>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}

/* ---- 섹션 헤드 ---- */
function SecHead({
  eyebrow,
  title,
  desc,
}: {
  eyebrow: string;
  title: string;
  desc?: string;
}) {
  return (
    <div className="mb-9">
      <span className="mb-2.5 block text-[12px] font-semibold uppercase tracking-[1px] text-muted">
        {eyebrow}
      </span>
      <h2 className="font-heading text-[36px] font-bold leading-[1.15] tracking-[-0.5px] text-ink">
        {title}
      </h2>
      {desc && <p className="mt-3 max-w-[560px] text-[16px] leading-[1.55] text-secondary">{desc}</p>}
    </div>
  );
}

/* ---- 레슨 ---- */
const LESSONS = [
  { well: "bg-tag-blue-bg", tag: TAG.blue, tagLabel: "CV", level: "L3", title: "컴퓨터 비전 심화", desc: "객체 탐지부터 세그멘테이션까지 · 12개 레슨" },
  { well: "bg-tag-orange-bg", tag: TAG.orange, tagLabel: "ML", level: "L1", title: "머신러닝 첫걸음", desc: "수학 없이 시작하는 ML 입문 · 8개 레슨" },
  { well: "bg-tag-purple-bg", tag: TAG.purple, tagLabel: "LLM", level: "L2", title: "대규모 언어 모델", desc: "Transformer부터 프롬프팅까지 · 10개 레슨" },
  { well: "bg-tag-green-bg", tag: TAG.green, tagLabel: "기초", level: "L1", title: "AI 공부 로드맵", desc: "뭐부터 시작할지 막막할 때 · 5개 레슨" },
];

function Lessons() {
  return (
    <section className="py-[88px]">
      <div className="mx-auto max-w-[1080px] px-6">
        <SecHead
          eyebrow="Lessons"
          title="체계적인 커리큘럼"
          desc="기초부터 최신 모델까지, 순서대로 따라가기만 하면 되는 레슨 구성. 각 레슨은 난이도(L1–L3)와 분야 태그로 분류됩니다."
        />
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {LESSONS.map((l) => (
            <Link
              key={l.title}
              href="/curriculum"
              className="block overflow-hidden rounded-[8px] border border-hairline bg-canvas text-ink transition-shadow hover:shadow-card"
            >
              <div className={`flex h-[120px] items-start justify-between p-3 ${l.well}`}>
                <Tag tone={l.tag}>{l.tagLabel}</Tag>
                <span className="rounded-[3px] bg-white/70 px-1.5 py-0.5 text-[12px] font-medium text-secondary">
                  {l.level}
                </span>
              </div>
              <div className="p-4">
                <h3 className="mb-1.5 text-[17px] font-semibold leading-[1.4] text-ink">{l.title}</h3>
                <p className="text-[13px] leading-[1.45] text-muted">{l.desc}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </section>
  );
}

/* ---- 로드맵 ---- */
const STEPS = [
  { no: "01", title: "레벨 테스트", desc: "5분 테스트로 현재 위치를 확인하고 시작 지점을 추천받으세요.", tag: TAG.gray, tagLabel: "5분" },
  { no: "02", title: "맞춤 커리큘럼 배정", desc: "분야와 난이도에 맞는 레슨이 나의 학습 보드에 자동으로 배치됩니다.", tag: TAG.blue, tagLabel: "자동" },
  { no: "03", title: "매일 한 레슨씩", desc: "진행률과 복습 알림으로 흐름이 끊기지 않게 관리해 드립니다.", tag: TAG.orange, tagLabel: "매일 20분" },
  { no: "04", title: "프로젝트로 마무리", desc: "배운 것을 실제 미니 프로젝트로 완성하고 포트폴리오에 추가하세요.", tag: TAG.green, tagLabel: "수료" },
];

function Roadmap() {
  return (
    <section className="pb-[88px]">
      <div className="mx-auto max-w-[1080px] px-6">
        <SecHead eyebrow="How it works" title="따라가기만 하면 됩니다" />
        <div className="border-t border-hairline">
          {STEPS.map((s, i) => (
            <div
              key={s.no}
              className={`flex items-baseline gap-5 px-1 py-5 ${i < STEPS.length - 1 ? "border-b border-hairline" : ""}`}
            >
              <span className="w-8 shrink-0 text-[13px] font-semibold text-faint">{s.no}</span>
              <div className="flex-1">
                <h3 className="mb-0.5 text-[17px] font-semibold text-ink">{s.title}</h3>
                <p className="text-[14px] leading-[1.5] text-secondary">{s.desc}</p>
              </div>
              <Tag tone={s.tag}>{s.tagLabel}</Tag>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

/* ---- 뉴스 ---- */
function News() {
  return (
    <section className="pb-[88px]">
      <div className="mx-auto max-w-[1080px] px-6">
        <SecHead
          eyebrow="News"
          title="AI 뉴스, 공부거리로"
          desc="이번 주 AI 소식을 커리큘럼과 연결해서 정리해 드립니다."
        />
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          {[
            { title: "2026년, 어떤 모델부터 공부해야 할까", meta: "쎈비 · 7월 8일", well: "bars" },
            { title: "컴퓨터 비전 최신 논문 3편, 쉽게 풀어보기", meta: "쎈비 · 7월 4일", well: "doodle" },
            { title: "분야별 용어 사전 업데이트 — 새 용어 24개", meta: "쎈비 · 6월 30일", well: "tags" },
          ].map((n) => (
            <Link
              key={n.title}
              href="/news"
              className="block overflow-hidden rounded-[8px] border border-hairline bg-canvas text-ink transition-shadow hover:shadow-card"
            >
              <div className="flex h-[130px] items-center justify-center border-b border-hairline bg-canvas-soft">
                {n.well === "bars" && (
                  <div className="flex h-[70px] items-end gap-1.5">
                    <span className="w-3.5 rounded-t-[2px] bg-chip-red" style={{ height: "40%" }} />
                    <span className="w-3.5 rounded-t-[2px] bg-chip-orange" style={{ height: "75%" }} />
                    <span className="w-3.5 rounded-t-[2px] bg-chip-green" style={{ height: "55%" }} />
                    <span className="w-3.5 rounded-t-[2px] bg-chip-blue" style={{ height: "95%" }} />
                  </div>
                )}
                {n.well === "doodle" && (
                  <svg
                    width="120"
                    height="70"
                    viewBox="0 0 120 70"
                    fill="none"
                    stroke="#37352f"
                    strokeWidth={2}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  >
                    <rect x="10" y="12" width="100" height="46" rx="6" />
                    <circle cx="42" cy="35" r="9" />
                    <circle cx="78" cy="35" r="9" />
                    <path d="M51 35 h18" />
                    <path d="M30 6 q30 -8 60 0" />
                  </svg>
                )}
                {n.well === "tags" && (
                  <div className="flex gap-1.5">
                    <Tag tone={TAG.purple}>LLM</Tag>
                    <Tag tone={TAG.blue}>CV</Tag>
                    <Tag tone={TAG.orange}>ML</Tag>
                    <Tag tone={TAG.green}>RL</Tag>
                  </div>
                )}
              </div>
              <div className="p-4">
                <h3 className="mb-2 text-[17px] font-semibold leading-[1.4] text-ink">{n.title}</h3>
                <p className="text-[13px] leading-[1.45] text-muted">{n.meta}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </section>
  );
}

/* ---- CTA 밴드 ---- */
function CtaBand() {
  return (
    <section className="bg-cta py-24 text-center">
      <div className="mx-auto max-w-[1080px] px-6">
        <h2 className="mb-7 font-heading text-[44px] font-bold leading-[1.08] tracking-[-0.875px] text-ink">
          지금{" "}
          <span className="inline-block rotate-[1.2deg] rounded-[6px] bg-chip-orange px-[0.28em] py-[0.02em] text-white">
            첫 걸음
          </span>
          을 시작하세요
        </h2>
        <Link
          href="/curriculum"
          className="inline-flex items-center justify-center rounded-[8px] bg-ink-solid px-5 py-2.5 text-[15px] font-medium text-on-dark"
        >
          무료로 시작하기
        </Link>
      </div>
    </section>
  );
}

export function HomeV2() {
  return (
    <div className="overflow-x-hidden bg-canvas">
      <Hero />
      <Lessons />
      <Roadmap />
      <News />
      <CtaBand />
    </div>
  );
}
