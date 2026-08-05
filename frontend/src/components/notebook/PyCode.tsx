"use client";

import { useEffect, useId, useMemo, useState, type ReactNode } from "react";
import {
  parseImportAliases,
  resolveBare,
  resolveDotted,
  resolveImportPath,
  resolveKwarg,
  resolveMethod,
  type ApiDictionaryEntry,
  type Dicts,
} from "@/lib/code-dictionary";
import { useCodeDicts } from "@/lib/code-dictionary/store";
import { DictPopover, type DictTarget } from "./DictPopover";
import { ClickIcon } from "@/components/ui/ClickIcon";

const KEYWORDS = new Set([
  "import", "from", "as", "def", "class", "return", "for", "in", "if", "elif",
  "else", "while", "with", "not", "and", "or", "is", "None", "True", "False",
  "lambda", "pass", "break", "continue", "global", "try", "except", "finally",
  "raise", "yield", "assert", "del", "super",
]);

const BUILTINS = new Set([
  "print", "range", "len", "zip", "open", "int", "float", "str", "list", "dict",
  "set", "tuple", "enumerate", "map", "round", "next", "iter", "super",
]);

/**
 * 그룹: 1 주석 · 2 문자열(트리플 쿼트 우선 — 독스트링 내부가 word로 쪼개지던
 * 버그 수정) · 3 dotted-path(np.linalg.norm, v.reshape) · 4 단일 word · 5 기타 1문자.
 * 주석/문자열이 항상 먼저 매치되므로 그 내부 토큰은 구조적으로 클릭 불가.
 */
const TOKEN_RE =
  /(#[^\n]*)|('''[\s\S]*?'''|"""[\s\S]*?"""|'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*")|([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+)|(\b[A-Za-z_]\w*\b)|([\s\S])/g;

type Tok =
  | { t: "plain" | "comment" | "string" | "keyword" | "builtin"; text: string }
  /**
   * 사전에 있는 토큰 — 클릭 시 미니 사전 팝오버.
   * cls는 클릭 가능해진 뒤에도 유지할 구문 색(키워드·빌트인).
   */
  | { t: "dict"; text: string; target: DictTarget; cls?: "keyword" | "builtin" };

/**
 * import 문 파싱 상태 — 한 줄 안에서만 유효하다(줄바꿈에서 off로 초기화).
 * `import numpy as np` / `from torch.utils.data import DataLoader as DL`처럼
 * 모듈 경로와 별칭까지 클릭 가능하게 만들려고 별도 상태로 훑는다.
 */
type ImportState = {
  /**
   * off = import 문 밖 · module = 모듈 경로 대기 · names = from-import 이름 대기
   * · alias = 별칭 대기 · idle = import 문 안이지만 대기 중인 자리 없음
   */
  mode: "off" | "module" | "names" | "alias" | "idle";
  /** from 절로 시작했는가 */
  fromMode: boolean;
  /** from에서 확정된 모듈 경로 */
  module?: string;
  /** 직전에 해석된 엔트리 — 별칭 토큰이 물려받는다 */
  lastEntry?: ApiDictionaryEntry | null;
};

/** 사용 집계 대상 루트인가 — 라이브러리/모듈 엔트리가 사전에 있는 경우만. */
function usageRootOf(dicts: Dicts, entry: ApiDictionaryEntry): string | null {
  const root = entry.key.split(".")[0];
  if (root === entry.key) return null; // 루트 자신은 "사용"이 아님
  const rootEntry = dicts.api.get(root);
  return rootEntry && (rootEntry.kind === "library" || rootEntry.kind === "module")
    ? root
    : null;
}

/**
 * 코드 → 토큰 목록(순수 함수). 미니 사전 해석 포함:
 * - dotted-path: alias 정규화 후 최장 접두 매치, 잔여 세그먼트는 메소드 색인 조회
 * - kwarg: 괄호 스택으로 "사전에 있는 함수 호출 내부"일 때만 파라미터 클릭 활성
 * - import 문: 모듈 경로·별칭·from-import 이름을 라이브러리 항목으로 연결
 *
 * 라이브러리/모듈 항목에는 이 코드에서 실제로 쓰인 API 목록(usage)을 붙인다 —
 * "왜 import 했는가"에 그 코드 고유의 답을 주기 위해서다.
 */
function lex(code: string, dicts: Dicts): Tok[] {
  const alias = parseImportAliases(code);
  const toks: Tok[] = [];

  /** 사전 매치 함수 토큰 직후 `(`가 오면 그 함수 키를 스택에 올린다. */
  const callStack: (string | null)[] = [];
  let pendingCallKey: string | null | undefined; // undefined = 호출 후보 아님
  let lastSigChar = ""; // 직전 유의미 문자(공백 제외) — kwarg 판정용
  /** import 문 파싱 상태(재대입 없이 필드만 갱신 — 줄바꿈에서 off로 초기화) */
  const imp: ImportState = { mode: "off", fromMode: false };

  /** 이 코드에서 쓰인 라이브러리 API(등장 순·중복 제거) */
  const used: ApiDictionaryEntry[] = [];
  const usedKeys = new Set<string>();
  /** 엔트리 키 → 코드가 실제로 쓴 별칭("numpy" → "np") */
  const aliasOf = new Map<string, string>();

  const push = (tok: Tok) => toks.push(tok);
  /** 토큰 뒤(공백 허용)에 `(`가 따라오는가 — 호출 판정 */
  const isCallAhead = (from: number) => /^[ \t]*\(/.test(code.slice(from));
  /** 토큰 뒤가 `=`(비교 `==` 제외)인가 — kwarg 판정 */
  const isKwargAhead = (from: number) => /^[ \t]*=(?!=)/.test(code.slice(from));

  /** 사전 매치 토큰 push + 사용 집계 */
  const pushEntry = (text: string, entry: ApiDictionaryEntry, cls?: "keyword" | "builtin") => {
    push({ t: "dict", text, target: { type: "entry", entry }, cls });
    if (imp.mode === "off" && usageRootOf(dicts, entry) && !usedKeys.has(entry.key)) {
      usedKeys.add(entry.key);
      used.push(entry);
    }
  };

  /** import 문 안의 식별자 토큰(모듈 경로·이름·별칭) 처리 */
  const handleImportToken = (text: string) => {
    if (imp.mode === "alias") {
      const entry = imp.lastEntry ?? null;
      if (entry) {
        aliasOf.set(entry.key, text);
        pushEntry(text, entry);
      } else {
        push({ t: "plain", text });
      }
      imp.mode = imp.fromMode ? "names" : "idle";
      return;
    }
    if (imp.mode === "module") {
      const entry = resolveImportPath(dicts, text);
      imp.module = text;
      imp.lastEntry = entry;
      imp.mode = "idle"; // 이후엔 as만 의미가 있다(from이면 import 키워드가 names로 전환)
      if (entry) pushEntry(text, entry);
      else push({ t: "plain", text });
      return;
    }
    if (imp.mode === "names") {
      const full = imp.module ? `${imp.module}.${text}` : text;
      const entry = dicts.api.get(full) ?? null;
      imp.lastEntry = entry;
      if (entry) pushEntry(text, entry);
      else push({ t: "plain", text });
      return;
    }
    push({ t: "plain", text });
  };

  let m: RegExpExecArray | null;
  TOKEN_RE.lastIndex = 0;
  while ((m = TOKEN_RE.exec(code)) !== null) {
    const [, comment, str, dotted, word, other] = m;
    const after = TOKEN_RE.lastIndex;

    if (comment) {
      push({ t: "comment", text: comment });
    } else if (str) {
      push({ t: "string", text: str });
      lastSigChar = "s";
      pendingCallKey = undefined;
    } else if (dotted) {
      if (imp.mode !== "off") {
        handleImportToken(dotted);
      } else {
        const parts = resolveDotted(dicts, alias, dotted);
        for (const p of parts) {
          if (p.entry) pushEntry(p.text, p.entry);
          else push({ t: "plain", text: p.text });
        }
        // 호출 판정 — 마지막 세그먼트의 엔트리가 호출 대상
        const last = parts[parts.length - 1];
        pendingCallKey = isCallAhead(after) ? (last.entry?.key ?? null) : undefined;
      }
      lastSigChar = "w";
    } else if (word) {
      if (KEYWORDS.has(word)) {
        // import 문 상태 전이 — 키워드 자체도 사전에 있으면 클릭 가능
        if (word === "from") {
          imp.mode = "module";
          imp.fromMode = true;
          imp.module = undefined;
          imp.lastEntry = null;
        } else if (word === "import") {
          // `from X import ...`면 이름 대기로, 단독 import면 모듈 경로 대기로
          imp.mode = imp.fromMode ? "names" : "module";
        } else if (imp.mode !== "off" && word === "as") {
          imp.mode = "alias";
        }

        const entry = resolveBare(dicts, alias, word);
        if (entry) push({ t: "dict", text: word, target: { type: "entry", entry }, cls: "keyword" });
        else push({ t: "keyword", text: word });
        pendingCallKey = undefined;
      } else if (imp.mode !== "off") {
        handleImportToken(word);
      } else if (BUILTINS.has(word)) {
        // 사전에 등록된 내장 함수(len·print 등)는 클릭 가능한 사전 토큰으로,
        // 그 외(커버 안 된 나머지 builtins)는 기존처럼 보라색 무장식 표시로.
        // 클릭 가능해져도 빌트인 색은 유지한다(cls).
        const entry = resolveBare(dicts, alias, word);
        if (entry) push({ t: "dict", text: word, target: { type: "entry", entry }, cls: "builtin" });
        else push({ t: "builtin", text: word });
        pendingCallKey = isCallAhead(after) ? (entry?.key ?? null) : undefined;
      } else if (lastSigChar === ".") {
        // 호출 결과 체이닝 메소드 — `np.arange(12).reshape(…)`의 `.reshape`처럼
        // `)` 뒤의 `.`로 단절되어 dotted 토큰에 못 들어온 메소드/속성명
        const entry = resolveMethod(dicts, alias, word);
        if (entry) pushEntry(word, entry);
        else push({ t: "plain", text: word });
        pendingCallKey = isCallAhead(after) ? (entry?.key ?? null) : undefined;
      } else {
        // kwarg: 사전 매치 함수 호출 내부 + 직전이 `(`/`,` + 직후가 `=`(비교 제외)
        const top = callStack.length ? callStack[callStack.length - 1] : undefined;
        if (
          top != null &&
          (lastSigChar === "(" || lastSigChar === ",") &&
          isKwargAhead(after)
        ) {
          const resolved = resolveKwarg(dicts, top, word);
          if (resolved) push({ t: "dict", text: word, target: resolved });
          else push({ t: "plain", text: word });
          pendingCallKey = undefined;
        } else {
          const entry = resolveBare(dicts, alias, word);
          if (entry) pushEntry(word, entry);
          else push({ t: "plain", text: word });
          pendingCallKey = isCallAhead(after) ? (entry?.key ?? null) : undefined;
        }
      }
      lastSigChar = "w";
    } else if (other) {
      push({ t: "plain", text: other });
      if (other === "\n") {
        // import 문은 한 줄로 끝난다
        imp.mode = "off";
        imp.fromMode = false;
        imp.module = undefined;
        imp.lastEntry = null;
        lastSigChar = "";
      } else if (other === "(") {
        callStack.push(pendingCallKey ?? null);
        pendingCallKey = undefined;
        lastSigChar = "(";
      } else if (other === ")") {
        callStack.pop();
        lastSigChar = ")";
      } else if (!/\s/.test(other)) {
        pendingCallKey = undefined;
        lastSigChar = other;
      }
    }
  }

  // 라이브러리/모듈 항목에 "이 코드에서의 사용" 맥락을 붙인다(2차 패스 —
  // 코드 전체를 훑어야 알 수 있으므로 렉싱이 끝난 뒤 채운다).
  return toks.map((tok) => {
    if (tok.t !== "dict" || tok.target.type !== "entry") return tok;
    const { entry } = tok.target;
    if (entry.kind !== "library" && entry.kind !== "module") return tok;
    const prefix = `${entry.key}.`;
    const names = used.filter((e) => e.key.startsWith(prefix)).map((e) => e.displayName);
    if (!names.length && !aliasOf.has(entry.key)) return tok;
    return {
      ...tok,
      target: {
        type: "entry" as const,
        entry,
        usage: { alias: aliasOf.get(entry.key), used: names },
      },
    };
  });
}

/** 이 코드에 클릭 가능한 사전 토큰이 하나라도 있는가 — 힌트 배지 노출 판정용. */
export function hasDictTokens(code: string, dicts: Dicts): boolean {
  return lex(code, dicts).some((t) => t.t === "dict");
}

/**
 * "함수·문법·라이브러리 클릭" 힌트 배지 — 코드 셀에 사전 토큰이 있을 때만 노출.
 * 사람들이 인라인 사전의 존재를 모르는 문제를 해결하려 코드 셀 우상단에 붙인다.
 * pointer-events-none이라 아래 코드 클릭을 가리지 않는다.
 */
export function DictHintBadge({ code, className = "" }: { code: string; className?: string }) {
  const dicts = useCodeDicts();
  const show = useMemo(() => hasDictTokens(code, dicts), [code, dicts]);
  if (!show) return null;
  return (
    <span
      className={`pointer-events-none inline-flex select-none items-center gap-1 rounded-pill border border-primary/50 bg-canvas px-2 py-[3px] text-[10.5px] font-bold text-primary ${className}`}
    >
      <ClickIcon className="h-3 w-3" />
      함수·문법·라이브러리 클릭시 설명이 나옵니다
    </span>
  );
}

/** 연속 plain 토큰 병합(스팬 수 절감) */
function mergePlain(toks: Tok[]): Tok[] {
  const out: Tok[] = [];
  for (const tok of toks) {
    const prev = out[out.length - 1];
    if (tok.t === "plain" && prev?.t === "plain") prev.text += tok.text;
    else out.push(tok.t === "plain" ? { ...tok } : tok);
  }
  return out;
}

/**
 * 하이라이트된 토큰 스팬만 돌려준다(`<pre>` 없음).
 *
 * `CodeSkeleton`은 코드 사이사이에 빈칸 버튼을 끼워 넣어야 해서 자기 `<pre>`를 갖는다.
 * 그 안에서 색을 입히려면 `<pre>`를 두 번 겹치지 않는 조각이 필요하다 — 실습 코드 셀과
 * 같은 lexer를 쓰므로 색 규칙이 갈리지 않는다. 사전 팝오버는 붙이지 않는다(문항에서는
 * 토큰 클릭이 빈칸 클릭과 겹쳐 오조작이 된다).
 */
export function CodeTokens({ code }: { code: string }) {
  const dicts = useCodeDicts();
  const toks = useMemo(() => mergePlain(lex(code, dicts)), [code, dicts]);
  let key = 0;
  return (
    <>
      {toks.map((tok) => (
        <span key={key++} className={syntaxClass(tok)}>
          {tok.text}
        </span>
      ))}
    </>
  );
}

/**
 * 토큰의 구문 색 클래스.
 *
 * 사전에 등록된 키워드·빌트인은 `t: "dict"`로 나오고 구문 색은 `cls`가 들고 있다.
 * `t`만 보면 2026-08-04에 파이썬 키워드·빌트인이 사전에 들어간 순간부터 `import`·
 * `for`·`print`가 통째로 무채색이 됐다 — 실제로 점검 문제의 코드가 실습 셀보다
 * 밋밋하게 보이던 원인이다. 두 자리를 함께 본다.
 */
function syntaxClass(tok: Tok): string | undefined {
  if (tok.t === "dict") return tok.cls ? `tok-${tok.cls}` : undefined;
  return tok.t === "comment" || tok.t === "string" || tok.t === "keyword" || tok.t === "builtin"
    ? `tok-${tok.t}`
    : undefined;
}

/**
 * Read-only syntax-highlighted Python block + 코드 미니 사전.
 * 사전에 등록된 함수/메소드/속성/파라미터 토큰은 클릭 시 설명 팝오버가 뜬다
 * (hover 시에만 밑줄 힌트 — 평소엔 평범한 코드로 보인다).
 * `interactive={false}`면 하이라이팅만(팝오버 내부 예시 등 중첩 방지).
 */
export function PyCode({
  code,
  className = "",
  interactive = true,
}: {
  code: string;
  className?: string;
  interactive?: boolean;
}) {
  const instanceId = useId();
  const dicts = useCodeDicts(); // 정적 사전 + 서버 오버라이드(관리자 편집분)
  const toks = useMemo(() => mergePlain(lex(code, dicts)), [code, dicts]);
  const [open, setOpen] = useState<{
    target: DictTarget;
    rect: { top: number; bottom: number; left: number };
    el: HTMLElement;
  } | null>(null);

  // 페이지당 팝오버 1개 — 다른 PyCode 인스턴스가 열리면 내 것을 닫는다
  useEffect(() => {
    const onOther = (e: Event) => {
      if ((e as CustomEvent).detail !== instanceId) setOpen(null);
    };
    window.addEventListener("ssb-dict-open", onOther);
    return () => window.removeEventListener("ssb-dict-open", onOther);
  }, [instanceId]);

  const openToken = (target: DictTarget, el: HTMLElement) => {
    if (open?.el === el) {
      setOpen(null); // 같은 토큰 재클릭 = 토글 닫기
      return;
    }
    window.dispatchEvent(new CustomEvent("ssb-dict-open", { detail: instanceId }));
    const r = el.getBoundingClientRect();
    setOpen({ target, rect: { top: r.top, bottom: r.bottom, left: r.left }, el });
  };

  let key = 0;
  const nodes: ReactNode[] = toks.map((tok) => {
    if (tok.t === "dict" && interactive) {
      return (
        <button
          key={key++}
          type="button"
          className={tok.cls ? `tok-dict tok-${tok.cls}` : "tok-dict"}
          aria-haspopup="dialog"
          aria-expanded={open?.target === tok.target}
          onClick={(e) => openToken(tok.target, e.currentTarget)}
        >
          {tok.text}
        </button>
      );
    }
    const cls =
      tok.t === "comment" || tok.t === "string" || tok.t === "keyword" || tok.t === "builtin"
        ? `tok-${tok.t}`
        : undefined;
    return (
      <span key={key++} className={cls}>
        {tok.text}
      </span>
    );
  });

  return (
    <>
      <pre
        className={`ssb-scroll m-0 min-w-0 overflow-x-auto whitespace-pre font-mono text-[12.5px] leading-[1.7] text-ink ${className}`}
      >
        <code>{nodes}</code>
      </pre>
      {open && (
        <DictPopover
          key={
            // target 교체 시 팝오버 로컬 상태(편집 초안 등) 리셋
            open.target.type === "entry"
              ? `e:${open.target.entry.key}`
              : `p:${open.target.param?.key ?? open.target.inFunction?.fnEntry.key ?? ""}`
          }
          target={open.target}
          anchorRect={open.rect}
          anchorEl={open.el}
          onClose={() => setOpen(null)}
        />
      )}
    </>
  );
}
