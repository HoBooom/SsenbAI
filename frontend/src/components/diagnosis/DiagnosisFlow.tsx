"use client";

/**
 * 실력 진단 퍼널 /diagnosis (F-DIAG-001) — Diagnosis.dc.html 충실 구현(Paper & Ink).
 *
 * 자체 sticky 상단 바(로고+제목+그린 칩+진행 캡션+나가기, 하단 3px 앱블루 진행바)
 * + 인트로 스테이지(코랄 CTA → startDiagnosis + diag_start 이벤트)
 * + 문항 스테이지(선택지 A~D, 응답은 로컬 수집 → 마지막에 일괄 제출 → diag_complete
 *   → /diagnosis/result). Free 1회 제한(403 DIAG_LIMIT_REACHED)은 결과 페이지로 안내.
 */
import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { useRouter } from "next/navigation";
import type { DiagnosisSession } from "@/lib/types";
import { ApiError, postEvent, startDiagnosis, submitDiagnosisAnswers } from "@/lib/api";
import { BRAND } from "@/lib/assets";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { TypeChip } from "@/components/diagnosis/chips";
import { loadDiagSession, saveDiagSession } from "@/components/diagnosis/session";

/** 인트로 6영역 태그 칩(시안 색 페어 — 시안은 "실무 파이프라인 판단" 표기) */
const INTRO_TAGS: { label: string; bg: string; fg: string }[] = [
  { label: "수학-모델 연결", bg: "#EAE4F2", fg: "#6940A5" },
  { label: "코드 읽기", bg: "#DDEBF1", fg: "#0B6E99" },
  { label: "AI 코드 검증", bg: "#FBE4E4", fg: "#E03E3E" },
  { label: "다음 프롬프트 선택", bg: "#FAEBDD", fg: "#D9730D" },
  { label: "데이터·평가 판단", bg: "#FBF3DB", fg: "#DFAB01" },
  { label: "실무 파이프라인 판단", bg: "#DDEDEA", fg: "#0F7B6C" },
];

const INTRO_TOTAL = 8; // diag-core-v1 뱅크 문항 수(인트로 카피용 — 세션 후엔 items.length)

export default function DiagnosisFlow() {
  const router = useRouter();
  const [session, setSession] = useState<DiagnosisSession | null>(null);
  const [idx, setIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [starting, setStarting] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [limitReached, setLimitReached] = useState(false);
  /** 지난(완료/저장된) 세션 존재 — 인트로에 "지난 결과 보기 →" 노출 */
  const [hasPastResult, setHasPastResult] = useState(false);

  useEffect(() => {
    const past = loadDiagSession();
    if (past && past.status !== "in_progress") setHasPastResult(true);
  }, []);

  const stage: "intro" | "quiz" = session ? "quiz" : "intro";
  const total = session?.items.length ?? INTRO_TOTAL;
  const item = session?.items[idx] ?? null;
  const picked = item ? answers[item.id] : undefined;
  const answered = typeof picked === "string";
  const answeredCount = useMemo(
    () => (session ? session.items.filter((it) => answers[it.id]).length : 0),
    [session, answers]
  );
  const isLast = session ? idx === session.items.length - 1 : false;
  const allAnswered = session ? answeredCount === session.items.length : false;
  const progress =
    stage === "intro" ? 0 : ((idx + (answered ? 1 : 0)) / total) * 100;

  async function handleStart() {
    if (starting) return;
    setError(null);
    setStarting(true);
    try {
      const s = await startDiagnosis();
      saveDiagSession({
        sessionId: s.session_id,
        anonToken: s.anon_token,
        status: "in_progress",
      });
      postEvent("diag_start", { bank: "diag-core-v1" });
      setIdx(0);
      setAnswers({});
      setSession(s);
    } catch (err) {
      if (err instanceof ApiError && err.code === "DIAG_LIMIT_REACHED") {
        setLimitReached(true);
      } else {
        setError(err instanceof Error ? err.message : "진단을 시작하지 못했습니다.");
      }
    } finally {
      setStarting(false);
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
        session.items.map((it) => ({ item_id: it.id, option_id: answers[it.id] })),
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
              {stage === "quiz" ? `문항 ${idx + 1} / ${total}` : `${INTRO_TOTAL}문항 · 약 5분`}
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
              8문항으로 확인하세요
            </h1>
            <p className="m-0 mb-6 max-w-[560px] text-[16px] leading-[1.55] text-[#787774]">
              지식 암기가 아니라 <strong className="font-bold text-[#37352F]">AI 엔지니어식 판단</strong>을
              봅니다 — 수학과 코드를 잇고, AI가 만든 코드의 위험을 찾아내는 문항들입니다. 정답을
              몰라도 괜찮습니다. 빈틈을 찾는 것이 목적입니다.
            </p>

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

            {limitReached && (
              <p className="m-0 mb-4 rounded-[4px] border border-[#E9E9E7] bg-[#F7F6F3] px-3.5 py-2.5 text-[13.5px] leading-[1.55] text-[#37352F]">
                무료 진단은 1회 제공됩니다 — 이미 완료한 진단이 있습니다.{" "}
                <Link
                  href="/diagnosis/result"
                  className="font-semibold text-[#0B6E99] hover:text-[#EB5757]"
                >
                  결과 보러 가기 →
                </Link>
              </p>
            )}
            {error && (
              <p className="m-0 mb-4 rounded-[4px] border border-[#F0D9D9] bg-[#FCF3F3] px-3.5 py-2.5 text-[13px] text-[#D64545]">
                {error}
              </p>
            )}

            <div className="flex flex-wrap items-center gap-3">
              <button
                type="button"
                onClick={handleStart}
                disabled={starting}
                className="cursor-pointer rounded-[4px] border-0 bg-[#EB5757] px-[26px] py-3.5 text-[16px] font-medium leading-none text-white transition-colors hover:bg-[#D64545] disabled:opacity-60"
              >
                {starting ? "준비 중…" : "진단 시작하기"}
              </button>
              <Link
                href="/curriculum"
                className="inline-block rounded-[4px] border border-[#D3D1CB] bg-white px-[23px] py-[13px] text-[16px] font-medium leading-none text-[#37352F] hover:text-[#37352F]"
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
            </div>
            <p className="m-0 mt-5 text-[13px] text-[#9B9A97]">
              결과 확인까지 가입이 필요 없습니다 — 결과를 저장할 때만 계정을 만듭니다.
            </p>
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

            <div className="flex flex-col gap-2">
              {item.options.map((op, i) => {
                const isPicked = picked === op.id;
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
                      {String.fromCharCode(65 + i)}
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
            응답은 이 브라우저에만 임시 보관됩니다 · 정답과 해설은 결과 저장 후 Pro에서
            문항별로 제공됩니다
          </p>
        </div>
      )}
    </div>
  );
}
