"use client";

/**
 * 실력 진단 퍼널 /diagnosis (F-DIAG-001 · F-DIAG-002) — Paper & Ink.
 *
 * 자체 sticky 상단 바(로고+제목+그린 칩+진행 캡션+나가기, 하단 3px 앱블루 진행바)
 * + 인트로 스테이지(전체 진단 / 과목별 상세 진단 카드 × 15·30문항 선택 → startDiagnosis
 *   + diag_start 이벤트)
 * + 문항 스테이지(선택지 A~D 또는 OX, 응답은 로컬 수집 → 마지막에 일괄 제출
 *   → diag_complete → /diagnosis/result).
 *
 * 출제 모드·가용성은 서버가 정한다(GET /diagnostics/subjects) — 어떤 과목이 상세
 * 진단을 제공하는지(= MVP 학습 가능 교과목)도 프론트가 하드코딩하지 않는다(§8.7.5).
 */
import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { useRouter } from "next/navigation";
import type {
  DiagnosisLength,
  DiagnosisScope,
  DiagnosisSession,
  DiagnosisSubjectsResponse,
} from "@/lib/types";
import {
  ApiError,
  getDiagnosisSubjects,
  postEvent,
  startDiagnosis,
  submitDiagnosisAnswers,
} from "@/lib/api";
import { BRAND } from "@/lib/assets";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { TypeChip } from "@/components/diagnosis/chips";
import { loadDiagSession, saveDiagSession } from "@/components/diagnosis/session";
import { CodeSkeleton } from "@/components/notebook/CodeSkeleton";
import { BlockPalette, type PaletteItem } from "@/components/notebook/BlockPalette";
import type { DropPosition } from "@/lib/cell";

/** 인트로 6영역 태그 칩(시안 색 페어 — 시안은 "실무 파이프라인 판단" 표기) */
const INTRO_TAGS: { label: string; bg: string; fg: string }[] = [
  { label: "수학-모델 연결", bg: "#EAE4F2", fg: "#6940A5" },
  { label: "코드 읽기", bg: "#DDEBF1", fg: "#0B6E99" },
  { label: "AI 코드 검증", bg: "#FBE4E4", fg: "#E03E3E" },
  { label: "다음 프롬프트 선택", bg: "#FAEBDD", fg: "#D9730D" },
  { label: "데이터·평가 판단", bg: "#FBF3DB", fg: "#DFAB01" },
  { label: "실무 파이프라인 판단", bg: "#DDEDEA", fg: "#0F7B6C" },
];

const LENGTHS: DiagnosisLength[] = [15, 30];

/** 15문항 ≈ 6분, 30문항 ≈ 12분 — 한 문항 24초 기준의 안내 문구. */
function minutesFor(length: number): number {
  return Math.max(1, Math.round((length * 24) / 60));
}

/** 진단 모드 카드 — 문항 수(15/30)를 고른 뒤 시작한다. 풀이 모자란 길이는 비활성. */
function ModeCard({
  title,
  subtitle,
  scope,
  lengths,
  selected,
  onSelectLength,
  onStart,
  starting,
  busy,
  accent = false,
}: {
  title: string;
  subtitle: string;
  scope: DiagnosisScope;
  lengths: DiagnosisLength[];
  selected: DiagnosisLength;
  onSelectLength: (n: DiagnosisLength) => void;
  onStart: () => void;
  starting: boolean;
  busy: boolean;
  accent?: boolean;
}) {
  const usable = LENGTHS.filter((n) => lengths.includes(n));
  const disabled = usable.length === 0;
  return (
    <div
      className={`flex flex-col rounded-[8px] px-5 py-5 ${
        accent ? "border-[1.5px] border-[#EB5757] bg-[#FDF7F7]" : "border border-[#E9E9E7] bg-white"
      }`}
    >
      <h3 className="m-0 text-[17px] font-semibold tracking-[-0.1px]">{title}</h3>
      <p className="m-0 mt-1 text-[13px] leading-[1.55] text-[#787774]">{subtitle}</p>

      {disabled ? (
        <p className="m-0 mt-4 rounded-[4px] bg-[#F7F6F3] px-3 py-2 text-[12.5px] text-[#9B9A97]">
          문항 준비 중입니다
        </p>
      ) : (
        <>
          <div className="mt-4 flex items-center gap-2">
            <span className="text-[12px] font-semibold text-[#9B9A97]">문항 수</span>
            {LENGTHS.map((n) => {
              const ok = usable.includes(n);
              const on = selected === n && ok;
              return (
                <button
                  key={n}
                  type="button"
                  disabled={!ok}
                  onClick={() => onSelectLength(n)}
                  title={ok ? `${n}문항 · 약 ${minutesFor(n)}분` : "문항 풀이 부족합니다"}
                  className={`rounded-[4px] px-3 py-1.5 text-[13px] font-medium leading-none transition-colors ${
                    on
                      ? "border-[1.5px] border-[#37352F] bg-[#37352F] text-white"
                      : ok
                        ? "cursor-pointer border border-[#D3D1CB] bg-white text-[#37352F] hover:border-[#37352F]"
                        : "cursor-not-allowed border border-[#EBECED] bg-[#F7F6F3] text-[#C4C3C0]"
                  }`}
                >
                  {n}문항
                </button>
              );
            })}
            <span className="ml-auto text-[12px] text-[#9B9A97]">
              약 {minutesFor(usable.includes(selected) ? selected : usable[0])}분
            </span>
          </div>
          <button
            type="button"
            onClick={onStart}
            disabled={busy}
            className={`mt-4 cursor-pointer rounded-[4px] border-0 py-3 text-[15px] font-medium leading-none text-white transition-colors disabled:opacity-60 ${
              accent ? "bg-[#EB5757] hover:bg-[#D64545]" : "bg-[#2EAADC] hover:bg-[#0B6E99]"
            }`}
          >
            {starting
              ? "준비 중…"
              : scope === "full"
                ? "전체 진단 시작하기"
                : `${title} 진단 시작하기`}
          </button>
        </>
      )}
    </div>
  );
}

export default function DiagnosisFlow() {
  const router = useRouter();
  /* 커리큘럼에서 "이 과목 진단"으로 넘어온 경우(?subject=ml) — 해당 카드로 스크롤해
     강조한다. 자동 시작은 하지 않는다: 링크 한 번에 15문항이 열리면 사용자가
     의도하지 않은 세션이 시작된다. */
  const [focusSubject, setFocusSubject] = useState<string | null>(null);
  useEffect(() => {
    const q = new URLSearchParams(window.location.search).get("subject");
    if (q) setFocusSubject(q);
  }, []);
  const [session, setSession] = useState<DiagnosisSession | null>(null);
  const [idx, setIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  /** 블록 배치 응답 — 문항 id → 슬롯 순서대로 배치한 블록(빈칸은 null) */
  const [placed, setPlaced] = useState<
    Record<string, ({ value: string; paletteId: number } | null)[]>
  >({});
  const [starting, setStarting] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [avail, setAvail] = useState<DiagnosisSubjectsResponse | null>(null);
  /** 모드별 선택 문항 수 — 카드마다 따로 기억한다(전체 15, 수학 30처럼 섞을 수 있게) */
  const [picked, setPicked] = useState<Record<string, DiagnosisLength>>({});
  /** 지난(완료/저장된) 세션 존재 — 인트로에 "지난 결과 보기 →" 노출 */
  const [hasPastResult, setHasPastResult] = useState(false);

  useEffect(() => {
    const past = loadDiagSession();
    if (past && past.status !== "in_progress") setHasPastResult(true);
    let cancelled = false;
    getDiagnosisSubjects()
      .then((doc) => {
        if (!cancelled) setAvail(doc);
      })
      .catch(() => {
        /* 가용성 조회 실패는 흐름을 막지 않는다 — 기본 15/30 버튼으로 진행 */
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const lengthOf = useCallback(
    (scope: DiagnosisScope): DiagnosisLength => picked[scope] ?? 15,
    [picked]
  );

  /** 상세 진단을 제공하는 과목 = MVP 학습 가능 교과목(서버 판정 — §8.7.1) */
  const mvpSubjects = useMemo(
    () => (avail?.subjects ?? []).filter((s) => s.detail_enabled),
    [avail]
  );
  /** 전체 진단이 실제로 출제하는 과목 — 풀이 비어 있는 과목은 빠진다(§8.7.2 재배분) */
  const fullSubjects = useMemo(
    () => (avail?.subjects ?? []).filter((s) => s.available > 0),
    [avail]
  );

  const stage: "intro" | "quiz" = session ? "quiz" : "intro";
  const total = session?.items.length ?? 0;
  const item = session?.items[idx] ?? null;
  const chosen = item ? answers[item.id] : undefined;
  /** OX 문항 — 계약 G21이 options id를 정확히 "o","x" 두 개로 보장한다. */
  const isOX =
    item?.options.length === 2 &&
    item.options[0]?.id === "o" &&
    item.options[1]?.id === "x";

  /* ── 블록 배치 문항 ──
     실습 캔버스와 같은 컴포넌트를 쓴다(CodeSkeleton + BlockPalette). 다만 진단은
     정답을 받지 않으므로 서버가 준 **마스킹 코드**와 토큰으로 빈칸을 그린다 —
     `expected`가 정답이 아니라 자리 표식이라는 점만 실습과 다르다(§8.7.7). */
  const bp = item?.answer_format === "block_placement" ? item.block_placement : null;
  const positions: DropPosition[] = useMemo(
    () => (bp ? bp.slots.map((s) => ({ key: s.id, expected: s.token })) : []),
    [bp]
  );
  const palette: PaletteItem[] = useMemo(
    () => (bp ? bp.blocks.map((value, id) => ({ id, value })) : []),  // 서버가 이미 섞어 보낸다
    [bp]
  );
  const slots = item ? (placed[item.id] ?? []) : [];
  const usedIds = useMemo(
    () => new Set(slots.filter((s) => s !== null).map((s) => s!.paletteId)),
    [slots]
  );

  const answered = bp
    ? slots.length === positions.length && slots.every((s) => s !== null)
    : typeof chosen === "string";

  /** 팔레트에서 블록을 집으면 앞에서부터 빈 슬롯을 채운다(실습과 같은 규칙). */
  function pickBlock(paletteId: number) {
    if (!item || !bp) return;
    const value = palette.find((p) => p.id === paletteId)?.value;
    if (value === undefined) return;
    setPlaced((prev) => {
      const cur = [...(prev[item.id] ?? Array(positions.length).fill(null))];
      const at = cur.findIndex((s) => s === null);
      if (at === -1) return prev;
      cur[at] = { value, paletteId };
      return { ...prev, [item.id]: cur };
    });
  }

  /** 배치된 슬롯을 누르면 도로 팔레트로 돌아간다. */
  function clearSlot(index: number) {
    if (!item || !bp) return;
    setPlaced((prev) => {
      const cur = [...(prev[item.id] ?? Array(positions.length).fill(null))];
      cur[index] = null;
      return { ...prev, [item.id]: cur };
    });
  }
  /** 응답 완료 판정 — 선택형은 고른 보기, 블록 배치는 빈칸을 전부 채웠는지. */
  const isDone = useCallback(
    (it: DiagnosisSession["items"][number]) => {
      if (it.answer_format !== "block_placement") return Boolean(answers[it.id]);
      const need = it.block_placement?.slots.length ?? 0;
      const cur = placed[it.id] ?? [];
      return need > 0 && cur.length === need && cur.every((s) => s !== null);
    },
    [answers, placed]
  );
  const answeredCount = useMemo(
    () => (session ? session.items.filter(isDone).length : 0),
    [session, isDone]
  );
  const isLast = session ? idx === session.items.length - 1 : false;
  const allAnswered = session ? answeredCount === session.items.length : false;
  const progress =
    stage === "intro" ? 0 : ((idx + (answered ? 1 : 0)) / total) * 100;

  async function handleStart(scope: DiagnosisScope) {
    if (starting) return;
    const length = lengthOf(scope);
    setError(null);
    setStarting(scope);
    try {
      const s = await startDiagnosis(scope, length);
      saveDiagSession({
        sessionId: s.session_id,
        anonToken: s.anon_token,
        status: "in_progress",
      });
      postEvent("diag_start", { scope, length: s.item_count });
      setIdx(0);
      setAnswers({});
      setSession(s);
    } catch (err) {
      if (err instanceof ApiError && err.code === "DIAG_POOL_EMPTY") {
        setError("이 과목은 아직 진단 문항이 준비되지 않았습니다.");
      } else {
        setError(err instanceof Error ? err.message : "진단을 시작하지 못했습니다.");
      }
    } finally {
      setStarting(null);
    }
  }

  async function handleSubmit() {
    if (!session || submitting || !allAnswered) return;
    setError(null);
    setSubmitting(true);
    try {
      const ref = loadDiagSession();
      const result = await submitDiagnosisAnswers(
        session.session_id,
        session.items.map((it) => {
          if (it.answer_format !== "block_placement") {
            return { item_id: it.id, option_id: answers[it.id] };
          }
          const cur = placed[it.id] ?? [];
          const slot_values: Record<string, string> = {};
          it.block_placement?.slots.forEach((s, i) => {
            slot_values[s.id] = cur[i]?.value ?? "";
          });
          return { item_id: it.id, slot_values };
        }),
        ref?.anonToken ?? session.anon_token
      );
      saveDiagSession({
        sessionId: session.session_id,
        anonToken: ref?.anonToken ?? session.anon_token,
        status: "completed",
      });
      postEvent("diag_complete", { readiness_pct: result.readiness_pct });
      router.push("/diagnosis/result");
    } catch (err) {
      if (err instanceof ApiError && err.code === "SESSION_ALREADY_COMPLETED") {
        // 이미 채점된 세션(중복 제출) — 결과 페이지로
        router.push("/diagnosis/result");
        return;
      }
      setError(err instanceof Error ? err.message : "제출에 실패했습니다.");
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen bg-[#F7F6F3] text-[#37352F]">
      {/* ── 진단 상단 바 ─────────────────────────────────────────── */}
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
          <span className="hidden text-[14px] font-semibold sm:inline">
            AI 엔지니어 실력 진단
          </span>
          <span className="inline-block rounded-[3px] bg-[#DDEDEA] px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-[#0F7B6C]">
            무료 · 가입 불필요
          </span>
          <div className="ml-auto flex shrink-0 items-center gap-3.5">
            <span className="text-[13px] text-[#9B9A97]">
              {stage === "quiz"
                ? `${session?.scope_label ?? "진단"} · 문항 ${idx + 1} / ${total}`
                : "15문항 또는 30문항 선택"}
            </span>
            <Link href="/" className="text-[13px] text-[#787774] hover:text-[#EB5757]">
              나가기
            </Link>
          </div>
        </div>
        {/* 3px 진행바 — 앱블루 */}
        <span className="block h-[3px] bg-[#EBECED]">
          <span
            className="block h-full bg-[#2EAADC] transition-[width] duration-300"
            style={{ width: `${progress}%` }}
          />
        </span>
      </div>

      {/* ── 인트로 ──────────────────────────────────────────────── */}
      {stage === "intro" && (
        <div className="mx-auto max-w-[920px] px-6 pb-24 pt-12">
          <div className="rounded-[8px] border border-[#E9E9E7] bg-white px-6 py-9 sm:px-12 sm:py-11">
            <span className="mb-2.5 block text-[12px] font-semibold uppercase tracking-[1px] text-[#9B9A97]">
              Free Diagnosis
            </span>
            <h1 className="m-0 mb-3.5 text-[30px] font-bold leading-[1.15] tracking-[-0.5px] sm:text-[36px]">
              지금 뭘 모르는지,
              <br />
              지금 바로 확인하세요
            </h1>
            <p className="m-0 mb-5 max-w-[560px] text-[16px] leading-[1.55] text-[#787774]">
              지식 암기가 아니라 <strong className="font-bold text-[#37352F]">AI 엔지니어식 판단</strong>을
              봅니다 — 수학과 코드를 잇고, AI가 만든 코드의 위험을 찾아내는 문항들입니다. 정답을
              몰라도 괜찮습니다. 빈틈을 찾는 것이 목적입니다.
            </p>

            {/* MVP 학습 가능 교과목 안내 — 상세 진단 제공 과목이 곧 학습 가능 교과목이다 */}
            {mvpSubjects.length > 0 && (
              <p className="m-0 mb-6 max-w-[560px] rounded-[4px] border border-[#E9E9E7] bg-[#F7F6F3] px-3.5 py-2.5 text-[13.5px] leading-[1.6] text-[#37352F]">
                지금 MVP에서 <strong className="font-semibold">학습 가능한 교과목</strong>은{" "}
                <strong className="font-semibold">
                  {mvpSubjects.map((s) => s.label).join(", ")}
                </strong>
                입니다. 딥러닝·LLM 에이전트·배포 운영은 전체 진단에서 실력만 먼저 확인할 수
                있고, 학습 콘텐츠는 준비 중입니다.
              </p>
            )}

            <div className="mb-7 flex flex-wrap gap-1.5">
              {INTRO_TAGS.map((t) => (
                <span
                  key={t.label}
                  className="inline-block rounded-[3px] px-2 py-[3px] text-[12px] font-medium leading-[1.2]"
                  style={{ background: t.bg, color: t.fg }}
                >
                  {t.label}
                </span>
              ))}
            </div>

            {error && (
              <p className="m-0 mb-4 rounded-[4px] border border-[#F0D9D9] bg-[#FCF3F3] px-3.5 py-2.5 text-[13px] text-[#D64545]">
                {error}
              </p>
            )}

            {/* ── 전체 진단 ─────────────────────────────────────── */}
            <ModeCard
              accent
              title="전체 진단"
              subtitle={
                fullSubjects.length > 0
                  ? `${fullSubjects.map((s) => s.label).join(" · ")} — ${fullSubjects.length}개 과목에서 골고루 무작위 출제`
                  : "학습 전 과목에서 골고루 무작위 출제"
              }
              scope="full"
              lengths={avail?.full.lengths ?? LENGTHS}
              selected={lengthOf("full")}
              onSelectLength={(n) => setPicked((p) => ({ ...p, full: n }))}
              onStart={() => handleStart("full")}
              starting={starting === "full"}
              busy={starting !== null}
            />

            {/* ── 과목별 상세 진단 ──────────────────────────────── */}
            {mvpSubjects.length > 0 && (
              <>
                <h2 className="m-0 mb-1 mt-8 text-[17px] font-semibold">
                  과목별 상세 진단
                </h2>
                <p className="m-0 mb-4 text-[13.5px] leading-[1.6] text-[#787774]">
                  한 과목만 깊게 봅니다 — 그 과목의 전체 장에서 골고루 무작위 출제되고,
                  결과는 장 단위 강·약점과 학습 로드맵으로 이어집니다.
                </p>
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  {mvpSubjects.map((s) => (
                    <div
                      key={s.subject}
                      ref={(el) => {
                        if (el && focusSubject === s.subject) {
                          el.scrollIntoView({ block: "center", behavior: "smooth" });
                        }
                      }}
                      className={
                        focusSubject === s.subject
                          ? "rounded-[8px] ring-2 ring-[#0B6E99] ring-offset-2"
                          : undefined
                      }
                    >
                    <ModeCard
                      title={s.label}
                      subtitle={`문항 풀 ${s.available}개`}
                      scope={s.subject}
                      lengths={s.lengths.length ? s.lengths : LENGTHS}
                      selected={lengthOf(s.subject)}
                      onSelectLength={(n) =>
                        setPicked((p) => ({ ...p, [s.subject]: n }))
                      }
                      onStart={() => handleStart(s.subject)}
                      starting={starting === s.subject}
                      busy={starting !== null}
                    />
                    </div>
                  ))}
                </div>
              </>
            )}

            <div className="mt-8 flex flex-wrap items-center gap-4 border-t border-[#E9E9E7] pt-5">
              <Link
                href="/curriculum"
                className="inline-block rounded-[4px] border border-[#D3D1CB] bg-white px-[19px] py-[11px] text-[14px] font-medium leading-none text-[#37352F] hover:text-[#37352F]"
              >
                로드맵 먼저 보기
              </Link>
              {hasPastResult && (
                <Link
                  href="/diagnosis/result"
                  className="text-[14px] font-semibold text-[#0B6E99] hover:text-[#EB5757]"
                >
                  지난 결과 보기 →
                </Link>
              )}
              <p className="m-0 text-[13px] leading-[1.6] text-[#9B9A97]">
                응시와 점수 확인은 가입 없이 — 틀린 문항의 해설과 학습 로드맵은 로그인하면
                열립니다.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* ── 문항 ────────────────────────────────────────────────── */}
      {stage === "quiz" && item && (
        <div className="mx-auto max-w-[920px] px-6 pb-24 pt-10">
          <div className="rounded-[8px] border border-[#E9E9E7] bg-white px-6 py-8 sm:px-11 sm:py-9">
            <div className="mb-4 flex items-center gap-2.5">
              <span className="text-[13px] font-semibold text-[#C4C3C0]">Q{idx + 1}</span>
              <TypeChip itemType={item.item_type} />
            </div>
            <div className="mb-5 text-[20px] font-semibold leading-[1.5] tracking-[-0.1px] [&_p]:m-0">
              <MarkdownKatex body={item.stem_md} inheritSize />
            </div>
            {item.stimulus && (
              <pre className="m-0 mb-5 overflow-x-auto rounded-[4px] border border-[#E9E9E7] bg-[#F7F6F3] px-[18px] py-3.5 font-mono text-[13px] leading-[1.75]">
                {item.stimulus.code}
              </pre>
            )}

            {/* ── 코드 블록 배치 ──
                실습 캔버스와 같은 컴포넌트. 정답은 서버에만 있으므로 즉시 채점하지
                않는다 — 빈칸을 다 채우면 다음 문항으로 넘어간다. */}
            {bp && (
              <div>
                <CodeSkeleton
                  fullSolution={bp.masked_solution}
                  positions={positions}
                  placements={positions.map((_, i) => slots[i]?.value ?? null)}
                  slotResults={null}
                  mode="inline"
                  onSlotClick={clearSlot}
                />
                <div className="mt-3.5">
                  <BlockPalette
                    items={palette}
                    usedIds={usedIds}
                    hasDistractors={bp.has_distractors}
                    onPick={pickBlock}
                  />
                </div>
                <p className="m-0 mt-3 text-[12.5px] text-[#9B9A97]">
                  블록을 눌러 빈칸을 채우세요 · 배치한 블록을 다시 누르면 팔레트로
                  돌아갑니다 · 채점은 마지막에 한 번에 이뤄집니다
                </p>
              </div>
            )}

            <div className={`flex flex-col gap-2 ${bp ? "hidden" : ""}`}>
              {item.options.map((op, i) => {
                const isPicked = chosen === op.id;
                return (
                  <button
                    key={op.id}
                    type="button"
                    onClick={() =>
                      setAnswers((prev) => ({ ...prev, [item.id]: op.id }))
                    }
                    className={`flex w-full cursor-pointer items-start gap-3 rounded-[4px] text-left text-[#37352F] transition-colors ${
                      isPicked
                        ? "border-[1.5px] border-[#37352F] bg-[#F7F6F3] px-[15.5px] py-[13.5px]"
                        : "border border-[#E9E9E7] bg-white px-4 py-3.5 hover:border-[#D3D1CB]"
                    }`}
                  >
                    <span
                      className={`mt-px inline-flex h-[22px] w-[22px] shrink-0 items-center justify-center rounded-[3px] text-[11px] font-bold ${
                        isPicked ? "bg-[#37352F] text-white" : "bg-[#EBECED] text-[#64645F]"
                      }`}
                    >
                      {isOX ? (op.id === "o" ? "O" : "X") : String.fromCharCode(65 + i)}
                    </span>
                    <span className="min-w-0 flex-1 text-[15px] leading-[1.55] [&_p]:m-0">
                      <MarkdownKatex body={op.body_md} inheritSize />
                    </span>
                  </button>
                );
              })}
            </div>

            {error && (
              <p className="m-0 mt-5 rounded-[4px] border border-[#F0D9D9] bg-[#FCF3F3] px-3.5 py-2.5 text-[13px] text-[#D64545]">
                {error}
              </p>
            )}

            <div className="mt-7 flex items-center gap-3 border-t border-[#E9E9E7] pt-5">
              {idx > 0 && (
                <button
                  type="button"
                  onClick={() => setIdx((v) => Math.max(0, v - 1))}
                  className="cursor-pointer rounded-[4px] border border-[#D3D1CB] bg-white px-4 py-2.5 text-[14px] font-medium leading-none text-[#37352F]"
                >
                  ← 이전
                </button>
              )}
              <span className="ml-auto text-[13px] text-[#9B9A97]">
                {answeredCount} / {total} 응답
              </span>
              {!isLast ? (
                <button
                  type="button"
                  onClick={() => {
                    if (answered) setIdx((v) => Math.min(total - 1, v + 1));
                  }}
                  className={`rounded-[3px] border-0 px-[18px] py-[11px] text-[14px] font-medium leading-none ${
                    answered
                      ? "cursor-pointer bg-[#2EAADC] text-white"
                      : "cursor-default bg-[#EBECED] text-[#9B9A97]"
                  }`}
                >
                  다음 문항 →
                </button>
              ) : (
                <button
                  type="button"
                  onClick={handleSubmit}
                  disabled={!allAnswered || submitting}
                  className={`rounded-[4px] border-0 px-[18px] py-[11px] text-[14px] font-medium leading-none ${
                    allAnswered && !submitting
                      ? "cursor-pointer bg-[#EB5757] text-white transition-colors hover:bg-[#D64545]"
                      : "cursor-default bg-[#EBECED] text-[#9B9A97]"
                  }`}
                >
                  {submitting ? "채점 중…" : "진단 완료 — 결과 보기"}
                </button>
              )}
            </div>
          </div>
          <p className="mx-1 mb-0 mt-4 text-[12.5px] text-[#9B9A97]">
            응답은 이 브라우저에만 임시 보관됩니다 · 채점 결과와 과목별 점수는 바로 볼 수
            있고, 틀린 문항의 해설과 학습 로드맵은 로그인하면 열립니다
          </p>
        </div>
      )}
    </div>
  );
}
