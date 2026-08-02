"use client";

import { Children, isValidElement, type ReactNode } from "react";
import { PyCode } from "@/components/notebook/PyCode";

/**
 * 산문(markdown) 안 fenced 코드 블록 렌더러 (2026-07-23, 가독성 개선).
 *
 * 기존에는 `.concept-prose code` 인라인 칩 스타일이 블록 코드에도 적용돼
 * 줄마다 회색 조각이 이어지는 모습이었다. 언어별로 세 표현으로 나눈다:
 *
 *  - 코드류(python·sql·yaml·json·markdown·dotenv·gitignore …) → **IDE 카드**:
 *    크림 코드 표면 + 슬림 타이틀 바(신호등 점 + 언어 라벨). 파이썬은 PyCode
 *    (문법 하이라이트 + 미니 사전 클릭)로 그린다.
 *  - text·무지정·http(로그·기대 출력·파일 트리·프롬프트) → **터미널 카드**:
 *    잉크 다크 배경 + 밝은 모노 텍스트. "실행 화면을 보고 있다"는 감각.
 *  - diff → IDE 카드 + 라인 틴트(+ 초록 / − 빨강 / @@·헤더 뮤트).
 *
 * Paper & Ink: 곡률은 rounded-slot(3px), 원형은 신호등 점만 허용(상태 점 관례).
 */

const CODE_LANGS = new Set([
  "python", "py", "sql", "yaml", "yml", "json", "markdown", "md", "dotenv",
  "gitignore", "toml", "ini", "bash", "sh", "shell", "csv",
]);

/** react-markdown pre 오버라이드 진입점 — <pre><code className="language-x">…</code></pre> 해체 */
export function FencedPre({ children }: { children?: ReactNode }) {
  let lang = "";
  let code = "";
  if (isValidElement(children)) {
    const props = children.props as { className?: string; children?: ReactNode };
    lang = /language-([\w-]+)/.exec(props.className ?? "")?.[1]?.toLowerCase() ?? "";
    code = String(props.children ?? "");
  } else {
    code = String(children ?? "");
  }
  return <FencedCodeBlock lang={lang} code={code.replace(/\n$/, "")} />;
}

export function FencedCodeBlock({ lang, code }: { lang: string; code: string }) {
  if (lang === "diff") return <DiffCard code={code} />;
  if (CODE_LANGS.has(lang)) return <IdeCard lang={lang} code={code} />;
  return <TerminalCard lang={lang} code={code} />;
}

/**
 * AI에게 건넨 프롬프트 문단 — 실제 CLI에 한 줄을 입력하는 장면처럼 렌더한다.
 * 첫 자식(`prompt >`)은 고정 프롬프트 기호, 나머지는 줄바꿈 가능한 입력문이다.
 */
export function PromptCliCard({ children }: { children?: ReactNode }) {
  const [marker, ...prompt] = Children.toArray(children);

  return (
    <figure
      aria-label="AI CLI 프롬프트"
      className="ssb-prompt-cli my-4 overflow-hidden rounded-slot border border-[#26251F] bg-[#2F2E2B]"
    >
      <TitleBar label="AI CLI" dark />
      <div className="grid grid-cols-[max-content_minmax(0,1fr)] items-start gap-x-2.5 px-3.5 py-3 font-mono text-[13px] leading-[1.7] text-[#E9E7E2]">
        <span className="select-none whitespace-nowrap">{marker}</span>
        <span className="min-w-0 whitespace-normal break-keep">{prompt}</span>
      </div>
    </figure>
  );
}

/** 슬림 타이틀 바 — 신호등 점 3개 + 우측 라벨. tone에 따라 밝음/어둠. */
function TitleBar({ label, dark = false }: { label: string; dark?: boolean }) {
  return (
    <div
      className={`flex h-[26px] items-center gap-[5px] border-b px-3 ${
        dark ? "border-[#1E1D1B] bg-[#26251F]" : "border-hairline bg-surface-muted"
      }`}
    >
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          aria-hidden
          className={`inline-block h-[8px] w-[8px] rounded-full ${
            dark ? "bg-[#4E4C47]" : "bg-border-input"
          }`}
        />
      ))}
      <span
        className={`ml-auto font-mono text-[10.5px] leading-none ${
          dark ? "text-[#8F8D88]" : "text-faint"
        }`}
      >
        {label}
      </span>
    </div>
  );
}

/** IDE 카드 — 파이썬은 PyCode(하이라이트·사전), 그 외 언어는 맨 모노. */
function IdeCard({ lang, code }: { lang: string; code: string }) {
  const isPy = lang === "python" || lang === "py";
  return (
    <div className="ssb-fenced my-4 overflow-hidden rounded-slot border border-muted bg-surface-code">
      <TitleBar label={isPy ? "python" : lang} />
      <div className="ssb-scroll overflow-x-auto px-3.5 py-3">
        {isPy ? (
          <PyCode code={code} />
        ) : (
          <pre className="m-0 whitespace-pre font-mono text-[12.5px] leading-relaxed text-ink">
            {code}
          </pre>
        )}
      </div>
    </div>
  );
}

/** 터미널 카드 — 로그·기대 출력·파일 트리·프롬프트(text·무지정·http). */
function TerminalCard({ lang, code }: { lang: string; code: string }) {
  return (
    <div className="ssb-fenced my-4 overflow-hidden rounded-slot border border-[#26251F] bg-[#2F2E2B]">
      <TitleBar label={lang || "text"} dark />
      <pre className="ssb-scroll m-0 overflow-x-auto whitespace-pre px-3.5 py-3 font-mono text-[12.5px] leading-relaxed text-[#E9E7E2]">
        {code}
      </pre>
    </div>
  );
}

/** diff 카드 — 라인 단위 ± 틴트. IDE 카드와 같은 프레임 문법. */
function DiffCard({ code }: { code: string }) {
  const lines = code.split("\n");
  return (
    <div className="ssb-fenced my-4 overflow-hidden rounded-slot border border-muted bg-surface-code">
      <TitleBar label="diff" />
      <div className="ssb-scroll overflow-x-auto py-2">
        <pre className="m-0 min-w-max font-mono text-[12.5px] leading-relaxed">
          {lines.map((line, i) => {
            const kind = line.startsWith("+++") || line.startsWith("---")
              ? "meta"
              : line.startsWith("@@")
                ? "hunk"
                : line.startsWith("+")
                  ? "add"
                  : line.startsWith("-")
                    ? "del"
                    : "ctx";
            const cls =
              kind === "add"
                ? "bg-[#E4F2EA] text-[#0F6E4F]"
                : kind === "del"
                  ? "bg-err-surface text-err"
                  : kind === "hunk" || kind === "meta"
                    ? "text-faint"
                    : "text-ink";
            return (
              <div key={i} className={`px-3.5 ${cls}`}>
                {line || " "}
              </div>
            );
          })}
        </pre>
      </div>
    </div>
  );
}
