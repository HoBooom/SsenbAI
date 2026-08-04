"use client";

import { useEffect, useRef } from "react";
import type { VizItem } from "@/lib/types";

/**
 * 자체 호스팅 폰트 파일 — `@font-face`의 `src`와 CSP `font-src`가 **여기 한 곳에서**
 * 파생된다(contracts/viz-sandbox-csp.md §6-3: 두 값을 따로 적으면 반드시 어긋난다).
 */
const FONT_FILE = "/fonts/PretendardVariable.woff2";

const VIZ_FRAME_SCOPE = "ssenbai.viz-frame";
const VIZ_FRAME_VERSION = 1;
const VIZ_FRAME_HEIGHT_KIND = "height";
const DEFAULT_FRAME_HEIGHT = 480;
const MIN_FRAME_HEIGHT = 120;
const MAX_FRAME_HEIGHT = 1600;

/**
 * iframe 안에서 강제하는 결정론 폰트 스택.
 *
 * 자산의 `--viz-font`는 `'Inter','Pretendard',…`인데 **Inter는 자체 호스팅분이 없다**
 * (부모 문서만 Google Fonts <link>로 받는다 — layout.tsx). opaque origin iframe은 부모의
 * 웹폰트를 상속받지 못하므로, Inter를 그대로 두면 "Inter가 로컬에 깔린 기기 = Inter,
 * 아닌 기기 = Pretendard"로 렌더가 갈린다. 그래서 iframe 안에서는 Inter를 빼고
 * **웹폰트로 보장 가능한 Pretendard를 1순위로 고정**한다(Pretendard의 라틴은 Inter 파생이라
 * 부모 본문과의 시각 차이가 작다). Inter를 자체 호스팅하게 되면 이 상수만 되돌리면 된다.
 */
const VIZ_FONT_STACK =
  "'Pretendard',-apple-system,BlinkMacSystemFont,system-ui,sans-serif";

/**
 * 부모 페이지의 디자인 토큰(CSS 커스텀 속성)을 iframe 문서에 주입한다
 * (content-schema §6 — sandbox iframe은 same-origin이 아니라 상속이 안 되므로
 * 주입 블록을 srcDoc `<head>` 안에 붙인다. 에셋은 var(--token, 폴백)로 소비).
 *
 * 주의: 색상 토큰(`--color-*`) 주입은 자산 122건이 `--viz-*`를 자기 `:root`에 하드코딩해
 * 사실상 무효다(계약 §8-2). 그 정리는 디자인 결정이 걸린 **별건**이라 여기서 손대지 않는다 —
 * 이 파일의 폰트 블록만 자산 `:root`를 이기도록 특이성을 올린다(계약 §4.4).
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

/**
 * 렌더러가 **단독 소유**하는 유효 CSP (계약 §2 (b) · §3.1).
 *
 * 자산의 `sandbox.csp`(136건)는 **읽지 않는다** — 집행된 적 없는 미검증 입력이고,
 * 좁힘의 실이익이 0으로 실측됐다. 필드는 deprecated로 남아 있을 뿐이다.
 *
 * `font-src`에 `'self'`를 쓰면 안 된다: `sandbox="allow-scripts"`(no allow-same-origin) +
 * srcDoc이라 문서 오리진이 **opaque(null)**이고, `'self'`는 아무것도 매칭하지 않는다(계약 §3.3).
 * 반드시 절대 오리진을 적는다.
 */
function baseCsp(origin: string): string {
  return [
    "default-src 'none'",
    // v3.1 migration assets may embed committed raster frames as data URLs.
    // Keep the exception image-only: scripts, frames, media, and network fetches
    // still fall back to default-src 'none'.
    "img-src data:",
    "script-src 'unsafe-inline'",
    "style-src 'unsafe-inline'",
    `font-src ${origin}`,
  ].join("; ");
}

/**
 * srcDoc `<head>` 최상단에 넣을 블록: CSP meta → @font-face → 토큰.
 *
 * 서버에서는 계산할 수 없다 — 색상 토큰이 `getComputedStyle`을 요구하고, 절대 오리진도
 * 서버에서는 알 수 없다(배포 오리진을 env로 이중 관리하면 실제 오리진과 어긋날 때 폰트가
 * 조용히 죽는다). 그래서 srcDoc은 **prop이 아니라 마운트 후 ref로 주입**한다 — 아래
 * `VisualizationFrame` 주석 참조.
 */
function autoHeightBridge(
  channel: string,
  parentOrigin: string,
  maxHeight: number,
): string {
  const serializedChannel = JSON.stringify(channel);
  const serializedParentOrigin = JSON.stringify(parentOrigin);

  return (
    `<script>(function(){` +
    `"use strict";` +
    `var channel=${serializedChannel};` +
    `var parentOrigin=${serializedParentOrigin};` +
    `var maxHeight=${JSON.stringify(maxHeight)};` +
    `var frame=0,lastHeight=-1,resizeObserver=null,mutationObserver=null,stopped=false;` +
    `function measure(){` +
    `frame=0;` +
    `var body=document.body;if(!body)return;` +
    // Measure the asset at its authored size, then uniformly scale the whole composition.
    // A transform preserves the asset's proportions and interactive hit targets without
    // changing layout dimensions, so ResizeObserver does not oscillate between two sizes.
    `body.style.transform="none";` +
    // documentElement.scrollHeight intentionally is not a candidate: it includes the current
    // viewport and would prevent a tall fallback iframe from ever shrinking (contract §5.4).
    `var rect=body.getBoundingClientRect();` +
    `var bottom=rect.bottom+(window.scrollY||window.pageYOffset||0);` +
    `var right=rect.right+(window.scrollX||window.pageXOffset||0);` +
    `var naturalHeight=Math.ceil(Math.max(body.scrollHeight,bottom)+1);` +
    `var naturalWidth=Math.ceil(Math.max(body.scrollWidth,right));` +
    `var viewportWidth=Math.max(1,document.documentElement.clientWidth);` +
    `var scale=Math.min(1,viewportWidth/naturalWidth,maxHeight/naturalHeight);` +
    `if(!Number.isFinite(scale)||scale<=0)scale=1;` +
    `body.style.transform="scale("+scale+")";` +
    `var height=Math.ceil(naturalHeight*scale);` +
    `if(!Number.isFinite(height)||height<=0||height===lastHeight)return;` +
    `lastHeight=height;` +
    `parent.postMessage({scope:"${VIZ_FRAME_SCOPE}",version:${VIZ_FRAME_VERSION},` +
    `kind:"${VIZ_FRAME_HEIGHT_KIND}",channel:channel,height:height},parentOrigin);` +
    `}` +
    `function schedule(){if(stopped||frame)return;frame=requestAnimationFrame(measure);}` +
    `function start(){` +
    `if(stopped)return;` +
    `schedule();` +
    `if(typeof ResizeObserver==="function") {` +
    `resizeObserver=new ResizeObserver(schedule);` +
    `resizeObserver.observe(document.body);resizeObserver.observe(document.documentElement);` +
    `}` +
    `if(typeof MutationObserver==="function") {` +
    `mutationObserver=new MutationObserver(schedule);` +
    `mutationObserver.observe(document.body,{subtree:true,childList:true,characterData:true,` +
    // Inline geometry changes are covered by ResizeObserver. Excluding `style` also keeps
    // this bridge's own body transform from scheduling an endless re-measure loop.
    `attributes:true,attributeFilter:["class","hidden"]});` +
    `}` +
    `window.addEventListener("resize",schedule);` +
    `if(document.fonts){` +
    `document.fonts.ready.then(schedule).catch(function(){});` +
    `if(typeof document.fonts.addEventListener==="function")` +
    `document.fonts.addEventListener("loadingdone",schedule);` +
    `}` +
    `}` +
    `function stop(){` +
    `stopped=true;` +
    `if(frame)cancelAnimationFrame(frame);` +
    `if(resizeObserver)resizeObserver.disconnect();` +
    `if(mutationObserver)mutationObserver.disconnect();` +
    `window.removeEventListener("load",schedule);` +
    `window.removeEventListener("resize",schedule);` +
    `if(document.fonts&&typeof document.fonts.removeEventListener==="function")` +
    `document.fonts.removeEventListener("loadingdone",schedule);` +
    `}` +
    `window.addEventListener("load",schedule);` +
    `window.addEventListener("unload",stop,{once:true});` +
    `if(document.readyState==="loading")` +
    `document.addEventListener("DOMContentLoaded",start,{once:true});else start();` +
    `})();</script>`
  );
}

function injectedHead(channel: string, maxHeight: number): string {
  if (typeof window === "undefined") return "";

  const origin = window.location.origin;
  const cs = getComputedStyle(document.documentElement);
  const decls = INJECT_TOKENS.map((t) => {
    const v = cs.getPropertyValue(t).trim();
    return v ? `${t}:${v};` : "";
  }).join("");
  // 에셋 관례상 --font-ui를 쓰므로 --font-sans를 별칭으로도 제공
  const fontUi = cs.getPropertyValue("--font-sans").trim();

  return (
    // CSP는 문서에서 가장 먼저 파싱돼야 한다(계약 §3.2).
    `<meta http-equiv="Content-Security-Policy" content="${baseCsp(origin)}">` +
    `<style>` +
    // opaque origin 문서는 부모의 @font-face를 상속받지 못한다 → 여기서 직접 선언한다.
    // font-display:swap — 첫 높이 보고 전에 block(최대 3s 투명)이 빈 도표로 보이지 않게 한다.
    `@font-face{font-family:'Pretendard';` +
    `src:url('${origin}${FONT_FILE}') format('woff2');` +
    `font-weight:400 700;font-style:normal;font-display:swap;}` +
    `:root{${decls}${fontUi ? `--font-ui:${fontUi};` : ""}}` +
    // 자산 `:root`(0,1,0)를 이기는 특이성(0,2,0) — 계약 §4.4. 폰트 토큰만 덮어쓴다.
    `:root:root{--viz-font:${VIZ_FONT_STACK};` +
    `--font-ui:${VIZ_FONT_STACK};--font-sans:${VIZ_FONT_STACK};}` +
    // The bridge scales an oversized composition as one canvas. Hide the untransformed
    // layout overflow so the iframe never adds nested scrollbars or clips only one axis.
    `html{overflow:hidden;}body{transform-origin:top left;}` +
    `</style>` +
    autoHeightBridge(channel, origin, maxHeight)
  );
}

const HEAD_OPEN = /<head(\s[^>]*)?>/i;

/**
 * 주입 블록을 자산 문서의 `<head>` 안쪽 최상단에 넣는다.
 *
 * 문자열 앞에 그냥 붙이면 `<!DOCTYPE html>`보다 앞에 놓여 (1) CSP meta가 head 밖이 되고
 * (2) DOCTYPE이 무시돼 문서가 **quirks mode**로 파싱된다(계약 §3.2).
 */
function injectIntoHead(html: string, block: string): string {
  if (!block) return html;
  const m = HEAD_OPEN.exec(html);
  if (!m) return block + html; // <head> 없는 조각 자산 — 완전문서 전제가 깨진 경우의 폴백
  const at = m.index + m[0].length;
  return html.slice(0, at) + block + html.slice(at);
}

function normalizedFrameHeight(value: number | undefined): number {
  if (typeof value !== "number" || !Number.isFinite(value) || value <= 0) {
    return DEFAULT_FRAME_HEIGHT;
  }
  return Math.min(MAX_FRAME_HEIGHT, Math.max(MIN_FRAME_HEIGHT, value));
}

function createFrameChannel(): string {
  if (typeof crypto.randomUUID === "function") return crypto.randomUUID();

  const bytes = new Uint8Array(16);
  crypto.getRandomValues(bytes);
  return Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0")).join("");
}

/**
 * self-contained 시각화 HTML을 sandbox iframe(srcDoc)으로 렌더.
 *
 * **srcDoc을 prop으로 넘기지 않고 마운트 후 ref로 넣는 이유**(2026-07-30 실측):
 * 주입 블록은 서버에서 계산할 수 없어(`getComputedStyle`·`location.origin`) 서버와
 * 클라이언트의 srcDoc 문자열이 달라진다. React는 하이드레이션 시 이런 속성 불일치를
 * **패치하지 않는다** — 콘솔 원문 "some attributes … didn't match … This won't be patched up".
 * 그래서 prop 방식에서는 SSR된 페이지의 iframe이 **주입 없는 원본 HTML로 굳어 버린다**
 * (기존 토큰 주입이 SSR 경로에서 한 번도 적용되지 않던 원인 — 계약 §8-2의 특이성 문제와
 * 별개의 두 번째 원인이다). ref로 넣으면 실제 로드되는 문서가 항상 주입본이 된다.
 */
export function VisualizationFrame({ item, html }: { item: VizItem; html: string }) {
  const frameRef = useRef<HTMLIFrameElement>(null);
  // 채널은 **컴포넌트 인스턴스마다 하나**로 고정한다. 이펙트가 다시 실행될 때마다 새
  // 채널을 뽑으면, 이미 이전 채널로 로드된 문서가 보내는 높이를 새 listener가 남의
  // 것으로 보고 버린다 — iframe이 폴백 높이에 멈춘 채 안쪽만 스크롤되는 증상이 된다
  // (2026-08-04 실측: 열자마자 화면에 보이는 모달 안 iframe에서 재현).
  const channelRef = useRef<string | null>(null);
  if (channelRef.current === null) channelRef.current = createFrameChannel();
  // 첫 보고 전/브리지 실패 시 폴백이자, 자산이 페이지를 장악하지 못하게 하는 안전 상한이다.
  const maxH = normalizedFrameHeight(item.sandbox?.max_height_px);

  useEffect(() => {
    const el = frameRef.current;
    if (!el) return;

    const channel = channelRef.current!;
    // 새 문서가 첫 높이를 보고하기 전에는 폴백을 쓴다. 상한(maxH)을 그대로 쓰면 안 된다 —
    // `max_height_px`는 **모바일 세로 스택까지 담는 천장**(최대 1360px)이라, 데스크톱에서
    // 실제 600px대인 자산이 잠깐 화면 하나만큼 빈 상자로 떴다가 줄어든다. 늘어나는 편이
    // 줄어드는 편보다 덜 튀므로 첫 높이는 DEFAULT_FRAME_HEIGHT로 낮춰 잡는다.
    let appliedHeight = Math.min(maxH, DEFAULT_FRAME_HEIGHT);

    el.style.height = `${appliedHeight}px`;

    const onMessage = (event: MessageEvent<unknown>) => {
      if (event.source !== el.contentWindow || event.origin !== "null") return;
      if (typeof event.data !== "object" || event.data === null) return;

      const data = event.data as Record<string, unknown>;
      if (
        data.scope !== VIZ_FRAME_SCOPE ||
        data.version !== VIZ_FRAME_VERSION ||
        data.kind !== VIZ_FRAME_HEIGHT_KIND ||
        data.channel !== channel ||
        typeof data.height !== "number" ||
        !Number.isFinite(data.height) ||
        data.height <= 0
      ) {
        return;
      }

      const nextHeight = Math.min(
        maxH,
        Math.max(MIN_FRAME_HEIGHT, Math.ceil(data.height)),
      );
      if (Math.abs(nextHeight - appliedHeight) < 1) return;

      appliedHeight = nextHeight;
      el.style.height = `${nextHeight}px`;
    };

    // 이전 srcDoc의 지연 메시지를 받지 않도록 listener를 먼저 붙인다. 채널이 인스턴스
    // 고정이므로 같은 문서를 다시 넣을 필요는 없다(에셋이 바뀌면 문자열이 달라진다).
    window.addEventListener("message", onMessage);
    const next = injectIntoHead(html, injectedHead(channel, maxH));
    if (el.srcdoc !== next) el.srcdoc = next;

    return () => {
      window.removeEventListener("message", onMessage);
    };
  }, [html, maxH]);

  return (
    <figure className="my-5 ml-0 mr-0">
      <iframe
        ref={frameRef}
        title={item.title}
        // allow-same-origin 영구 금지 — allow-scripts와 함께 쓰면 샌드박스가 무력화된다.
        // 자산의 sandbox.iframe_attrs는 읽지 않는다(계약 §5).
        sandbox="allow-scripts"
        // content-box로 CSS height를 iframe viewport 높이와 일치시킨다(테두리는 바깥에 더해짐).
        // 같은 이유로 width:100%를 그대로 쓰면 좌우 1px border가 부모보다 2px 넘친다.
        // 콘텐츠 폭에서 border를 빼 외곽 폭이 정확히 부모의 100%가 되게 한다.
        style={{
          height: `${Math.min(maxH, DEFAULT_FRAME_HEIGHT)}px`,
          width: "calc(100% - 2px)",
          boxSizing: "content-box",
        }}
        className="block max-w-full rounded-lg border border-hairline bg-canvas"
        loading="lazy"
        referrerPolicy="no-referrer"
      />
      <figcaption className="mt-1.5 text-center text-[12px] text-faint">
        {item.title}
      </figcaption>
    </figure>
  );
}
