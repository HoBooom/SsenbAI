"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import type { VizFrameState, VizItem } from "@/lib/types";
import { ClickIcon } from "@/components/ui/ClickIcon";

/**
 * type:"frames" 사전 렌더 프레임 상태 시각자료 뷰어 (content-schema §6.1, 2026-07-07).
 * 실시간 인터랙션 없음 — 상태 버튼이 미리 렌더된 프레임(이미지 src)을 교체하는
 * 유사 인터랙션. 상태별 개별 프레임이라 임의 순서 점프·되돌아가기가 가능하다
 * (하나의 긴 GIF 금지 규칙의 렌더 짝).
 *
 * - mount 시 전 상태(+스텝) 프레임을 프리로드해 버튼 전환 시 깜빡임을 없앤다.
 * - (from→to) 전환 클립이 있으면 1회 재생 후 도착 상태 프레임으로 정지.
 *   prefers-reduced-motion이면 클립을 생략하고 즉시 교체.
 * - aspect_ratio("16:9" 등)로 고정 비율 박스를 만들어 레이아웃 시프트를 방지.
 * - [additive 2026-07-16] states[].steps: 상태 내부 세부 스텝. 컨트롤이 2줄이 된다 —
 *   윗줄 = 각 상태의 step 버튼(그 상태 열 위에 배치), 아랫줄 = 상태 버튼.
 *   step 버튼 클릭 = 해당 상태로 전환 + 그 스텝 프레임 표시(예: CPU step 20→21→22).
 */
export function FrameViewer({
  item,
  baseUrl,
}: {
  item: VizItem;
  /** frames 상대 경로 해석 베이스 — VizBundle.assetBaseUrl */
  baseUrl: string;
}) {
  const frames = item.frames;
  const states = frames?.states ?? [];
  const [stateId, setStateId] = useState<string>(
    frames?.default_state ?? states[0]?.id ?? ""
  );
  // 현재 상태의 스텝 인덱스(steps 있는 상태 전용) — 상태 전환 시 0으로 리셋.
  const [stepIdx, setStepIdx] = useState(0);
  const [playingClip, setPlayingClip] = useState<string | null>(null);
  const prevStateRef = useRef(stateId);

  const url = (rel: string) => `${baseUrl}/${rel}`;

  // 전 상태 + 전 스텝 프레임 프리로드 — 버튼 전환 깜빡임 제거
  useEffect(() => {
    states.forEach((s) => {
      [s.frame, ...(s.steps ?? []).map((st) => st.frame)].forEach((rel) => {
        const img = new Image();
        img.src = url(rel);
      });
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [item.id, baseUrl]);

  const aspect = useMemo(() => {
    const raw = frames?.aspect_ratio;
    if (!raw) return undefined;
    const m = raw.match(/^(\d+)\s*:\s*(\d+)$/);
    return m ? `${m[1]} / ${m[2]}` : undefined;
  }, [frames?.aspect_ratio]);

  if (!frames || states.length === 0) return null;
  const current: VizFrameState =
    states.find((s) => s.id === stateId) ?? states[0];
  const curSteps = current.steps ?? [];
  const shownStep = curSteps.length
    ? curSteps[Math.min(stepIdx, curSteps.length - 1)]
    : null;
  const shownFrame = shownStep?.frame ?? current.frame;
  const shownAlt = shownStep?.alt ?? current.alt;
  const anySteps = states.some((s) => (s.steps?.length ?? 0) > 0);

  function selectState(nextId: string, nextStep = 0) {
    if (nextId === stateId) {
      setStepIdx(nextStep);
      return;
    }
    const from = prevStateRef.current;
    prevStateRef.current = nextId;
    const reduced =
      typeof window !== "undefined" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const clip = reduced
      ? undefined
      : frames?.clips?.find((c) => c.from === from && c.to === nextId);
    setStateId(nextId);
    setStepIdx(nextStep);
    setPlayingClip(clip ? url(clip.asset) : null);
  }

  return (
    <figure className="my-5 ml-0 mr-0">
      <div
        className="w-full overflow-hidden rounded-lg border border-hairline bg-canvas"
        style={aspect ? { aspectRatio: aspect } : undefined}
      >
        {playingClip ? (
          <video
            key={playingClip}
            src={playingClip}
            muted
            playsInline
            autoPlay
            onEnded={() => setPlayingClip(null)}
            onError={() => setPlayingClip(null)}
            className="h-full w-full object-contain"
          />
        ) : (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={url(shownFrame)}
            alt={shownAlt}
            className="h-full w-full object-contain"
            loading="lazy"
          />
        )}
      </div>

      {/* 상태 버튼 — 2개 이상일 때만(1개=정적 그림). 임의 순서 점프 가능.
          발견성 개선(2026-07-10): 왼쪽 "클릭" 유도 라벨 + 굵은 버튼 텍스트 +
          비활성도 또렷하게(text-secondary) + 세그먼트 컨트롤 배경.
          steps 존재 시(2026-07-16) 상태별 열 구조 2줄 — 윗줄 step 버튼, 아랫줄 상태 버튼. */}
      {states.length > 1 && (
        <div className="mt-3 flex flex-wrap items-end justify-center gap-2">
          <span
            className={`inline-flex select-none items-center gap-1 text-[11.5px] font-bold text-primary ${
              anySteps ? "pb-2" : ""
            }`}
          >
            <ClickIcon className="h-3.5 w-3.5" />
            클릭 →
          </span>
          {anySteps ? (
            // 2줄 컨트롤 — 상태별 열: 윗줄 = 그 상태의 step 버튼, 아랫줄 = 상태 버튼
            <div className="inline-flex flex-wrap items-end justify-center gap-2">
              {states.map((s) => {
                const active = s.id === stateId;
                const steps = s.steps ?? [];
                return (
                  <div key={s.id} className="flex flex-col items-stretch gap-[4px]">
                    <div className="flex justify-center gap-[3px]">
                      {steps.map((st, i) => {
                        const stepActive = active && i === stepIdx;
                        return (
                          <button
                            key={st.id}
                            type="button"
                            onClick={() => selectState(s.id, i)}
                            aria-pressed={stepActive}
                            className={`rounded-[3px] border px-2 py-1 text-[11px] transition-transform duration-100 active:scale-95 ${
                              stepActive
                                ? "border-primary bg-canvas font-bold text-primary shadow-card"
                                : "border-hairline bg-surface-muted font-semibold text-secondary hover:text-ink"
                            }`}
                          >
                            {st.label}
                          </button>
                        );
                      })}
                    </div>
                    <div className="inline-flex justify-center rounded-[4px] border border-hairline bg-surface-muted p-[3px]">
                      <button
                        type="button"
                        onClick={() => selectState(s.id, 0)}
                        aria-pressed={active}
                        className={`w-full rounded-[3px] px-3 py-1.5 text-[12px] transition-transform duration-100 active:scale-95 ${
                          active
                            ? "bg-canvas font-bold text-ink shadow-card"
                            : "font-semibold text-secondary hover:text-ink"
                        }`}
                      >
                        {s.label ?? s.id}
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            // steps 없는 기존 viz — 종전과 동일한 단일 세그먼트 컨트롤 유지
            <div className="inline-flex flex-wrap justify-center gap-[3px] rounded-[4px] border border-hairline bg-surface-muted p-[3px]">
              {states.map((s) => {
                const active = s.id === stateId;
                return (
                  <button
                    key={s.id}
                    type="button"
                    onClick={() => selectState(s.id, 0)}
                    aria-pressed={active}
                    className={`rounded-[3px] px-3 py-1.5 text-[12px] transition-transform duration-100 active:scale-95 ${
                      active
                        ? "bg-canvas font-bold text-ink shadow-card"
                        : "font-semibold text-secondary hover:text-ink"
                    }`}
                  >
                    {s.label ?? s.id}
                  </button>
                );
              })}
            </div>
          )}
        </div>
      )}

      <figcaption className="mt-1.5 text-center text-[12px] text-faint">
        {item.title}
      </figcaption>
    </figure>
  );
}
