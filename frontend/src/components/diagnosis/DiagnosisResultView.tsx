"use client";

/**
 * 진단 결과 /diagnosis/result (F-DIAG-001 · F-DIAG-002).
 *
 * 자체 상단 바(미저장=노랑 배지 / 저장됨=그린 배지, 다시 진단하기, 코랄 결과 저장→/signup)
 * + 준비도 히어로(56px % + 밴드 칩 + 동적 요약) + 과목별 점수 + 잘한 부분/부족한 부분
 * + 영역별 준비도 6행 + 문항별 리뷰(오답=크림 해설 카드) + 추천 학습 로드맵
 * + 저장 게이트/Pro 2열 + 슬림 푸터.
 *
 * **열람 게이트(§8.7.4)**: 비로그인 세션은 서버가 오답 해설·정답·로드맵을 지우고
 * `locked_counts`만 보낸다 — 프론트는 그 개수만큼 모자이크 자리를 그리고 로그인으로
 * 유도한다. 즉 화면의 블러는 장식이고, 실제 차단은 서버가 한 것이다.
 * 세션 없으면 /diagnosis로 리다이렉트. 데이터는 GET …/result 계약 shape만 사용.
 */
import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { useRouter, useSearchParams } from "next/navigation";
import type {
  DiagnosisBlockReview,
  DiagnosisResult,
  DiagnosticItemType,
} from "@/lib/types";
import { ApiError, getDiagnosisResult, postEvent } from "@/lib/api";
import { BRAND } from "@/lib/assets";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { TypeChip } from "@/components/diagnosis/chips";
import { loadDiagSession, markDiagClaimed } from "@/components/diagnosis/session";
import { MVP_PRICING_ENABLED } from "@/lib/mvp-scope";

/** 결정론 준비도 밴드 — 0~39 기초 다지기 / 40~69 기초 연결 단계 / 70+ 실무 연결 단계 */
function band(pct: number): { label: string; bg: string; fg: string } {
  if (pct < 40) return { label: "기초 다지기", bg: "#FBE4E4", fg: "#E03E3E" };
  if (pct < 70) return { label: "기초 연결 단계", bg: "#FBF3DB", fg: "#DFAB01" };
  return { label: "실무 연결 단계", bg: "#DDEDEA", fg: "#0F7B6C" };
}

/** 추천 시작점 카드의 과목 표기(커리큘럼 프레젠테이션 — roadmap.ts와 동일 성격) */
const TRACK_LABELS: Record<string, string> = {
  math: "수학 for 인공지능",
  ml: "기계학습",
  nlp: "자연어처리",
  cv: "컴퓨터비전",
};

/**
 * 모자이크 자리 — 잠긴 내용이 "있다"는 사실만 형태로 보여 준다.
 * 서버가 본문을 이미 지웠으므로 여기 흐릿하게 깔리는 건 내용이 아니라 자리 표시다.
 */
function MosaicLines({ rows = 3 }: { rows?: number }) {
  const widths = ["96%", "88%", "72%", "91%", "65%"];
  return (
    <div aria-hidden className="select-none space-y-2 blur-[3px]">
      {Array.from({ length: rows }, (_, i) => (
        <span
          key={i}
          className="block h-[11px] rounded-[3px] bg-[#E3E2DF]"
          style={{ width: widths[i % widths.length] }}
        />
      ))}
    </div>
  );
}

/** 잠금 안내 + 로그인 유도 — 모자이크 위에 얹는 공통 오버레이 문구. */
function LockNotice({ label, href = "/login" }: { label: string; href?: string }) {
  return (
    <div className="mt-2.5 flex flex-wrap items-center gap-2 text-[12.5px]">
      <span className="inline-flex items-center gap-1 rounded-[3px] bg-[#EBECED] px-2 py-0.5 font-medium leading-[1.2] text-[#64645F]">
        🔒 로그인하면 열립니다
      </span>
      <span className="text-[#9B9A97]">{label}</span>
      <Link href={href} className="font-semibold text-[#0B6E99] hover:text-[#EB5757]">
        로그인하고 보기 →
      </Link>
    </div>
  );
}

/**
 * 블록 배치 문항의 리뷰 — 슬롯별로 "내가 놓은 블록 ↔ 정답 블록"을 나란히 본다.
 * 잠금이면 서버가 `answer`·`solution`을 지웠으므로 정오 표시까지만 남는다(§8.7.4).
 */
function BlockReview({ review }: { review: DiagnosisBlockReview }) {
  return (
    <div className="mb-2.5">
      <div className="mb-1.5 text-[13px] font-bold text-[#37352F]">빈칸별 채점</div>
      <div className="flex flex-col gap-1.5">
        {review.slots.map((s, i) => (
          <div key={s.slot_id} className="flex items-start gap-2 text-[12.5px] leading-[1.6]">
            <span
              className={`mt-px inline-flex h-[18px] w-[18px] shrink-0 items-center justify-center rounded-[3px] text-[11px] font-bold ${
                s.correct ? "bg-[#DDEDEA] text-[#0F7B6C]" : "bg-[#FBE4E4] text-[#E03E3E]"
              }`}
            >
              {i + 1}
            </span>
            <div className="min-w-0 flex-1">
              <code
                className={`block break-all font-mono ${
                  s.correct ? "text-[#0F7B6C]" : "text-[#E03E3E] line-through"
                }`}
              >
                {s.placed || "(비어 있음)"}
              </code>
              {!s.correct && s.answer && (
                <code className="mt-0.5 block break-all font-mono text-[#0F7B6C]">
                  → {s.answer}
                </code>
              )}
              {!s.correct && s.note && (
                <span className="mt-0.5 block text-[#787774]">{s.note}</span>
              )}
            </div>
          </div>
        ))}
      </div>
      {review.solution && (
        <details className="mt-2.5">
          <summary className="cursor-pointer text-[12.5px] font-semibold text-[#0B6E99]">
            정답 코드 전체 보기
          </summary>
          <pre className="mt-1.5 overflow-x-auto rounded-[4px] border border-[#E9E9E7] bg-white px-3.5 py-3 font-mono text-[12.5px] leading-[1.7]">
            {review.solution}
          </pre>
          {review.static_output && (
            <>
              <p className="mb-1 mt-2 text-[12px] font-bold text-[#9B9A97]">실행 결과</p>
              <pre className="overflow-x-auto rounded-[4px] border border-[#E9E9E7] bg-white px-3.5 py-3 font-mono text-[12.5px] leading-[1.7]">
                {review.static_output}
              </pre>
            </>
          )}
        </details>
      )}
    </div>
  );
}

function formatDate(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  return d.toLocaleDateString("ko-KR", { year: "numeric", month: "long", day: "numeric" });
}

export default function DiagnosisResultView() {
  const router = useRouter();
  /* 계정의 진단 기록에서 지난 결과를 다시 여는 경로(2026-08-06).
     예전에는 localStorage의 "마지막 세션" 하나만 볼 수 있어서, 기록에 남은 지난
     진단은 점수만 보이고 정작 **무엇을 틀렸는지**는 다시 볼 수 없었다.
     세션 소유자는 서버가 자기 세션을 그대로 내주므로 익명 토큰이 필요 없다. */
  const askedSession = useSearchParams()?.get("session") ?? null;
  const [result, setResult] = useState<DiagnosisResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const ref = loadDiagSession();
    const sessionId = askedSession ?? ref?.sessionId ?? null;
    if (!sessionId) {
      router.replace("/diagnosis");
      return;
    }
    // 남의 세션 토큰을 실어 보내지 않는다 — 지정 세션은 로그인 자격으로만 연다.
    const anonToken = askedSession && askedSession !== ref?.sessionId ? null : ref?.anonToken ?? null;
    let cancelled = false;
    getDiagnosisResult(sessionId, anonToken)
      .then((r) => {
        if (cancelled) return;
        if (r.claimed && ref && ref.status !== "claimed" && sessionId === ref.sessionId) {
          markDiagClaimed();
        }
        setResult(r);
      })
      .catch((err) => {
        if (cancelled) return;
        if (
          err instanceof ApiError &&
          (err.code === "SESSION_NOT_FOUND" || err.code === "SESSION_NOT_COMPLETED")
        ) {
          router.replace("/diagnosis");
          return;
        }
        setError(err instanceof Error ? err.message : "결과를 불러오지 못했습니다.");
      });
    return () => {
      cancelled = true;
    };
  }, [router, askedSession]);

  /** 서버 areas[].label — 리뷰 유형 칩도 이 라벨을 재사용(하드코딩 금지) */
  const areaLabel = useMemo(() => {
    const m = new Map<DiagnosticItemType, string>();
    result?.areas.forEach((a) => m.set(a.item_type, a.label));
    return m;
  }, [result]);

  /* ── 로딩·에러 상태 ─────────────────────────────────────────── */
  if (!result) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-white text-[#37352F]">
        {error ? (
          <div className="mx-6 max-w-[480px] rounded-[8px] border border-[#E9E9E7] bg-white px-8 py-9 text-center">
            <p className="m-0 mb-4 text-[15px] leading-[1.6] text-[#37352F]">{error}</p>
            <Link
              href="/diagnosis"
              className="inline-block rounded-[4px] bg-[#EB5757] px-[18px] py-[11px] text-[14px] font-medium leading-none text-white hover:bg-[#D64545] hover:text-white"
            >
              진단으로 돌아가기
            </Link>
          </div>
        ) : (
          <p className="m-0 text-[14px] text-[#9B9A97]">결과를 불러오는 중…</p>
        )}
      </div>
    );
  }

  const total = result.review.length;
  const correctCount = result.review.filter((r) => r.correct).length;
  const wrongCount = total - correctCount;
  const b = band(result.readiness_pct);
  const weakAreas = result.areas.filter((a) => a.total > 0 && a.pct < 50);
  const weakest = [...result.areas]
    .filter((a) => a.total > 0)
    .sort((a, z) => a.pct - z.pct)[0];
  const start = result.recommended_start;
  const startHref = start ? `/lessons/${start.lesson_id}` : "/curriculum";

  return (
    <div className="min-h-screen bg-white text-[#37352F]">
      {/* ── 결과 상단 바 ─────────────────────────────────────────── */}
      <div className="sticky top-0 z-50 border-b border-[#E9E9E7] bg-white">
        <div className="mx-auto flex max-w-[920px] items-center gap-3.5 px-6 py-3">
          <Link href="/" className="flex shrink-0 items-center gap-2">
            <Image
              src={BRAND.icon}
              alt="SsenbAI"
              width={26}
              height={26}
              priority
              className="h-[26px] w-[26px] rounded-[5px] object-contain"
            />
            <span className="text-[16px] font-bold tracking-[-0.3px]">SsenbAI</span>
          </Link>
          <span className="hidden text-[14px] font-semibold sm:inline">실력 진단 결과</span>
          {result.claimed ? (
            <span className="inline-block rounded-[3px] bg-[#DDEDEA] px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-[#0F7B6C]">
              저장됨
            </span>
          ) : (
            <span className="inline-block rounded-[3px] bg-[#FBF3DB] px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-[#DFAB01]">
              임시 결과 · 미저장
            </span>
          )}
          <div className="ml-auto flex items-center gap-3.5">
            {/* 재응시 자유(§8.7.2) — 매번 다른 문항이 뽑힌다 */}
            <Link
              href="/diagnosis"
              className="text-[13px] text-[#787774] hover:text-[#EB5757]"
            >
              다시 진단하기
            </Link>
            {result.claimed ? (
              <Link
                href="/me"
                className="text-[13px] font-semibold text-[#0B6E99] hover:text-[#EB5757]"
              >
                내 진단 기록
              </Link>
            ) : (
              <Link
                href="/signup"
                className="rounded-[4px] bg-[#EB5757] px-3.5 py-2 text-[13px] font-medium leading-none text-white transition-colors hover:bg-[#D64545] hover:text-white"
              >
                결과 저장
              </Link>
            )}
          </div>
        </div>
      </div>

      <div className="mx-auto max-w-[920px] px-6 pb-24 pt-12">
        {/* ── 준비도 히어로 ──────────────────────────────────────── */}
        <div>
          <span className="mb-2.5 block text-[12px] font-semibold uppercase tracking-[1px] text-[#9B9A97]">
            Diagnosis Result
          </span>
          <h1 className="m-0 mb-2 text-[30px] font-bold leading-[1.15] tracking-[-0.5px] sm:text-[36px]">
            진단 완료 — 지금 위치가 확인됐습니다
          </h1>
          <p className="m-0 mb-6 text-[14px] text-[#787774]">
            {result.scope_label} · {result.item_count}문항
          </p>

          <div className="rounded-[8px] border border-[#E9E9E7] px-6 py-7 sm:px-8">
            <div className="flex flex-wrap items-baseline gap-3.5">
              <span className="text-[56px] font-bold leading-none tracking-[-1.25px]">
                {result.readiness_pct}%
              </span>
              <span className="text-[16px] font-semibold">AI 엔지니어 준비도</span>
              <span
                className="inline-block rounded-[3px] px-2 py-0.5 text-[12px] font-medium leading-[1.2]"
                style={{ background: b.bg, color: b.fg }}
              >
                {b.label}
              </span>
              <span className="ml-auto text-[13px] text-[#9B9A97]">
                {total}문항 기준 요약 · {formatDate(result.completed_at)}
              </span>
            </div>
            <span className="my-4 mb-5 block h-2 overflow-hidden rounded-[2px] bg-[#EBECED]">
              <span
                className="block h-full bg-[#219653]"
                style={{ width: `${result.readiness_pct}%` }}
              />
            </span>
            <p className="m-0 text-[15px] leading-[1.65]">
              {total}문항 중 정답은 <strong>{correctCount}개</strong>입니다.{" "}
              {wrongCount > 0 ? (
                <>
                  특히{" "}
                  <strong>
                    {(weakAreas.length > 0 ? weakAreas : weakest ? [weakest] : [])
                      .map((a) => a.label)
                      .join(", ")}
                  </strong>{" "}
                  영역에서 {wrongCount}개의 빈틈이 드러났습니다 — 아래 문항별 리뷰에서
                  어디서, 왜 틀렸는지 확인하세요.
                </>
              ) : (
                <>모든 영역을 통과했습니다 — 커리큘럼에서 지금 실력을 유지하고 확장하세요.</>
              )}
            </p>
          </div>
        </div>

        {/* ── 과목별 점수 ────────────────────────────────────────── */}
        {result.subjects.length > 0 && (
          <div className="mt-4 rounded-[8px] border border-[#E9E9E7] px-6 py-6 sm:px-8">
            <h2 className="m-0 mb-[18px] text-[17px] font-semibold">과목별 점수</h2>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              {result.subjects.map((s) => {
                const weak = s.pct < 50;
                return (
                  <div key={s.subject} className="flex items-center gap-3">
                    <span className="w-[132px] shrink-0 text-[14px]">{s.label}</span>
                    <span className="h-1.5 flex-1 overflow-hidden rounded-[2px] bg-[#EBECED]">
                      <span
                        className="block h-full"
                        style={{ width: `${s.pct}%`, background: weak ? "#EB5757" : "#219653" }}
                      />
                    </span>
                    <span
                      className={`w-[62px] shrink-0 text-right text-[13px] font-semibold ${
                        weak ? "text-[#E03E3E]" : "text-[#37352F]"
                      }`}
                    >
                      {s.correct}/{s.total} · {s.pct}%
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* ── 잘한 부분 · 부족한 부분 ────────────────────────────── */}
        {(result.strengths.length > 0 || result.weaknesses.length > 0) && (
          <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="rounded-[8px] border border-[#E9E9E7] px-6 py-6">
              <h2 className="m-0 mb-1 text-[16px] font-semibold text-[#0F7B6C]">잘한 부분</h2>
              <p className="m-0 mb-3.5 text-[12.5px] text-[#9B9A97]">
                두 문항 이상 물어 70% 넘게 맞힌 장입니다
              </p>
              {result.strengths.length > 0 ? (
                <ul className="m-0 flex list-none flex-col gap-2 p-0">
                  {result.strengths.map((g) => (
                    <li key={g.key} className="flex items-baseline gap-2">
                      <span className="inline-block h-[6px] w-[6px] shrink-0 rounded-full bg-[#0F7B6C]" />
                      <span className="min-w-0 flex-1 text-[14px] leading-[1.5]">{g.label}</span>
                      <span className="shrink-0 text-[13px] font-semibold text-[#0F7B6C]">
                        {g.correct}/{g.total}
                      </span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="m-0 text-[13.5px] leading-[1.6] text-[#787774]">
                  아직 뚜렷한 강점 구간이 없습니다 — 아래 로드맵의 첫 장부터 쌓아 올리면
                  됩니다.
                </p>
              )}
            </div>
            <div className="rounded-[8px] border border-[#E9E9E7] px-6 py-6">
              <h2 className="m-0 mb-1 text-[16px] font-semibold text-[#E03E3E]">부족한 부분</h2>
              <p className="m-0 mb-3.5 text-[12.5px] text-[#9B9A97]">
                정답률이 낮은 순서입니다
              </p>
              {result.weaknesses.length > 0 ? (
                <ul className="m-0 flex list-none flex-col gap-2 p-0">
                  {result.weaknesses.map((g) => (
                    <li key={g.key} className="flex items-baseline gap-2">
                      <span className="inline-block h-[6px] w-[6px] shrink-0 rounded-full bg-[#EB5757]" />
                      <span className="min-w-0 flex-1 text-[14px] leading-[1.5]">{g.label}</span>
                      <span className="shrink-0 text-[13px] font-semibold text-[#E03E3E]">
                        {g.correct}/{g.total}
                      </span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="m-0 text-[13.5px] leading-[1.6] text-[#787774]">
                  약점으로 잡힌 구간이 없습니다 — 다음 과목이나 30문항 진단으로 범위를
                  넓혀 보세요.
                </p>
              )}
            </div>
          </div>
        )}

        {/* ── 영역별 준비도 ──────────────────────────────────────── */}
        <div className="mt-4 rounded-[8px] border border-[#E9E9E7] px-6 py-6 sm:px-8">
          <h2 className="m-0 mb-[18px] text-[17px] font-semibold">영역별 준비도</h2>
          <div className="flex flex-col gap-3">
            {result.areas.map((a) => {
              const weak = a.total > 0 && a.pct < 50;
              const untested = a.total === 0;
              return (
                <div key={a.item_type} className="flex items-center gap-3.5">
                  <span className="w-[150px] shrink-0 text-[14px]">{a.label}</span>
                  <span className="h-1.5 flex-1 overflow-hidden rounded-[2px] bg-[#EBECED]">
                    <span
                      className="block h-full"
                      style={{
                        width: `${untested ? 0 : a.pct}%`,
                        background: weak ? "#EB5757" : "#219653",
                      }}
                    />
                  </span>
                  <span
                    className={`w-10 shrink-0 text-right text-[13px] font-semibold ${
                      untested ? "text-[#C4C3C0]" : weak ? "text-[#E03E3E]" : "text-[#37352F]"
                    }`}
                  >
                    {untested ? "—" : `${a.pct}%`}
                  </span>
                  {weak ? (
                    <span className="inline-block w-[38px] shrink-0 rounded-[3px] bg-[#FBE4E4] py-0.5 text-center text-[11px] font-medium leading-[1.2] text-[#E03E3E]">
                      취약
                    </span>
                  ) : (
                    <span className="w-[38px] shrink-0" />
                  )}
                </div>
              );
            })}
          </div>
        </div>

        {/* ── 문항별 리뷰 ────────────────────────────────────────── */}
        <div className="mt-4 rounded-[8px] border border-[#E9E9E7]">
          <div className="flex flex-wrap items-baseline gap-2.5 px-6 pb-1.5 pt-[22px] sm:px-8">
            <h2 className="m-0 text-[17px] font-semibold">문항별 리뷰 — 어디서, 왜 틀렸나</h2>
            <span className="ml-auto text-[13px] text-[#9B9A97]">
              <strong className="text-[#0F7B6C]">정답 {correctCount}</strong> ·{" "}
              <strong className="text-[#E03E3E]">오답 {wrongCount}</strong>
            </span>
          </div>
          <div className="px-6 pb-2.5 sm:px-8">
            {result.review.map((r, i) => {
              const last = i === result.review.length - 1;
              const borderCls = last ? "" : "border-b border-[#E9E9E7]";
              if (r.correct) {
                // 맞힌 문항의 해설은 잠금 대상이 아니다(§8.7.4) — 접어서 바로 열어 본다.
                return (
                  <details key={r.item_id} className={`group py-[13px] ${borderCls}`}>
                    <summary className="flex cursor-pointer list-none items-center gap-3">
                      <span className="inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-[3px] bg-[#DDEDEA] text-[12px] font-bold text-[#0F7B6C]">
                        ✓
                      </span>
                      <span className="w-[26px] shrink-0 text-[13px] font-semibold text-[#C4C3C0]">
                        Q{i + 1}
                      </span>
                      <span className="min-w-0 flex-1 truncate text-[14px] leading-[1.5]">
                        {r.stem_md}
                      </span>
                      <span className="shrink-0 text-[12px] text-[#9B9A97] group-open:hidden">
                        해설 보기
                      </span>
                      <TypeChip itemType={r.item_type} label={areaLabel.get(r.item_type)} small />
                    </summary>
                    <div className="ml-0 mt-2.5 rounded-[6px] border border-[#E9E9E7] bg-white px-[18px] py-3.5 sm:ml-8">
                      {r.block_review ? (
                        <BlockReview review={r.block_review} />
                      ) : (
                        <div className="m-0 mb-2 text-[13.5px] leading-[1.6] text-[#0F7B6C]">
                          <span className="font-bold">고른 답(정답)</span> —{" "}
                          <span className="inline [&_.concept-prose]:inline [&_p]:inline">
                            <MarkdownKatex body={r.chosen_option.body_md} inheritSize />
                          </span>
                        </div>
                      )}
                      {r.explanation_md && (
                        <div className="m-0 text-[13.5px] leading-[1.6] text-[#787774]">
                          <span className="font-bold text-[#37352F]">해설</span> —{" "}
                          <span className="inline [&_.concept-prose]:inline [&_p]:inline">
                            <MarkdownKatex body={r.explanation_md} inheritSize />
                          </span>
                        </div>
                      )}
                    </div>
                  </details>
                );
              }
              return (
                <div key={r.item_id} className={`py-[13px] pb-4 ${borderCls}`}>
                  <div className="flex items-center gap-3">
                    <span className="inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-[3px] bg-[#FBE4E4] text-[12px] font-bold text-[#E03E3E]">
                      ✗
                    </span>
                    <span className="w-[26px] shrink-0 text-[13px] font-semibold text-[#C4C3C0]">
                      Q{i + 1}
                    </span>
                    <span className="min-w-0 flex-1 truncate text-[14px] font-semibold leading-[1.5]">
                      {r.stem_md}
                    </span>
                    <TypeChip itemType={r.item_type} label={areaLabel.get(r.item_type)} small />
                  </div>
                  <div className="ml-0 mt-2.5 rounded-[6px] border border-[#E9E9E7] bg-[#F7F6F3] px-[18px] py-3.5 sm:ml-8">
                    {r.block_review ? (
                      <BlockReview review={r.block_review} />
                    ) : (
                      <div className="m-0 mb-2 text-[13.5px] leading-[1.6] text-[#787774]">
                        <span className="font-bold text-[#E03E3E]">내가 고른 답</span> —{" "}
                        <span className="inline [&_.concept-prose]:inline [&_p]:inline">
                          <MarkdownKatex body={r.chosen_option.body_md} inheritSize />
                        </span>
                      </div>
                    )}
                    {/* 잠금이면 서버가 해설·정답을 이미 지웠다 — 자리만 모자이크로 남긴다 */}
                    {r.chosen_option.explanation_md === undefined ? (
                      <div className="mb-2.5">
                        <div className="mb-1.5 text-[13.5px] font-bold text-[#37352F]">
                          왜 틀렸나 · 정답과 근거
                        </div>
                        <MosaicLines rows={3} />
                        <LockNotice label="이 문항의 오답 이유와 정답 해설" />
                      </div>
                    ) : (
                      <>
                        {/* 블록 배치는 "고른 보기"가 없어 이 해설이 비어 있다 — 빈 줄을 만들지 않는다 */}
                        {r.chosen_option.explanation_md && (
                          <div className="m-0 mb-2 text-[13.5px] leading-[1.6] text-[#37352F]">
                            <span className="font-bold">왜 틀렸나</span> —{" "}
                            <span className="inline [&_.concept-prose]:inline [&_p]:inline">
                              <MarkdownKatex body={r.chosen_option.explanation_md} inheritSize />
                            </span>
                          </div>
                        )}
                        {r.correct_option && (
                          <div className="m-0 mb-2 text-[13.5px] leading-[1.6] text-[#0F7B6C]">
                            <span className="font-bold">정답</span> —{" "}
                            <span className="inline [&_.concept-prose]:inline [&_p]:inline">
                              <MarkdownKatex body={r.correct_option.body_md} inheritSize />
                            </span>
                          </div>
                        )}
                        {r.explanation_md && (
                          <div className="m-0 mb-2.5 text-[13.5px] leading-[1.6] text-[#787774]">
                            <span className="font-bold text-[#37352F]">해설</span> —{" "}
                            <span className="inline [&_.concept-prose]:inline [&_p]:inline">
                              <MarkdownKatex body={r.explanation_md} inheritSize />
                            </span>
                          </div>
                        )}
                      </>
                    )}
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-[12px] font-semibold text-[#9B9A97]">빈틈</span>
                      {r.gap_tag && (
                        <TypeChip itemType={r.item_type} label={r.gap_tag} small />
                      )}
                      <Link
                        href={
                          r.recommended_lesson
                            ? `/lessons/${r.recommended_lesson.lesson_id}`
                            : "/curriculum"
                        }
                        className="ml-auto text-[12.5px] font-semibold text-[#0B6E99] hover:text-[#EB5757]"
                      >
                        메우기 →{" "}
                        {r.recommended_lesson
                          ? r.recommended_lesson.title
                          : "커리큘럼에서 보기"}
                      </Link>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* ── 추천 학습 로드맵 (잠금 대상 — §8.7.4) ─────────────── */}
        <div className="mt-4 rounded-[8px] border-[1.5px] border-[#EB5757] bg-[#F7F6F3] px-6 py-[26px] sm:px-8">
          <span className="mb-2 block text-[12px] font-semibold uppercase tracking-[1px] text-[#9B9A97]">
            추천 학습 로드맵
          </span>

          {result.locked ? (
            <>
              <h2 className="m-0 mb-2.5 text-[20px] font-bold tracking-[-0.15px] sm:text-[22px]">
                오답을 메우는 {result.locked_counts.roadmap_steps}단계 경로가 준비됐습니다
              </h2>
              <p className="m-0 mb-4 max-w-[560px] text-[14.5px] leading-[1.6] text-[#787774]">
                {wrongCount > 0 && weakest ? (
                  <>
                    가장 낮은 영역은{" "}
                    <strong className="text-[#37352F]">
                      {weakest.label}({weakest.pct}%)
                    </strong>
                    입니다. 어떤 장부터 어떤 순서로 메울지는 로그인하면 바로 열립니다.
                  </>
                ) : (
                  <>로드맵은 로그인하면 열립니다.</>
                )}
              </p>
              <div className="rounded-[6px] border border-[#E9E9E7] bg-white px-[18px] py-4">
                {Array.from(
                  { length: Math.max(1, result.locked_counts.roadmap_steps) },
                  (_, i) => (
                    <div key={i} className="flex items-start gap-3 py-2">
                      <span className="mt-px inline-flex h-[22px] w-[22px] shrink-0 items-center justify-center rounded-[3px] bg-[#EBECED] text-[11px] font-bold text-[#9B9A97]">
                        {i + 1}
                      </span>
                      <div className="min-w-0 flex-1">
                        <MosaicLines rows={2} />
                      </div>
                    </div>
                  )
                )}
                <LockNotice label="단계별 학습 순서와 이유" />
              </div>
              <div className="mt-[18px] flex flex-wrap items-center gap-3">
                <Link
                  href="/signup"
                  className="inline-block rounded-[4px] bg-[#EB5757] px-[22px] py-[13px] text-[15px] font-medium leading-none text-white transition-colors hover:bg-[#D64545] hover:text-white"
                >
                  무료로 가입하고 로드맵 열기
                </Link>
                <Link
                  href="/curriculum"
                  className="inline-block rounded-[4px] border border-[#D3D1CB] bg-white px-[21px] py-3 text-[15px] font-medium leading-none text-[#37352F] hover:text-[#37352F]"
                >
                  전체 커리큘럼 둘러보기
                </Link>
              </div>
            </>
          ) : (
            <>
              <h2 className="m-0 mb-2.5 text-[20px] font-bold tracking-[-0.15px] sm:text-[22px]">
                {start
                  ? `${TRACK_LABELS[start.track] ?? start.track} · ${start.title}부터`
                  : "커리큘럼 첫 챕터부터 차근차근"}
              </h2>
              <p className="m-0 mb-4 max-w-[600px] text-[14.5px] leading-[1.6]">
                {wrongCount > 0 && weakest ? (
                  <>
                    가장 낮은 영역이{" "}
                    <strong>
                      {weakest.label}({weakest.pct}%)
                    </strong>
                    입니다. 오답 {wrongCount}개를 장 단위로 묶어 아래 순서로 배열했습니다 —
                    위에서부터 메우면 됩니다.
                  </>
                ) : (
                  <>
                    모든 문항을 통과했습니다 — 커리큘럼 로드맵에서 다음 단계를 골라 실력을
                    확장하세요.
                  </>
                )}
              </p>

              {result.roadmap.length > 0 && (
                <ol className="m-0 flex list-none flex-col gap-2 p-0">
                  {result.roadmap.map((step) => {
                    const learnable = step.lesson_id !== null;
                    return (
                      <li
                        key={`${step.step}-${step.lesson_id ?? step.subject}`}
                        className="flex items-start gap-3 rounded-[6px] border border-[#E9E9E7] bg-white px-[18px] py-3.5"
                      >
                        <span
                          className={`mt-px inline-flex h-[22px] w-[22px] shrink-0 items-center justify-center rounded-[3px] text-[11px] font-bold ${
                            learnable
                              ? "bg-[#37352F] text-white"
                              : "bg-[#EBECED] text-[#64645F]"
                          }`}
                        >
                          {step.step}
                        </span>
                        <div className="min-w-0 flex-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="text-[15px] font-semibold leading-[1.4]">
                              {step.title}
                            </span>
                            <span className="inline-block rounded-[3px] bg-[#F7F6F3] px-2 py-0.5 text-[11px] font-medium leading-[1.2] text-[#64645F]">
                              오답 {step.wrong_count}
                            </span>
                            {!learnable && (
                              <span className="inline-block rounded-[3px] bg-[#FBF3DB] px-2 py-0.5 text-[11px] font-medium leading-[1.2] text-[#DFAB01]">
                                학습 콘텐츠 준비 중
                              </span>
                            )}
                          </div>
                          <p className="m-0 mt-1 text-[13px] leading-[1.6] text-[#787774]">
                            {step.reason}
                          </p>
                        </div>
                        <Link
                          href={learnable ? `/lessons/${step.lesson_id}` : "/curriculum"}
                          onClick={() =>
                            postEvent("recommended_chapter_start", {
                              lesson_id: step.lesson_id,
                              step: step.step,
                            })
                          }
                          className="mt-0.5 shrink-0 text-[12.5px] font-semibold text-[#0B6E99] hover:text-[#EB5757]"
                        >
                          {learnable ? "학습 시작 →" : "커리큘럼 보기 →"}
                        </Link>
                      </li>
                    );
                  })}
                </ol>
              )}

              <div className="mt-[18px] flex flex-wrap items-center gap-3">
                <Link
                  href={startHref}
                  onClick={() =>
                    postEvent("recommended_chapter_start", {
                      lesson_id: start?.lesson_id ?? null,
                    })
                  }
                  className="inline-block rounded-[4px] bg-[#EB5757] px-[22px] py-[13px] text-[15px] font-medium leading-none text-white transition-colors hover:bg-[#D64545] hover:text-white"
                >
                  이 챕터부터 학습 시작
                </Link>
                <Link
                  href="/curriculum"
                  className="inline-block rounded-[4px] border border-[#D3D1CB] bg-white px-[21px] py-3 text-[15px] font-medium leading-none text-[#37352F] hover:text-[#37352F]"
                >
                  전체 로드맵에서 보기
                </Link>
              </div>
            </>
          )}
        </div>

        {/* ── 저장 게이트 + Pro ──────────────────────────────────── */}
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
          {result.claimed ? (
            <div className="flex flex-col rounded-[8px] border border-[#E9E9E7] px-[26px] py-[22px]">
              <div className="mb-2 flex items-center gap-2">
                <span className="inline-flex h-5 w-5 items-center justify-center rounded-[3px] bg-[#DDEDEA] text-[12px] font-bold text-[#0F7B6C]">
                  ✓
                </span>
                <h2 className="m-0 text-[16px] font-semibold">결과가 계정에 저장되었습니다</h2>
              </div>
              <p className="m-0 text-[13.5px] leading-[1.6] text-[#787774]">
                학습 이력과 함께 관리되고, 챕터를 마칠 때마다 준비도가 갱신됩니다.
              </p>
            </div>
          ) : (
            <div className="flex flex-col rounded-[8px] border-[1.5px] border-[#37352F] px-[26px] py-[22px]">
              <h2 className="m-0 mb-2 text-[16px] font-semibold">
                가려진 {result.locked_counts.explanations}개 해설과 로드맵 열기
              </h2>
              <p className="m-0 mb-4 text-[13.5px] leading-[1.6] text-[#787774]">
                로그인하면 틀린 문항의 오답 이유·정답 근거와 학습 로드맵이 열리고, 결과가
                계정에 저장돼 다음 진단과 비교할 수 있습니다.
              </p>
              <div className="mt-auto flex flex-wrap items-center gap-3">
                <Link
                  href="/signup"
                  className="inline-block rounded-[8px] bg-[#191919] px-[18px] py-[11px] text-[14px] font-medium leading-none text-white transition-colors hover:bg-[#37352F] hover:text-white"
                >
                  무료로 가입하고 열기
                </Link>
                <Link
                  href="/login"
                  className="border-b border-[#D3D1CB] pb-px text-[13px] text-[#787774]"
                >
                  이미 계정이 있어요
                </Link>
              </div>
            </div>
          )}
          <div className="flex flex-col rounded-[8px] border border-[#E9E9E7] px-[26px] py-[22px]">
            <div className="mb-2 flex items-center gap-2">
              <h2 className="m-0 text-[16px] font-semibold">Pro 상세 진단</h2>
              <span className="inline-block rounded-[3px] bg-[#EBECED] px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-[#64645F]">
                잠김
              </span>
            </div>
            <p className="m-0 mb-3 text-[13.5px] leading-[1.6] text-[#787774]">
              오답 기반 유사 문항 재출제 · 취약 개념 그래프 · 복습 큐 자동 생성 · 면접 전
              리마인드 점검
            </p>
            {/* MVP에서는 가격 페이지가 없어 [Pro 알아보기]가 갈 곳이 없다 — 링크만
                거둔다. 무엇이 잠겨 있는지 알리는 카드 자체는 남긴다(lib/mvp-scope.ts). */}
            {MVP_PRICING_ENABLED && (
              <div className="mt-auto">
                <Link
                  href="/pricing"
                  onClick={() => postEvent("pro_cta_click", { placement: "diagnosis_result" })}
                  className="text-[13px] font-semibold text-[#0B6E99] hover:text-[#EB5757]"
                >
                  Pro 알아보기 →
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* ── 슬림 푸터 ────────────────────────────────────────────── */}
      <div className="border-t border-[#E9E9E7] bg-white">
        <div className="mx-auto flex max-w-[920px] items-center justify-between px-6 py-6">
          <span className="text-[13px] text-[#9B9A97]">
            © SsenbAI · 체계적으로 체화하는 AI 교육
          </span>
          <div className="flex gap-4">
            <Link href="/" className="text-[13px] text-[#787774] hover:text-[#EB5757]">
              홈
            </Link>
            <Link href="/curriculum" className="text-[13px] text-[#787774] hover:text-[#EB5757]">
              커리큘럼
            </Link>
            {MVP_PRICING_ENABLED && (
              <Link href="/pricing" className="text-[13px] text-[#787774] hover:text-[#EB5757]">
                가격
              </Link>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
