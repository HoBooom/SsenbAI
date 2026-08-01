"use client";

import { useEffect, useId, useRef, useState } from "react";
import type { VizItem } from "@/lib/types";

/**
 * 자체 호스팅 폰트 파일 — `@font-face`의 `src`와 CSP `font-src`가 **여기 한 곳에서**
 * 파생된다(contracts/viz-sandbox-csp.md §6-3: 두 값을 따로 적으면 반드시 어긋난다).
 */
const FONT_FILE = "/fonts/PretendardVariable.woff2";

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
function injectedHead(): string {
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
    // font-display:swap — block(최대 3s 투명)은 초기 로딩을 빈 도표처럼 보이게 한다.
    `@font-face{font-family:'Pretendard';` +
    `src:url('${origin}${FONT_FILE}') format('woff2');` +
    `font-weight:400 700;font-style:normal;font-display:swap;}` +
    `:root{${decls}${fontUi ? `--font-ui:${fontUi};` : ""}}` +
    // 자산 `:root`(0,1,0)를 이기는 특이성(0,2,0) — 계약 §4.4. 폰트 토큰만 덮어쓴다.
    `:root:root{--viz-font:${VIZ_FONT_STACK};` +
    `--font-ui:${VIZ_FONT_STACK};--font-sans:${VIZ_FONT_STACK};}` +
    `</style>`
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

const MIN_FRAME_HEIGHT = 120;
const MAX_FRAME_HEIGHT = 5000;

/**
 * opaque-origin iframe 안에서 실제 body 높이를 부모로 알린다.
 * documentElement.scrollHeight는 최소값이 현재 iframe viewport라 초기 힌트의 빈 공간을
 * 자기 자신으로 재보고한다. 그래서 저작 콘텐츠가 놓인 body를 우선 측정한다.
 */
function resizeReporter(token: string): string {
  const safeToken = JSON.stringify(token);
  return `<script>(function(){
    var TOKEN=${safeToken},last=0;
    function report(){
      var d=document.documentElement,b=document.body;
      var h=Math.ceil(b?Math.max(b.scrollHeight,b.offsetHeight):Math.max(d.scrollHeight,d.offsetHeight));
      if(h&&h!==last){last=h;parent.postMessage({type:"ssenbai:viz-height",token:TOKEN,height:h},"*");}
    }
    function schedule(){requestAnimationFrame(function(){requestAnimationFrame(report);});}
    addEventListener("load",schedule);addEventListener("resize",schedule);
    if(typeof ResizeObserver!=="undefined"){
      var ro=new ResizeObserver(schedule);
      if(document.documentElement)ro.observe(document.documentElement);
      if(document.body)ro.observe(document.body);
    }
    if(typeof MutationObserver!=="undefined"&&document.documentElement){
      new MutationObserver(schedule).observe(document.documentElement,{subtree:true,childList:true,attributes:true,characterData:true});
    }
    schedule();setTimeout(schedule,120);setTimeout(schedule,420);setTimeout(schedule,1000);
  })();<\/script>`;
}

function injectResizeReporter(html: string, token: string): string {
  const reporter = resizeReporter(token);
  const closeBody = html.toLowerCase().lastIndexOf("</body>");
  return closeBody >= 0
    ? html.slice(0, closeBody) + reporter + html.slice(closeBody)
    : html + reporter;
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
  const resizeToken = useId();
  // SSR·첫 로딩 중 레이아웃 힌트다. 로드 후에는 iframe body 실측값으로 교체한다.
  const maxH = item.sandbox?.max_height_px ?? 480;
  const [frameHeight, setFrameHeight] = useState(maxH);

  useEffect(() => {
    const el = frameRef.current;
    if (!el) return;
    const next = injectIntoHead(
      injectResizeReporter(html, resizeToken),
      injectedHead()
    );
    if (el.srcdoc !== next) el.srcdoc = next;
    setFrameHeight(maxH);
  }, [html, maxH, resizeToken]);

  useEffect(() => {
    function onMessage(event: MessageEvent) {
      if (event.source !== frameRef.current?.contentWindow) return;
      const data = event.data as
        | { type?: unknown; token?: unknown; height?: unknown }
        | null;
      if (
        !data ||
        data.type !== "ssenbai:viz-height" ||
        data.token !== resizeToken ||
        typeof data.height !== "number" ||
        !Number.isFinite(data.height)
      ) {
        return;
      }
      const next = Math.min(
        MAX_FRAME_HEIGHT,
        Math.max(MIN_FRAME_HEIGHT, Math.ceil(data.height) + 2)
      );
      setFrameHeight((current) => (current === next ? current : next));
    }

    window.addEventListener("message", onMessage);
    return () => window.removeEventListener("message", onMessage);
  }, [resizeToken]);

  return (
    <figure className="my-5 ml-0 mr-0">
      <iframe
        ref={frameRef}
        title={item.title}
        // allow-same-origin 영구 금지 — allow-scripts와 함께 쓰면 샌드박스가 무력화된다.
        // 자산의 sandbox.iframe_attrs는 읽지 않는다(계약 §5).
        sandbox="allow-scripts"
        style={{ height: `${frameHeight}px` }}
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
