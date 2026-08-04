"use client";

/**
 * 홈 5:5 좌측 — 진단 결과 카드 (사용자 확정 2026-08-05).
 *
 * 두 얼굴을 가진다.
 *  - 기본(비로그인 또는 진단 이력 없음): 시안 수치 그대로의 **예시**. 상단에
 *    [아래 내용은 진단결과 예시입니다]를 눈에 띄게 붙인다 — 이 숫자를 자기
 *    점수로 오해한 채 커리큘럼을 고르면 진단의 의미가 사라진다.
 *  - 로그인 + 진단 이력 있음: 자신의 최근 진단 결과.
 *
 * 서버에 "내 최신 결과" 단일 엔드포인트는 없다. 이미 있는 두 계약을 조합한다 —
 * GET /me/diagnoses(최신순)로 session_id를 얻고 그 세션의 result를 읽는다.
 * 새 엔드포인트를 만들지 않은 이유는 계약 표면을 늘리지 않기 위해서다.
 *
 * 홈은 서버 컴포넌트(HomeV2)라 이 카드만 클라이언트로 떼어 냈다.
 */

import { useEffect, useState } from "react";
import Link from "next/link";
import { getDiagnosisResult, getMyDiagnoses } from "@/lib/api";
import type { DiagnosisResult } from "@/lib/types";

/* ---- 예시 데이터 (시안 수치·문안 그대로) ---- */

const AREA_ROWS: { label: string; pct: number; weak: boolean }[] = [
  { label: "수학-모델 연결", pct: 55, weak: false },
  { label: "코드 읽기", pct: 60, weak: false },
  { label: "프롬프트 판단", pct: 40, weak: false },
  { label: "데이터·평가 판단", pct: 35, weak: true },
  { label: "실무 파이프라인", pct: 30, weak: true },
  { label: "AI 코드 검증", pct: 28, weak: true },
];

const GAP_CHIPS: { label: string; cls: string }[] = [
  { label: "data leakage", cls: "bg-tag-red-bg text-tag-red-text" },
  { label: "softmax dim", cls: "bg-tag-orange-bg text-tag-orange-text" },
  { label: "불균형 지표", cls: "bg-tag-yellow-bg text-tag-yellow-text" },
  { label: "model.eval()", cls: "bg-tag-red-bg text-tag-red-text" },
  { label: "드리프트 모니터링", cls: "bg-tag-green-bg text-tag-green-text" },
];

const QA_ROWS: { ok: boolean; q: string; note: string }[] = [
  { ok: false, q: "Q3 · GPT 전처리 코드의 위험 찾기", note: "leakage 놓침" },
  { ok: false, q: "Q7 · 평가 점수가 매번 달라지는 원인", note: "model.eval()" },
  { ok: true, q: "Q1 · 행렬 X @ W의 출력 shape 계산", note: "통과" },
];

/** 서버가 약점으로 세는 기준과 같은 선(§8.7.3 weaknesses = pct < 70)을 쓴다. */
const WEAK_PCT = 70;

/** 빈틈 칩 색 — 낮을수록 붉게. 예시 칩의 색 분포를 실제 점수에 옮긴 것. */
function gapChipCls(pct: number): string {
  if (pct < 35) return "bg-tag-red-bg text-tag-red-text";
  if (pct < 50) return "bg-tag-orange-bg text-tag-orange-text";
  return "bg-tag-yellow-bg text-tag-yellow-text";
}

/** 마크다운 지문을 한 줄 요약으로 — 카드 행은 한 줄만 보여 준다. */
function plain(md: string): string {
  return md.replace(/[`*_$\\]/g, "").replace(/\s+/g, " ").trim();
}

type View = {
  /** 예시 카드인가 — true면 상단 경고 배지를 단다. */
  example: boolean;
  readinessPct: number;
  stageLabel: string;
  areas: { label: string; pct: number; weak: boolean }[];
  chips: { label: string; cls: string }[];
  rows: { ok: boolean; q: string; note: string }[];
  start: { label: string; href: string | null } | null;
  footNote: string;
  cta: { label: string; href: string };
};

const EXAMPLE_VIEW: View = {
  example: true,
  readinessPct: 42,
  stageLabel: "기초 연결 단계",
  areas: AREA_ROWS,
  chips: GAP_CHIPS,
  rows: QA_ROWS,
  start: { label: "수학 챕터 2 · 행렬곱과 전치", href: null },
  footNote: "결과를 저장하면 챕터를 마칠 때마다 준비도가 갱신됩니다.",
  cta: { label: "실력 진단해보기 →", href: "/diagnosis" },
};

function toView(r: DiagnosisResult): View {
  return {
    example: false,
    readinessPct: r.readiness_pct,
    stageLabel: r.scope_label,
    areas: r.areas.map((a) => ({ label: a.label, pct: a.pct, weak: a.pct < WEAK_PCT })),
    chips: r.weaknesses.slice(0, 5).map((w) => ({
      label: w.label,
      cls: gapChipCls(w.pct),
    })),
    // 오답을 먼저 보여 준다 — 카드가 좁아 3줄뿐이라 정답부터 채우면 배울 게 사라진다.
    rows: [...r.review]
      .sort((a, b) => Number(a.correct) - Number(b.correct))
      .slice(0, 3)
      .map((it) => ({
        ok: it.correct,
        q: plain(it.stem_md),
        note: it.correct ? "통과" : "다시 보기",
      })),
    start: r.recommended_start
      ? {
          label: r.recommended_start.title,
          href: `/lessons/${r.recommended_start.lesson_id}`,
        }
      : null,
    footNote: `${r.scope_label} · ${r.item_count}문항 기준입니다.`,
    cta: { label: "진단 다시 하기 →", href: "/diagnosis" },
  };
}

export function DiagnosisCard() {
  const [view, setView] = useState<View>(EXAMPLE_VIEW);

  useEffect(() => {
    let alive = true;
    void (async () => {
      try {
        const history = await getMyDiagnoses();
        const latest = history[0];
        if (!latest) return; // 미로그인·이력 없음 → 예시 유지
        const result = await getDiagnosisResult(latest.session_id);
        if (alive) setView(toView(result));
      } catch {
        /* 홈은 진단 없이도 완결돼야 한다 — 실패는 예시로 남긴다 */
      }
    })();
    return () => {
      alive = false;
    };
  }, []);

  return (
    <div className="flex flex-col rounded-[8px] border border-hairline bg-canvas px-[26px] py-[30px]">
      <div className="flex flex-wrap items-center gap-1.5">
        <span className="inline-block rounded-[3px] bg-tag-blue-bg px-2 py-[3px] text-[12px] font-medium leading-[1.2] text-tag-blue-text">
          어디서 시작할지 막막하다면?
        </span>
        {/* 같은 크기 박스로 나란히 — 예시임을 제목보다 먼저 읽게 한다. */}
        {view.example && (
          <span className="inline-block rounded-[3px] bg-tag-yellow-bg px-2 py-[3px] text-[12px] font-medium leading-[1.2] text-tag-yellow-text">
            아래 내용은 진단결과 예시입니다
          </span>
        )}
      </div>
      <h2 className="my-3.5 text-[22px] font-bold tracking-[-0.15px] text-ink">
        {view.example ? "내 실력, 무료로 진단하고 빈틈 찾기" : "내 진단 결과"}
      </h2>

      <div className="rounded-[6px] border border-hairline px-4 py-3.5">
        <div className="flex items-baseline gap-2.5">
          <span className="text-[30px] font-bold leading-none tracking-[-0.65px] text-ink">
            {view.readinessPct}%
          </span>
          <span className="text-[12.5px] font-semibold text-ink">AI 엔지니어 준비도</span>
          <span className="ml-auto inline-block rounded-[3px] bg-tag-yellow-bg px-[7px] py-0.5 text-[11px] font-medium leading-[1.2] text-tag-yellow-text">
            {view.stageLabel}
          </span>
        </div>
        <span className="mb-3 mt-[9px] block h-[5px] overflow-hidden rounded-[2px] bg-tag-gray-bg">
          <span className="block h-full bg-chip-green" style={{ width: `${view.readinessPct}%` }} />
        </span>

        {/* 6영역 미니 바 */}
        <div className="flex flex-col gap-[7px] border-t border-hairline pt-[11px]">
          {view.areas.map((r) => (
            <div key={r.label} className="flex items-center gap-2.5">
              <span className="w-[106px] shrink-0 text-[12px] text-ink">{r.label}</span>
              <span className="h-1 flex-1 overflow-hidden rounded-[2px] bg-tag-gray-bg">
                <span
                  className={`block h-full ${r.weak ? "bg-coral" : "bg-chip-green"}`}
                  style={{ width: `${r.pct}%` }}
                />
              </span>
              <span
                className={`w-[50px] shrink-0 text-right text-[11px] font-semibold ${
                  r.weak ? "text-err" : "text-secondary"
                }`}
              >
                {r.pct}%{r.weak ? " 취약" : ""}
              </span>
            </div>
          ))}
        </div>

        {/* 빈틈 칩 */}
        {view.chips.length > 0 && (
          <div className="mt-[11px] flex flex-wrap gap-1 border-t border-hairline pt-[11px]">
            {view.chips.map((c) => (
              <span
                key={c.label}
                className={`inline-block rounded-[3px] px-1.5 py-0.5 text-[11px] font-medium leading-[1.2] ${c.cls}`}
              >
                {c.label}
              </span>
            ))}
          </div>
        )}

        {/* 오답/정답 행 */}
        {view.rows.length > 0 && (
          <div className="mt-[11px] flex flex-col gap-[7px] border-t border-hairline pt-[11px]">
            {view.rows.map((r) => (
              <div key={r.q} className="flex items-center gap-2">
                <span
                  className={`inline-flex h-4 w-4 shrink-0 items-center justify-center rounded-[3px] text-[10px] font-bold ${
                    r.ok
                      ? "bg-tag-green-bg text-tag-green-text"
                      : "bg-tag-red-bg text-tag-red-text"
                  }`}
                >
                  {r.ok ? "✓" : "✗"}
                </span>
                <span className="min-w-0 flex-1 overflow-hidden text-ellipsis whitespace-nowrap text-[12px] text-ink">
                  {r.q}
                </span>
                <span className="shrink-0 text-[10.5px] text-muted">{r.note}</span>
              </div>
            ))}
          </div>
        )}

        {/* 추천 시작점 */}
        {view.start && (
          <div className="mt-[11px] flex items-center gap-2.5 rounded-[4px] border border-hairline bg-surface-muted px-3 py-[9px]">
            <span className="min-w-0 flex-1 text-[11.5px] leading-[1.45] text-ink">
              <strong>추천 시작점</strong> — {view.start.label}
            </span>
            {view.start.href ? (
              <Link
                href={view.start.href}
                className="shrink-0 rounded-[3px] bg-coral px-[9px] py-1.5 text-[10.5px] font-medium leading-none text-on-dark transition-colors hover:bg-coral-active"
              >
                학습 시작
              </Link>
            ) : (
              <span className="shrink-0 rounded-[3px] bg-coral px-[9px] py-1.5 text-[10.5px] font-medium leading-none text-on-dark">
                학습 시작
              </span>
            )}
          </div>
        )}
        <p className="mb-0 mt-2.5 text-[11px] leading-[1.5] text-muted">{view.footNote}</p>
      </div>

      <div className="mt-auto pt-6">
        <Link
          href={view.cta.href}
          className="block rounded-[4px] bg-coral py-[13px] text-center text-[15px] font-medium leading-none text-on-dark transition-colors hover:bg-coral-active"
        >
          {view.cta.label}
        </Link>
      </div>
    </div>
  );
}
