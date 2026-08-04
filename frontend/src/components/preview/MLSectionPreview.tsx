"use client";

/**
 * ML 트랙 정적 미리보기 (/preview/ml) — 시안 "SectionML.dc.html" 충실 구현.
 * 좌 272px 크림 코스 패널(접이식) + 중앙 개념|실습 2열 + 우 232px 글로벌 레일(접이식).
 * 5.3↔5.4 전환·퀴즈 상태는 전부 클라이언트 로컬(정적 미리보기 — API 없음).
 *
 * 시안 대비 의도적 차이: 개념 Easy/Master 토글 제거(이중 깊이 폐지, 2026-07-12) —
 * 개념 블록은 단일 body 서술, 수식 카드는 상시 노출.
 */
import { useEffect, useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { BRAND } from "@/lib/assets";
import { AUTH_EVENT, getStoredUser, logout, type StoredUser } from "@/lib/auth";
import { MVP_PRICING_ENABLED } from "@/lib/mvp-scope";
import {
  ML_PREVIEW_NEXT_FALLBACK,
  ML_PREVIEW_OPEN_CHAPTER,
  ML_PREVIEW_ORDER,
  ML_PREVIEW_PREV_FALLBACK,
  ML_PREVIEW_SECTIONS,
  ML_PREVIEW_TOC,
  type MLSectionId,
} from "@/content/ml-preview";

const MATH_FIRST_LESSON = "/lessons/math.data-representation/s/1";
const FORMULA_FONT = "'STIX Two Math','Cambria Math',Georgia,serif";
const FRAMEWORKS = ["sklearn", "XGBoost", "LightGBM"];

/** 목차 제목의 짧은 형(하단 내비 라벨) — "LightGBM — 더 빠르게, 더 크게" → "LightGBM" */
function shortTitle(title: string): string {
  return title.split(" — ")[0];
}

export function MLSectionPreview() {
  const [sec, setSec] = useState<MLSectionId>("5-3");
  const [leftOpen, setLeftOpen] = useState(true);
  const [rightOpen, setRightOpen] = useState(true);
  const [openCh, setOpenCh] = useState<number>(ML_PREVIEW_OPEN_CHAPTER);
  // 섹션별 퀴즈 상태(로컬 기억) — 열림 여부·선택 인덱스
  const [quizOpen, setQuizOpen] = useState<Partial<Record<MLSectionId, boolean>>>({});
  const [quizPick, setQuizPick] = useState<Partial<Record<MLSectionId, number>>>({});

  // 우측 레일 계정 영역 — 하이드레이션 안전하게 클라이언트에서만 판정
  const [user, setUser] = useState<StoredUser | null>(null);
  useEffect(() => {
    const sync = () => setUser(getStoredUser());
    sync();
    window.addEventListener(AUTH_EVENT, sync);
    return () => window.removeEventListener(AUTH_EVENT, sync);
  }, []);

  const S = ML_PREVIEW_SECTIONS[sec];
  const idx = ML_PREVIEW_ORDER.indexOf(sec);
  const prevId = idx > 0 ? ML_PREVIEW_ORDER[idx - 1] : null;
  const nextId = idx < ML_PREVIEW_ORDER.length - 1 ? ML_PREVIEW_ORDER[idx + 1] : null;

  const pick = quizPick[sec];
  const answered = typeof pick === "number";
  const correct = answered && Boolean(S.quiz.chips[pick].ok);

  return (
    <div className="grid min-h-screen grid-cols-[auto_minmax(0,1fr)_auto] items-start bg-canvas">
      {/* ══ 좌: 코스 패널 ══ */}
      {leftOpen ? (
        <aside className="sticky top-0 flex h-screen w-[272px] flex-col overflow-y-auto border-r border-hairline bg-surface-muted">
          <div className="px-3 pt-3.5">
            <div className="flex items-center gap-1.5">
              <div className="flex flex-1 items-center gap-2 rounded-[4px] border border-border-input bg-canvas px-3 py-2">
                <span className="flex-1 text-[13.5px] font-semibold text-ink">머신러닝</span>
                <span className="text-[11px] text-faint">⌄</span>
              </div>
              <button
                type="button"
                onClick={() => setLeftOpen(false)}
                title="목차 접기"
                className="shrink-0 cursor-pointer px-1 py-1.5 text-[12px] text-muted"
              >
                ◀
              </button>
            </div>
            <div className="mx-1 mt-3 flex items-center gap-1.5">
              <span className="inline-block rounded-[3px] bg-tag-gray-bg px-[7px] py-0.5 text-[11px] font-medium leading-[1.2] text-tag-gray-text">
                미리보기 과목
              </span>
              <span className="text-[11.5px] text-muted">챕터 5만 공개 · 진도 집계 전</span>
            </div>
          </div>

          <div className="flex-1 px-2 pb-4 pt-3">
            {ML_PREVIEW_TOC.map((tc, i) => {
              const hasSubs = Boolean(tc.subs?.length);
              const open = hasSubs && openCh === i;
              return (
                <div key={tc.title}>
                  <button
                    type="button"
                    onClick={() => hasSubs && setOpenCh(open ? -1 : i)}
                    className={`flex w-full items-center gap-1.5 rounded-[3px] px-2 py-[7px] text-[13px] font-semibold ${
                      hasSubs ? "cursor-pointer text-ink" : "cursor-default text-secondary"
                    }`}
                  >
                    <span
                      className={`w-3 shrink-0 text-[10px] leading-none transition-transform ${
                        hasSubs ? "text-muted" : "text-faint"
                      }`}
                      style={{ transform: open ? "rotate(90deg)" : "rotate(0deg)" }}
                    >
                      ▸
                    </span>
                    <span className="min-w-0 flex-1 text-left">{tc.title}</span>
                  </button>
                  {open && (
                    <div className="flex flex-col gap-px pb-1.5 pt-0.5">
                      {(tc.subs ?? []).map((sb, j) => {
                        const enabled = Boolean(sb.id);
                        const isCurrent = sb.id === sec;
                        return (
                          <button
                            key={sb.title}
                            type="button"
                            onClick={() => sb.id && setSec(sb.id)}
                            className={`flex w-full items-center gap-2 rounded-[3px] py-1.5 pl-[26px] pr-2 text-left ${
                              isCurrent
                                ? "bg-hairline font-semibold text-ink"
                                : enabled
                                  ? "cursor-pointer text-secondary hover:bg-hairline/60"
                                  : "cursor-default text-faint"
                            }`}
                          >
                            <span className="min-w-0 flex-1 text-[13px] leading-[1.45]">
                              {j + 1}. {sb.title}
                            </span>
                            <span
                              className={`inline-block h-[7px] w-[7px] shrink-0 rounded-full ${
                                isCurrent ? "bg-primary" : enabled ? "bg-muted" : "bg-hairline"
                              }`}
                            />
                          </button>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          <div className="sticky bottom-0 flex gap-3.5 border-t border-hairline bg-surface-muted px-4 py-3">
            <Link href="/curriculum" className="text-[12.5px] font-semibold text-secondary transition-colors hover:text-ink">
              커리큘럼 전체 보기 →
            </Link>
            <Link href={MATH_FIRST_LESSON} className="text-[12.5px] text-muted transition-colors hover:text-ink">
              수학 과목으로
            </Link>
          </div>
        </aside>
      ) : (
        <aside className="sticky top-0 flex h-screen w-10 flex-col items-center gap-2.5 border-r border-hairline bg-surface-muted py-3">
          <button
            type="button"
            onClick={() => setLeftOpen(true)}
            title="목차 펴기"
            className="cursor-pointer p-1 text-[12px] text-muted"
          >
            ▶
          </button>
          <span className="text-[11px] font-semibold text-faint" style={{ writingMode: "vertical-rl" }}>
            목차
          </span>
        </aside>
      )}

      {/* ══ 중앙: 학습 본문 ══ */}
      <main className="min-w-0">
        {/* sticky 브레드크럼 바 */}
        <div className="sticky top-0 z-40 flex items-center gap-2.5 border-b border-hairline bg-canvas/95 px-7 py-3">
          <div className="flex min-w-0 items-center gap-2 overflow-hidden whitespace-nowrap text-[13px] text-muted">
            <Link href="/curriculum" className="text-muted transition-colors hover:text-ink">
              머신러닝
            </Link>
            <span className="text-faint">/</span>
            <Link href="/curriculum" className="text-muted transition-colors hover:text-ink">
              챕터 5 · XGBoost·LightGBM
            </Link>
            <span className="text-faint">/</span>
            <span className="font-medium text-ink">{S.crumb}</span>
          </div>
          <div className="ml-auto flex shrink-0 items-center gap-2">
            <span className="inline-block rounded-[3px] bg-tag-yellow-bg px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-tag-yellow-text">
              미리보기 · 검수 전
            </span>
            <span className="text-[13px] text-muted">{S.pos}</span>
          </div>
        </div>

        {/* 타이틀 */}
        <div className="border-b border-hairline px-8 pb-[22px] pt-7">
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="m-0 text-[27px] font-bold leading-[1.25] tracking-[-0.25px] text-ink">{S.title}</h1>
            <span className="inline-block rounded-[3px] bg-tag-blue-bg px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-tag-blue-text">
              ML · L2
            </span>
          </div>
          <p className="m-0 mt-2 max-w-[760px] text-[14.5px] leading-[1.55] text-secondary">{S.oneLiner}</p>
        </div>

        {/* 2열: 개념 | 실습 */}
        <div className="grid grid-cols-[minmax(0,1fr)_minmax(0,1.06fr)]">
          {/* 개념 열 — Easy/Master 토글 없음(이중 깊이 폐지) */}
          <section className="min-w-0 border-r border-hairline px-[30px] pb-10 pt-6">
            <div className="mb-5 flex items-center gap-2.5">
              <h2 className="m-0 text-[16px] font-bold text-ink">개념</h2>
            </div>

            {S.blocks.map((cb) => (
              <div key={cb.h}>
                <h3 className="m-0 mb-2.5 text-[16.5px] font-bold tracking-[-0.1px] text-ink">{cb.h}</h3>
                <p className="m-0 mb-[18px] text-[14.5px] leading-[1.7] text-ink">{cb.body}</p>
                {cb.note && (
                  <div className="mb-[18px] rounded-md border border-hairline bg-surface-muted px-4 py-3">
                    <p className="m-0 text-[13.5px] leading-[1.6] text-ink">
                      <span className="font-bold text-emphasis">함께 보기</span> — {cb.note}
                    </p>
                  </div>
                )}
              </div>
            ))}

            {/* 수식 카드 — 상시 노출(기존 master 전용 조건 제거) */}
            {S.formula && (
              <div className="mb-[22px] mt-1 rounded-card border border-hairline px-[22px] py-5">
                <div className="text-center text-[16.5px] tracking-[0.2px] text-ink" style={{ fontFamily: FORMULA_FONT }}>
                  {S.formula.main}
                </div>
                <p className="mb-3 mt-2.5 text-center text-[13px] font-medium text-ink">{S.formula.sub}</p>
                <div className="flex flex-col gap-[7px] border-t border-hairline pt-3">
                  {S.formula.rows.map((fr) => (
                    <div key={fr.name} className="flex items-baseline gap-3">
                      <span className="min-w-[74px] shrink-0 text-[13px] text-ink" style={{ fontFamily: FORMULA_FONT }}>
                        {fr.name}
                      </span>
                      <span className="text-[12.5px] leading-[1.5] text-secondary">{fr.desc}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <h3 className="m-0 mb-1 text-[16.5px] font-bold tracking-[-0.1px] text-ink">핵심 파라미터</h3>
            <div className="mt-2.5 border-t border-hairline">
              {S.params.map((pr) => (
                <div key={pr.name} className="flex items-baseline gap-3.5 border-b border-hairline px-0.5 py-[9px]">
                  <span className="shrink-0 rounded-[3px] border border-hairline bg-surface-muted px-1.5 py-px font-mono text-[12px] text-ink">
                    {pr.name}
                  </span>
                  <span className="text-[13px] leading-[1.55] text-secondary">{pr.desc}</span>
                </div>
              ))}
            </div>

            <div className="mt-[22px] rounded-md border border-hairline bg-surface-muted px-[18px] py-[13px]">
              <p className="m-0 text-[14px] leading-[1.6] text-ink">
                <span className="font-bold text-emphasis">한 줄 정리</span> — {S.summary}
              </p>
            </div>
          </section>

          {/* 실습 열 */}
          <section className="min-w-0 bg-canvas px-7 pb-10 pt-6">
            <div className="mb-3 flex items-center gap-2.5">
              <h2 className="m-0 text-[16px] font-bold text-ink">실습 · 코드 학습</h2>
              <div className="ml-auto flex gap-1">
                {FRAMEWORKS.map((label, i) => {
                  const active = i === S.fwActive;
                  return (
                    <span
                      key={label}
                      className={`inline-block rounded-[3px] border px-2.5 py-[5px] text-[11.5px] leading-none ${
                        active
                          ? "border-primary bg-primary font-bold text-on-dark"
                          : "border-hairline bg-surface-muted font-medium text-muted"
                      }`}
                    >
                      {label}
                    </span>
                  );
                })}
              </div>
            </div>
            <p className="m-0 mb-4 text-[13px] leading-[1.6] text-secondary">
              완성된 코드를 셀 단위로 읽으며 흐름을 익히세요. 다 이해했다면 아래{" "}
              <strong className="text-tag-blue-text">문제 풀기</strong>로 직접 확인합니다.
            </p>

            <div className="flex flex-col gap-3.5">
              {S.cells.map((cl, ci) =>
                cl.kind === "md" ? (
                  <div key={ci} className="rounded-md border border-hairline bg-surface-muted px-5 py-4">
                    {cl.paras.map((pp) => (
                      <p key={pp} className="m-0 mb-2 text-[13.5px] leading-[1.65] text-ink last:mb-0">
                        {pp}
                      </p>
                    ))}
                  </div>
                ) : (
                  <div key={ci}>
                    <p className="m-0 mb-1.5 text-[12.5px] leading-[1.5] text-secondary">
                      <span className="font-mono text-[11px] text-tag-blue-text">In [{cl.n}]</span> · {cl.cap}
                    </p>
                    <div className="overflow-hidden rounded-[4px] border border-hairline">
                      <pre className="m-0 overflow-x-auto bg-surface-muted px-4 py-[13px] font-mono text-[12.5px] leading-[1.7] text-ink">
                        {cl.code}
                      </pre>
                      {cl.out && (
                        <div className="border-t border-hairline bg-canvas">
                          <p className="m-0 px-4 pt-[7px] text-[10px] font-semibold uppercase tracking-[1px] text-muted">
                            출력
                          </p>
                          <pre className="m-0 overflow-x-auto px-4 pb-3 pt-1 font-mono text-[12.5px] leading-[1.65] text-ink">
                            {cl.out}
                          </pre>
                        </div>
                      )}
                    </div>
                  </div>
                )
              )}
            </div>

            {/* 문제 풀기 — 빈칸 퀴즈 */}
            <div className="mt-5 border-t border-hairline pt-[18px]">
              {!quizOpen[sec] ? (
                <div className="flex items-center gap-3">
                  <button
                    type="button"
                    onClick={() => setQuizOpen((s) => ({ ...s, [sec]: true }))}
                    className="cursor-pointer rounded-[3px] bg-primary px-[18px] py-[11px] text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
                  >
                    문제 풀기
                  </button>
                  <span className="text-[13px] text-muted">빈칸 채우기 1문항 — 이 목차의 핵심 파라미터</span>
                </div>
              ) : (
                <div className="overflow-hidden rounded-card border border-hairline">
                  <div className="flex items-center gap-2 border-b border-hairline bg-surface-muted px-4 py-[11px]">
                    <span className="text-[14px] font-bold text-ink">문제 풀기 — 빈칸 채우기</span>
                    {correct && (
                      <span className="inline-block rounded-[3px] bg-tag-green-bg px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-tag-green-text">
                        완료
                      </span>
                    )}
                  </div>
                  <div className="p-4">
                    <p className="m-0 mb-3 text-[14px] leading-[1.65] text-ink">{S.quiz.intro}</p>
                    <div className="flex flex-wrap items-baseline rounded-[4px] border border-hairline bg-surface-muted px-4 py-[13px] font-mono text-[12.5px] leading-[1.7] text-ink">
                      <span>{S.quiz.before}</span>
                      <span
                        className={`border-b-2 px-0.5 font-bold ${
                          answered
                            ? correct
                              ? "border-success text-success"
                              : "border-err text-err"
                            : "border-muted text-muted"
                        }`}
                      >
                        {answered ? S.quiz.chips[pick].label : "____"}
                      </span>
                      <span>{S.quiz.after}</span>
                    </div>
                    <div className="mt-3 flex flex-wrap gap-2">
                      {S.quiz.chips.map((qc, i) => {
                        const isPicked = pick === i;
                        return (
                          <button
                            key={qc.label}
                            type="button"
                            onClick={() => setQuizPick((s) => ({ ...s, [sec]: i }))}
                            className={`cursor-pointer rounded-[3px] px-3.5 py-[9px] font-mono text-[12.5px] leading-none text-ink ${
                              isPicked
                                ? qc.ok
                                  ? "border-[1.5px] border-success bg-tag-green-bg"
                                  : "border-[1.5px] border-err bg-tag-red-bg"
                                : "border border-border-input bg-canvas hover:bg-surface-muted"
                            }`}
                          >
                            {qc.label}
                          </button>
                        );
                      })}
                    </div>
                    {answered && (
                      <div className="mt-3 rounded-md border border-hairline bg-surface-muted px-[15px] py-[11px]">
                        <p className="m-0 text-[13.5px] leading-[1.6] text-ink">
                          <span className={`font-bold ${correct ? "text-success" : "text-err"}`}>
                            {correct ? "정답입니다" : "다시 생각해 보세요"}
                          </span>{" "}
                          — {S.quiz.chips[pick].why}
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          </section>
        </div>

        {/* 하단 내비게이션 */}
        <nav className="flex items-center gap-3 border-t border-hairline px-8 pb-7 pt-[18px]">
          {prevId ? (
            <button
              type="button"
              onClick={() => setSec(prevId)}
              className="cursor-pointer rounded-[4px] border border-border-input bg-canvas px-4 py-2.5 text-[14px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
            >
              ← {shortTitle(ML_PREVIEW_SECTIONS[prevId].title)}
            </button>
          ) : (
            <span className="text-[13px] text-faint">← {ML_PREVIEW_PREV_FALLBACK} (준비 중)</span>
          )}
          <span className="ml-auto text-[13px] text-muted">{S.pos}</span>
          {nextId ? (
            <button
              type="button"
              onClick={() => setSec(nextId)}
              className="cursor-pointer rounded-[3px] bg-primary px-4 py-[11px] text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
            >
              완료하고 다음: {shortTitle(ML_PREVIEW_SECTIONS[nextId].title)} →
            </button>
          ) : (
            <span className="text-[13px] text-faint">다음: {ML_PREVIEW_NEXT_FALLBACK} (준비 중) →</span>
          )}
        </nav>
      </main>

      {/* ══ 우: 글로벌 레일 ══ */}
      {rightOpen ? (
        <aside className="sticky top-0 flex h-screen w-[232px] flex-col border-l border-hairline bg-canvas px-3 pb-4 pt-3.5">
          <div className="flex items-center gap-0.5">
            <button
              type="button"
              onClick={() => setRightOpen(false)}
              title="레일 접기"
              className="shrink-0 cursor-pointer px-1 py-1.5 text-[12px] text-muted"
            >
              ▶
            </button>
            <Link href="/" className="flex items-center gap-2 px-1 py-1.5">
              <Image
                src={BRAND.icon}
                alt="SsenbAI"
                width={26}
                height={26}
                className="h-[26px] w-[26px] rounded-[5px] object-contain"
              />
              <span className="text-[15px] font-bold tracking-[-0.3px] text-ink">SsenbAI</span>
            </Link>
          </div>
          <div className="mt-3.5 flex flex-col gap-0.5">
            <Link href="/" className="block rounded-[3px] px-2.5 py-2 text-[13.5px] text-ink hover:bg-surface-muted">
              홈
            </Link>
            <Link href="/curriculum" className="block rounded-[3px] px-2.5 py-2 text-[13.5px] text-ink hover:bg-surface-muted">
              커리큘럼
            </Link>
            <span className="block rounded-[3px] bg-surface-muted px-2.5 py-2 text-[13.5px] font-semibold text-ink">
              학습하기
            </span>
            <Link href="/news" className="block rounded-[3px] px-2.5 py-2 text-[13.5px] text-ink hover:bg-surface-muted">
              Tech 뉴스
            </Link>
            {/* 가격은 MVP에서 생략(lib/mvp-scope.ts) — 라우트가 홈으로 리다이렉트된다. */}
            {MVP_PRICING_ENABLED && (
              <Link href="/pricing" className="block rounded-[3px] px-2.5 py-2 text-[13.5px] text-ink hover:bg-surface-muted">
                가격
              </Link>
            )}
          </div>
          <div className="mt-auto border-t border-hairline pt-3">
            {user ? (
              <>
                <div className="flex items-center gap-2 px-2.5 pb-2.5">
                  <span className="inline-flex h-[26px] w-[26px] shrink-0 items-center justify-center rounded-full bg-tag-blue-bg text-[12px] font-bold text-tag-blue-text">
                    {user.name.slice(0, 1)}
                  </span>
                  <span className="min-w-0">
                    <span className="block text-[12.5px] font-semibold leading-[1.3] text-ink">{user.name}</span>
                    <span className="block overflow-hidden text-ellipsis whitespace-nowrap text-[11px] leading-[1.3] text-muted">
                      {user.email}
                    </span>
                  </span>
                </div>
                <Link
                  href="/me"
                  className="block rounded-[3px] px-2.5 py-[7px] text-[13px] text-secondary hover:bg-surface-muted hover:text-ink"
                >
                  계정 설정
                </Link>
                <button
                  type="button"
                  onClick={() => void logout()}
                  className="block w-full cursor-pointer rounded-[3px] px-2.5 py-[7px] text-left text-[13px] text-secondary hover:bg-surface-muted hover:text-ink"
                >
                  로그아웃
                </button>
              </>
            ) : (
              <>
                <Link
                  href="/login"
                  className="block rounded-[3px] px-2.5 py-[7px] text-[13px] text-secondary hover:bg-surface-muted hover:text-ink"
                >
                  로그인
                </Link>
                <Link
                  href="/signup"
                  className="block rounded-[3px] px-2.5 py-[7px] text-[13px] text-secondary hover:bg-surface-muted hover:text-ink"
                >
                  회원가입
                </Link>
              </>
            )}
          </div>
        </aside>
      ) : (
        <aside className="sticky top-0 flex h-screen w-10 flex-col items-center gap-2.5 border-l border-hairline bg-canvas py-3">
          <button
            type="button"
            onClick={() => setRightOpen(true)}
            title="레일 펴기"
            className="cursor-pointer p-1 text-[12px] text-muted"
          >
            ◀
          </button>
          <Image
            src={BRAND.icon}
            alt=""
            width={22}
            height={22}
            className="h-[22px] w-[22px] rounded-[4px] object-contain"
          />
        </aside>
      )}
    </div>
  );
}
