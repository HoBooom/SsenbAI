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
 * - mount 시 전 상태 프레임을 프리로드해 버튼 전환 시 깜빡임을 없앤다.
 * - (from→to) 전환 클립이 있으면 1회 재생 후 도착 상태 프레임으로 정지.
 *   prefers-reduced-motion이면 클립을 생략하고 즉시 교체.
 * - aspect_ratio("16:9" 등)로 고정 비율 박스를 만들어 레이아웃 시프트를 방지.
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
  const [playingClip, setPlayingClip] = useState<string | null>(null);
  const prevStateRef = useRef(stateId);

  const url = (rel: string) => `${baseUrl}/${rel}`;

  // 전 상태 프레임 프리로드 — 상태 버튼 전환 깜빡임 제거
  useEffect(() => {
    states.forEach((s) => {
      const img = new Image();
      img.src = url(s.frame);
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

  function selectState(nextId: string) {
    if (nextId === stateId) return;
    const from = prevStateRef.current;
    prevStateRef.current = nextId;
    const reduced =
      typeof window !== "undefined" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const clip = reduced
      ? undefined
      : frames?.clips?.find((c) => c.from === from && c.to === nextId);
    setStateId(nextId);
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
            src={url(current.frame)}
            alt={current.alt}
            className="h-full w-full object-contain"
            loading="lazy"
          />
        )}
      </div>

      {/* 상태 버튼 — 2개 이상일 때만(1개=정적 그림). 임의 순서 점프 가능.
          발견성 개선(2026-07-10): 왼쪽 "클릭" 유도 라벨 + 굵은 버튼 텍스트 +
          비활성도 또렷하게(text-secondary) + 세그먼트 컨트롤 배경. */}
      {states.length > 1 && (
        <div className="mt-3 flex flex-wrap items-center justify-center gap-2">
          <span className="inline-flex select-none items-center gap-1 text-[11.5px] font-bold text-primary">
            <ClickIcon className="h-3.5 w-3.5" />
            클릭 →
          </span>
          <div className="inline-flex flex-wrap justify-center gap-[3px] rounded-[4px] border border-hairline bg-surface-muted p-[3px]">
            {states.map((s) => {
              const active = s.id === stateId;
              return (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => selectState(s.id)}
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
        </div>
      )}

      <figcaption className="mt-1.5 text-center text-[12px] text-faint">
        {item.title}
      </figcaption>
    </figure>
  );
}
