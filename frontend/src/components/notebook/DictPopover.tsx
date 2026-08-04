"use client";

import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import type {
  ApiDictionaryEntry,
  LibraryUsage,
  ParameterEntry,
  ResolvedToken,
} from "@/lib/code-dictionary";
import { applyDictOverride } from "@/lib/code-dictionary/store";
import { ApiError, putCodeDictEntry } from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import { getStoredUser } from "@/lib/auth";
import { Pill } from "@/components/ui/Pill";
import { PyCode } from "./PyCode";

/** 사전 편집 권한 — 콘텐츠 인라인 편집과 동일(content.edit) */
const EDITOR_ROLES = new Set(["instructor", "org_admin", "super_admin"]);

/** 팝오버가 표시할 대상 — entry(함수/메소드/속성) 또는 param(kwarg). */
export type DictTarget = ResolvedToken;

const LIB_LABEL: Record<string, string> = {
  numpy: "NumPy",
  pytorch: "PyTorch",
  tensorflow: "TensorFlow",
  sklearn: "scikit-learn",
  scipy: "SciPy",
  python: "Python",
  pandas: "pandas",
  sql: "SQL",
};

const KIND_LABEL: Record<string, string> = {
  function: "함수",
  method: "메소드",
  attribute: "속성",
  parameter: "파라미터",
  module: "모듈",
  library: "라이브러리",
  class: "클래스",
  keyword: "문법",
};

const GAP = 8;
const MARGIN = 8;

/**
 * 코드 미니 사전 팝오버 — 토큰 근처에 뜨는 작은 설명 카드.
 * body 포털 + position:fixed(코드 pre의 overflow 클리핑 회피).
 * 닫기: 닫기(×) 버튼 · Esc · 같은 토큰 재클릭(토글) · 다른 토큰 클릭(교체)만.
 * 스크롤/리사이즈에는 닫히지 않고 토큰을 따라 이동한다(2026-07-09 사용자 요청).
 */
export function DictPopover({
  target,
  anchorRect,
  anchorEl,
  onClose,
}: {
  target: DictTarget;
  /** 트리거 토큰의 viewport 좌표(초기 스냅샷 — 이후엔 anchorEl 실측 추적) */
  anchorRect: { top: number; bottom: number; left: number };
  /** 위치 추적 대상 트리거 요소 */
  anchorEl: HTMLElement | null;
  onClose: () => void;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const [pos, setPos] = useState<{ top: number; left: number } | null>(null);

  // ---- 관리자 인라인 편집(2026-07-09) — 콘텐츠 편집과 동일 권한(content.edit) ----
  const [canEdit] = useState(
    () => DATA_SOURCE === "api" && EDITOR_ROLES.has(getStoredUser()?.role ?? "")
  );
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);
  // 저장 후 최신본 표시용 로컬 뷰 — PyCode가 target 식별 key를 주므로 target 교체 시 리셋됨
  const [curEntry, setCurEntry] = useState<ApiDictionaryEntry | null>(
    target.type === "entry" ? target.entry : null
  );
  const [curParam, setCurParam] = useState<ParameterEntry | null>(
    target.type === "param" ? target.param : null
  );
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [draftParams, setDraftParams] = useState<Array<{ name: string; meaning: string }>>([]);

  const editableTarget = curEntry ?? curParam; // param이 null(함수별 의미만)이면 편집 비노출

  function startEdit() {
    setSaveError(null);
    if (curEntry) {
      setDraft({
        summary: curEntry.summary ?? "",
        purpose: curEntry.purpose ?? "",
        typicalUses: (curEntry.typicalUses ?? []).join("\n"),
        signature: curEntry.signature ?? "",
        returns: curEntry.returns ?? "",
        example: curEntry.example ?? "",
        caution: curEntry.caution ?? "",
        officialDocsUrl: curEntry.officialDocsUrl ?? "",
      });
      setDraftParams((curEntry.parameters ?? []).map((p) => ({ ...p })));
    } else if (curParam) {
      setDraft({
        summary: curParam.summary ?? "",
        commonMeaning: curParam.commonMeaning ?? "",
        examples: (curParam.examples ?? []).join("\n"),
        caution: curParam.caution ?? "",
      });
    }
    setEditing(true);
  }

  async function saveEdit() {
    setSaving(true);
    setSaveError(null);
    try {
      if (curEntry) {
        const doc: Record<string, unknown> = {};
        for (const f of [
          "summary", "purpose", "signature", "returns", "example", "caution", "officialDocsUrl",
        ]) {
          if (draft[f]?.trim()) doc[f] = draft[f];
        }
        const uses = (draft.typicalUses ?? "").split("\n").map((l) => l.trim()).filter(Boolean);
        if (uses.length) doc.typicalUses = uses;
        if (draftParams.length) doc.parameters = draftParams;
        const key = `entry:${curEntry.key}`;
        await putCodeDictEntry(key, doc);
        applyDictOverride(key, doc);
        setCurEntry({ ...curEntry, ...(doc as Partial<ApiDictionaryEntry>) });
      } else if (curParam) {
        const doc: Record<string, unknown> = {};
        for (const f of ["summary", "commonMeaning", "caution"]) {
          if (draft[f]?.trim()) doc[f] = draft[f];
        }
        const ex = (draft.examples ?? "").split("\n").map((l) => l.trim()).filter(Boolean);
        if (ex.length) doc.examples = ex;
        const key = `param:${curParam.key}`;
        await putCodeDictEntry(key, doc);
        applyDictOverride(key, doc);
        setCurParam({ ...curParam, ...(doc as Partial<ParameterEntry>) });
      }
      setEditing(false);
    } catch (e) {
      setSaveError(e instanceof ApiError ? e.message : "저장에 실패했습니다.");
    } finally {
      setSaving(false);
    }
  }

  // 위치 계산 — 아래 우선, 공간 부족 시 위로 플립, 좌우 클램프
  const reposition = () => {
    const el = ref.current;
    if (!el) return;
    const a = anchorEl?.isConnected ? anchorEl.getBoundingClientRect() : anchorRect;
    const { width, height } = el.getBoundingClientRect();
    let top = a.bottom + GAP;
    if (top + height > window.innerHeight - MARGIN && a.top - GAP - height >= MARGIN) {
      top = a.top - GAP - height;
    }
    const left = Math.min(
      Math.max(a.left, MARGIN),
      Math.max(window.innerWidth - width - MARGIN, MARGIN)
    );
    setPos({ top, left });
  };

  useLayoutEffect(() => {
    reposition();
    ref.current?.focus({ preventScroll: true });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [anchorRect]);

  // Esc 닫기 + 스크롤/리사이즈 시 토큰 추적 재배치(rAF 스로틀)
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    let raf = 0;
    const onMove = () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(reposition);
    };
    document.addEventListener("keydown", onKey);
    document.addEventListener("scroll", onMove, true);
    window.addEventListener("resize", onMove);
    return () => {
      cancelAnimationFrame(raf);
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("scroll", onMove, true);
      window.removeEventListener("resize", onMove);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [onClose, anchorEl]);

  if (typeof document === "undefined") return null;

  const entry = curEntry;
  const displayName =
    entry?.displayName ??
    curParam?.displayName ??
    (target.type === "param" ? (target.inFunction?.fnEntry.parameters?.find(Boolean)?.name ?? "") : "");

  return createPortal(
    <div
      ref={ref}
      role="dialog"
      aria-label={displayName}
      tabIndex={-1}
      style={pos ? { top: pos.top, left: pos.left } : { top: -9999, left: -9999 }}
      className="ssb-scroll fixed z-[90] max-h-[70vh] w-[min(360px,92vw)] overflow-y-auto rounded-card border border-hairline bg-canvas p-4 shadow-float outline-none"
    >
      {/* 헤더 */}
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <div className="truncate font-mono text-[14px] font-bold text-ink">{displayName}</div>
          <div className="mt-1.5 flex flex-wrap gap-1.5">
            {entry ? (
              <Pill tone="level" className="!px-2 !py-0.5 !text-[11px]">
                {LIB_LABEL[entry.library] ?? entry.library} · {KIND_LABEL[entry.kind]}
              </Pill>
            ) : (
              <Pill tone="level" className="!px-2 !py-0.5 !text-[11px]">파라미터</Pill>
            )}
          </div>
        </div>
        <div className="flex shrink-0 items-center gap-1">
          {canEdit && editableTarget && !editing && (
            <button
              type="button"
              onClick={startEdit}
              className="rounded-md px-2 py-0.5 text-[11.5px] font-semibold text-primary transition-colors hover:bg-accent-surface"
            >
              편집
            </button>
          )}
          {editing && (
            <>
              <button
                type="button"
                onClick={() => setEditing(false)}
                disabled={saving}
                className="rounded-md px-2 py-0.5 text-[11.5px] font-semibold text-faint transition-colors hover:text-ink disabled:opacity-50"
              >
                취소
              </button>
              <button
                type="button"
                onClick={() => void saveEdit()}
                disabled={saving}
                className="rounded-md bg-primary px-2.5 py-0.5 text-[11.5px] font-bold text-on-dark disabled:opacity-60"
              >
                {saving ? "저장 중…" : "저장"}
              </button>
            </>
          )}
          <button
            type="button"
            onClick={onClose}
            aria-label="닫기"
            className="rounded-md px-1.5 py-0.5 text-[15px] leading-none text-faint transition-colors hover:bg-surface-muted hover:text-ink"
          >
            ×
          </button>
        </div>
      </div>

      {saveError && (
        <p className="mb-0 mt-2 rounded-md border border-err-border bg-err-surface px-2.5 py-1.5 text-[11.5px] text-err">
          {saveError}
        </p>
      )}

      {editing ? (
        entry ? (
          <EntryEditForm
            draft={draft}
            setDraft={setDraft}
            params={draftParams}
            setParams={setDraftParams}
            showLibraryFields={entry.kind === "library" || entry.kind === "module"}
          />
        ) : (
          <ParamEditForm draft={draft} setDraft={setDraft} />
        )
      ) : entry ? (
        <EntryBody entry={entry} usage={target.type === "entry" ? target.usage : undefined} />
      ) : (
        <ParamBody
          param={curParam}
          inFunction={target.type === "param" ? target.inFunction : undefined}
        />
      )}
    </div>,
    document.body
  );
}

function SectionLabel({ children }: { children: string }) {
  return (
    <div className="mb-1 mt-3 text-[10.5px] font-bold uppercase tracking-[0.07em] text-faint">
      {children}
    </div>
  );
}

function EntryBody({ entry, usage }: { entry: ApiDictionaryEntry; usage?: LibraryUsage }) {
  return (
    <div className="text-[12.5px] leading-relaxed text-strong">
      <p className="mb-0 mt-2.5">{entry.summary}</p>

      {/* 라이브러리·모듈 — "왜 불러오는가"가 클릭의 답이므로 가장 먼저 온다 */}
      {entry.purpose && (
        <>
          <SectionLabel>왜 불러오나요</SectionLabel>
          <p className="m-0 text-[12px]">{entry.purpose}</p>
        </>
      )}

      {usage && (usage.used.length > 0 || usage.alias) && (
        <>
          <SectionLabel>이 코드에서</SectionLabel>
          {usage.alias && (
            <p className="m-0 mb-1.5 text-[12px]">
              <code className="font-mono font-semibold text-primary">{usage.alias}</code>
              라는 짧은 이름으로 부릅니다.
            </p>
          )}
          {usage.used.length > 0 ? (
            <>
              <p className="m-0 mb-1.5 text-[12px]">아래 기능을 쓰려고 불러왔습니다.</p>
              <ul className="m-0 flex list-none flex-wrap gap-1 p-0">
                {usage.used.map((name) => (
                  <li
                    key={name}
                    className="rounded-md bg-surface-code px-1.5 py-0.5 font-mono text-[11.5px] text-ink"
                  >
                    {name}
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <p className="m-0 text-[12px] text-faint">
              이 코드에서는 아직 이 라이브러리의 기능을 직접 쓰지 않았습니다.
            </p>
          )}
        </>
      )}

      {!!entry.typicalUses?.length && (
        <>
          <SectionLabel>주로 이런 일에 씁니다</SectionLabel>
          <ul className="m-0 flex list-none flex-col gap-0.5 p-0">
            {entry.typicalUses.map((u) => (
              <li key={u} className="flex gap-1.5 text-[12px]">
                <span className="shrink-0 text-faint">·</span>
                <span className="min-w-0">{u}</span>
              </li>
            ))}
          </ul>
        </>
      )}

      {!!entry.importForms?.length && (
        <>
          <SectionLabel>불러오는 법</SectionLabel>
          <div className="rounded-md border border-hairline bg-surface-code px-2.5 py-1.5">
            <PyCode
              code={entry.importForms.join("\n")}
              interactive={false}
              className="!text-[11.5px]"
            />
          </div>
        </>
      )}

      {entry.signature && (
        <>
          <SectionLabel>기본 형태</SectionLabel>
          <code className="block rounded-md bg-surface-code px-2.5 py-1.5 font-mono text-[12px] text-ink">
            {entry.signature}
          </code>
        </>
      )}

      {!!entry.parameters?.length && (
        <>
          <SectionLabel>주요 파라미터</SectionLabel>
          <ul className="m-0 flex list-none flex-col gap-1 p-0">
            {entry.parameters.map((p) => (
              <li key={p.name} className="flex gap-2">
                <code className="shrink-0 font-mono text-[11.5px] font-semibold text-primary">
                  {p.name}
                </code>
                <span className="min-w-0 text-[12px]">{p.meaning}</span>
              </li>
            ))}
          </ul>
        </>
      )}

      {entry.returns && (
        <>
          <SectionLabel>반환값</SectionLabel>
          <p className="m-0 text-[12px]">{entry.returns}</p>
        </>
      )}

      {entry.example && (
        <>
          <SectionLabel>예시</SectionLabel>
          <div className="rounded-md border border-hairline bg-surface-code px-2.5 py-1.5">
            <PyCode code={entry.example} interactive={false} className="!text-[11.5px]" />
          </div>
        </>
      )}

      {entry.caution && (
        <>
          <SectionLabel>주의</SectionLabel>
          <p className="m-0 rounded-md bg-accent-surface px-2.5 py-1.5 text-[12px] text-strong">
            {entry.caution}
          </p>
        </>
      )}

      {entry.officialDocsUrl && (
        <a
          href={entry.officialDocsUrl}
          target="_blank"
          rel="noreferrer"
          className="mt-3 inline-block text-[12px] font-semibold text-primary hover:underline"
        >
          공식 문서 →
        </a>
      )}
    </div>
  );
}

function ParamBody({
  param,
  inFunction,
}: {
  param: ParameterEntry | null;
  inFunction?: { fnEntry: ApiDictionaryEntry; meaning: string };
}) {
  return (
    <div className="text-[12.5px] leading-relaxed text-strong">
      {param && <p className="mb-0 mt-2.5">{param.summary}</p>}

      {inFunction && (
        <>
          <SectionLabel>{`${inFunction.fnEntry.displayName}에서의 의미`}</SectionLabel>
          <p className="m-0 text-[12px]">{inFunction.meaning}</p>
        </>
      )}

      {param && (
        <>
          <SectionLabel>일반적 의미</SectionLabel>
          <p className="m-0 text-[12px]">{param.commonMeaning}</p>
          {!!param.examples?.length && (
            <>
              <SectionLabel>예시</SectionLabel>
              <div className="rounded-md border border-hairline bg-surface-code px-2.5 py-1.5">
                <PyCode code={param.examples.join("\n")} interactive={false} className="!text-[11.5px]" />
              </div>
            </>
          )}
          {param.caution && (
            <>
              <SectionLabel>주의</SectionLabel>
              <p className="m-0 rounded-md bg-accent-surface px-2.5 py-1.5 text-[12px] text-strong">
                {param.caution}
              </p>
            </>
          )}
        </>
      )}
    </div>
  );
}

/* ---- 관리자 편집 폼(2026-07-09) — 필드를 비우면 원래 정적 사전 값으로 복원 ---- */

function Field({
  label,
  value,
  onChange,
  mono = false,
  rows = 2,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  mono?: boolean;
  rows?: number;
}) {
  return (
    <div>
      <SectionLabel>{label}</SectionLabel>
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        rows={rows}
        className={`ssb-scroll w-full resize-y rounded-md border border-border-input bg-canvas px-2.5 py-1.5 text-[12px] leading-relaxed text-ink outline-none focus:border-primary ${
          mono ? "font-mono" : ""
        }`}
      />
    </div>
  );
}

function EntryEditForm({
  draft,
  setDraft,
  params,
  setParams,
  showLibraryFields = false,
}: {
  draft: Record<string, string>;
  setDraft: (d: Record<string, string>) => void;
  params: Array<{ name: string; meaning: string }>;
  setParams: (p: Array<{ name: string; meaning: string }>) => void;
  /** 라이브러리/모듈 전용 필드(왜 불러오나·대표 용도) 노출 여부 */
  showLibraryFields?: boolean;
}) {
  const set = (k: string) => (v: string) => setDraft({ ...draft, [k]: v });
  return (
    <div className="flex flex-col gap-0.5">
      <Field label="한 줄 설명" value={draft.summary ?? ""} onChange={set("summary")} />
      {showLibraryFields && (
        <>
          <Field label="왜 불러오나요" value={draft.purpose ?? ""} onChange={set("purpose")} rows={4} />
          <Field
            label="주로 이런 일에 씁니다 (줄 단위)"
            value={draft.typicalUses ?? ""}
            onChange={set("typicalUses")}
            rows={3}
          />
        </>
      )}
      <Field label="기본 형태" value={draft.signature ?? ""} onChange={set("signature")} mono rows={1} />
      {params.length > 0 && (
        <div>
          <SectionLabel>주요 파라미터</SectionLabel>
          <div className="flex flex-col gap-1">
            {params.map((p, i) => (
              <div key={p.name} className="flex items-start gap-2">
                <code className="shrink-0 pt-1.5 font-mono text-[11.5px] font-semibold text-primary">
                  {p.name}
                </code>
                <textarea
                  value={p.meaning}
                  onChange={(e) => {
                    const next = params.slice();
                    next[i] = { ...p, meaning: e.target.value };
                    setParams(next);
                  }}
                  rows={1}
                  className="ssb-scroll min-w-0 flex-1 resize-y rounded-md border border-border-input bg-canvas px-2 py-1 text-[12px] leading-relaxed text-ink outline-none focus:border-primary"
                />
              </div>
            ))}
          </div>
        </div>
      )}
      <Field label="반환값" value={draft.returns ?? ""} onChange={set("returns")} />
      <Field label="예시" value={draft.example ?? ""} onChange={set("example")} mono rows={3} />
      <Field label="주의" value={draft.caution ?? ""} onChange={set("caution")} />
      <Field label="공식 문서 URL" value={draft.officialDocsUrl ?? ""} onChange={set("officialDocsUrl")} mono rows={1} />
    </div>
  );
}

function ParamEditForm({
  draft,
  setDraft,
}: {
  draft: Record<string, string>;
  setDraft: (d: Record<string, string>) => void;
}) {
  const set = (k: string) => (v: string) => setDraft({ ...draft, [k]: v });
  return (
    <div className="flex flex-col gap-0.5">
      <Field label="한 줄 설명" value={draft.summary ?? ""} onChange={set("summary")} />
      <Field label="일반적 의미" value={draft.commonMeaning ?? ""} onChange={set("commonMeaning")} rows={3} />
      <Field label="예시 (줄 단위)" value={draft.examples ?? ""} onChange={set("examples")} mono rows={2} />
      <Field label="주의" value={draft.caution ?? ""} onChange={set("caution")} />
    </div>
  );
}
