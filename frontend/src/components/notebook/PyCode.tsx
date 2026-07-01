import type { ReactNode } from "react";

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

const TOKEN_RE =
  /(#[^\n]*)|('(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*")|(\b[A-Za-z_][A-Za-z0-9_]*\b)|([\s\S])/g;

/** Lightweight Python highlighter → spans with .tok-* classes (colors live in globals.css). */
function tokenize(code: string): ReactNode[] {
  const out: ReactNode[] = [];
  let plain = "";
  let key = 0;
  const flush = () => {
    if (plain) {
      out.push(<span key={key++}>{plain}</span>);
      plain = "";
    }
  };
  let m: RegExpExecArray | null;
  TOKEN_RE.lastIndex = 0;
  while ((m = TOKEN_RE.exec(code)) !== null) {
    const [, comment, str, word, other] = m;
    if (comment) {
      flush();
      out.push(<span key={key++} className="tok-comment">{comment}</span>);
    } else if (str) {
      flush();
      out.push(<span key={key++} className="tok-string">{str}</span>);
    } else if (word) {
      if (KEYWORDS.has(word)) {
        flush();
        out.push(<span key={key++} className="tok-keyword">{word}</span>);
      } else if (BUILTINS.has(word)) {
        flush();
        out.push(<span key={key++} className="tok-builtin">{word}</span>);
      } else {
        plain += word;
      }
    } else if (other) {
      plain += other;
    }
  }
  flush();
  return out;
}

/** Read-only syntax-highlighted Python block. */
export function PyCode({ code, className = "" }: { code: string; className?: string }) {
  return (
    <pre
      className={`ssb-scroll m-0 min-w-0 overflow-x-auto whitespace-pre font-mono text-[12.5px] leading-[1.7] text-ink ${className}`}
    >
      <code>{tokenize(code)}</code>
    </pre>
  );
}
