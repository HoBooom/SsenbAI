"use client";

import { useMemo } from "react";
import type { VizItem } from "@/lib/types";

/**
 * 부모 페이지의 디자인 토큰(CSS 커스텀 속성)을 iframe 문서에 주입한다
 * (content-schema §6 — sandbox iframe은 same-origin이 아니라 상속이 안 되므로
 * srcDoc 선두에 :root 변수 블록을 붙인다. 에셋은 var(--token, 폴백)로 소비).
 */
const INJECT_TOKENS = [
  "--color-canvas",
  "--color-ink",
  "--color-ink-muted",
  "--color-hairline",
  "--color-primary",
  "--color-accent-surface",
  "--font-sans",
] as const;

function tokenStyleBlock(): string {
  if (typeof window === "undefined") return "";
  const cs = getComputedStyle(document.documentElement);
  const decls = INJECT_TOKENS.map((t) => {
    const v = cs.getPropertyValue(t).trim();
    return v ? `${t}:${v};` : "";
  }).join("");
  // 에셋 관례상 --font-ui를 쓰므로 --font-sans를 별칭으로도 제공
  const fontUi = cs.getPropertyValue("--font-sans").trim();
  return `<style>:root{${decls}${fontUi ? `--font-ui:${fontUi};` : ""}}</style>`;
}

/** self-contained 시각화 HTML을 sandbox iframe(srcDoc)으로 렌더. */
export function VisualizationFrame({ item, html }: { item: VizItem; html: string }) {
  const srcDoc = useMemo(() => tokenStyleBlock() + html, [html]);
  const maxH = item.sandbox?.max_height_px ?? 480;

  return (
    <figure className="my-5 ml-0 mr-0">
      <iframe
        title={item.title}
        sandbox="allow-scripts"
        srcDoc={srcDoc}
        style={{ height: `${maxH}px` }}
        className="w-full rounded-lg border border-hairline bg-canvas"
        loading="lazy"
        referrerPolicy="no-referrer"
      />
      <figcaption className="mt-1.5 text-center text-[12px] text-faint">
        {item.title}
      </figcaption>
    </figure>
  );
}
