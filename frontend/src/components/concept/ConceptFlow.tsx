"use client";

import { useEffect, useRef, useState } from "react";
import type { ConceptFlowBlock, VizBundle, VizItem } from "@/lib/types";
import { MarkdownKatex } from "./MarkdownKatex";
import { VisualizationFrame } from "./VisualizationFrame";
import { FrameViewer } from "./FrameViewer";
import { FormulaDisplay } from "./FormulaDisplay";
import { CodeIllustration } from "./CodeIllustration";
import { EditableMarkdown } from "@/components/lesson/edit/EditableMarkdown";
import { EditablePlainText } from "@/components/lesson/edit/EditablePlainText";
import { useConceptEdit } from "@/components/lesson/edit/ConceptEditContext";
import { LockBadge } from "@/components/lesson/edit/LockBadge";
import { flattenDraft } from "@/components/lesson/edit/flowDraft";

/** 구조 편집 초안의 한 블록 — collapse는 children으로 자식 블록을 갖는다(깊이 1). */
export interface FlowDraftEntry {
  k: string;
  block: ConceptFlowBlock;
  children?: FlowDraftEntry[];
}

/** 구조 편집 초안(주피터식 블록 추가/삭제·이동·시각자료/코드 배치, 2026-07-08/09/16) — SectionView가 소유. */
export interface FlowDraftEditor {
  entries: FlowDraftEntry[];
  /** 숨긴 코드 셀 보관 풀(세션 내) — "+ 코드" 픽커의 재배치 후보 */
  hiddenCode: Array<{ k: string; block: Extract<ConceptFlowBlock, { type: "code" }> }>;
  /** index 위치에 새 텍스트 블록 삽입. parentK가 있으면 그 접기 영역 안에 삽입 */
  onAdd: (index: number, parentK?: string | null) => void;
  /** index 위치에 시각자료(viz) 블록 삽입 — 현재 챕터의 미배치 자료 선택 */
  onAddVisual: (index: number, vizId: string, parentK?: string | null) => void;
  /** index 위치에 숨겼던 코드 셀 복원 — 보관 시의 안정 키(hiddenKey)로 식별 */
  onAddCode: (index: number, hiddenKey: string, parentK?: string | null) => void;
  /** index 위치에 빈 접기 영역 삽입(최상위 전용 — 접기 중첩 금지) */
  onAddCollapse: (index: number) => void;
  /** index 블록 삭제(텍스트=삭제, 시각자료·코드=숨김/보관) */
  onDelete: (index: number, parentK?: string | null) => void;
  /** index 블록을 위(-1)/아래(+1)로 이동 */
  onMove: (index: number, dir: -1 | 1, parentK?: string | null) => void;
  /** 접기 영역의 기본 상태(접힘/펼침) 토글 */
  onToggleDefaultOpen: (k: string) => void;
  /** 최상위 index 블록을 바로 위(없으면 바로 아래) 접기 영역 안으로 이동 */
  onMoveIntoCollapse: (index: number) => void;
  /** 접기 영역 안의 index 블록을 바깥(접기 바로 뒤)으로 빼낸다 */
  onMoveOutOfCollapse: (parentK: string, index: number) => void;
}


/**
 * math 신규 본문 — [시각→설명] 교차 블록 흐름 렌더러 (content-schema §3.2, 2026-07-07).
 * flow가 존재하는 섹션의 렌더 정본: 이 컴포넌트 하나가 섹션 본문 전체를 그리고,
 * 레거시 필드(SummaryCard·body_md·media·code_illustration)는 렌더하지 않는다.
 *
 * 블록 렌더:
 *  - text    → MarkdownKatex 산문
 *  - visual  → frames viz는 FrameViewer(상태 버튼 유사 인터랙션),
 *              레거시 html viz는 VisualizationFrame(iframe) + 바로 아래 해설(body_md, 필수)
 *  - formula → FormulaDisplay(정리 카드와 공용 마크업)를 화이트 패널에 담아 중앙 display
 *  - code    → CodeIllustration 재사용(읽기 전용 + static_output)
 *
 * 편집 모드(F-CONTENT-001): text/visual.body_md·code.explanation_md·formula.note/plain을
 * 그 자리 편집(viz·code.code·formula.katex는 1차 잠금). `editor`가 있으면(주피터식
 * 구조 편집, 2026-07-08) 초안 entries를 렌더하고 블록 사이 [+ 텍스트] 삽입선과
 * 텍스트 블록 [삭제] 버튼을 노출 — 경로는 안정 키 기반 `flow.{k}.{field}`.
 */
export function ConceptFlow({
  flow,
  viz = null,
  editPathBase = "body.flow",
  editor,
  sectionId,
}: {
  flow: ConceptFlowBlock[];
  viz?: VizBundle | null;
  editPathBase?: string;
  editor?: FlowDraftEditor;
  /** 현재 세부 목차 id — 시각자료 picker를 이 목차에 묶인 자료(bound_section)로 한정 */
  sectionId?: string;
}) {
  if (!editor) {
    return (
      <div className="flex flex-col">
        {flow.map((block, i) => (
          <FlowBlock key={i} block={block} viz={viz} prefix={`${editPathBase}.${i}`} />
        ))}
      </div>
    );
  }

  // 이 세부 목차(bound_section)에 묶인 시각자료 중 아직 배치되지 않은 것 —
  // 다시 배치 가능한 풀(다른 목차 자료는 섞이지 않게 목차별로 한정).
  // 접기 영역 **안에** 배치된 자료도 배치된 것으로 센다(중복 배치 방지).
  const placed = new Set(
    flattenDraft(editor.entries)
      .filter((e) => e.block.type === "visual")
      .map((e) => (e.block as Extract<ConceptFlowBlock, { type: "visual" }>).viz)
  );
  const available = (viz?.index.items ?? []).filter(
    (v) => !placed.has(v.id) && (!sectionId || v.bound_section === sectionId)
  );
  const insertProps = { available, viz, hiddenCode: editor.hiddenCode };

  return (
    <div className="flex flex-col">
      {editor.entries.map((it, i) => (
        <div key={it.k} className="group/blk relative">
          <InsertBar
            {...insertProps}
            onAddText={() => editor.onAdd(i)}
            onAddVisual={(id) => editor.onAddVisual(i, id)}
            onAddCode={(k) => editor.onAddCode(i, k)}
            onAddCollapse={() => editor.onAddCollapse(i)}
          />
          <BlockControls
            index={i}
            total={editor.entries.length}
            block={it.block}
            onMove={editor.onMove}
            onDelete={editor.onDelete}
            // 위·아래에 접기 영역이 있으면 그 안으로 넣을 수 있다
            onMoveInto={
              it.block.type !== "collapse" &&
              (editor.entries[i - 1]?.block.type === "collapse" ||
                editor.entries[i + 1]?.block.type === "collapse")
                ? () => editor.onMoveIntoCollapse(i)
                : undefined
            }
          />
          {it.block.type === "collapse" ? (
            <CollapseEditor entry={it} editor={editor} viz={viz} insertProps={insertProps} />
          ) : (
            <FlowBlock block={it.block} viz={viz} prefix={`flow.${it.k}`} />
          )}
        </div>
      ))}
      <InsertBar
        {...insertProps}
        always
        onAddText={() => editor.onAdd(editor.entries.length)}
        onAddVisual={(id) => editor.onAddVisual(editor.entries.length, id)}
        onAddCode={(k) => editor.onAddCode(editor.entries.length, k)}
        onAddCollapse={() => editor.onAddCollapse(editor.entries.length)}
      />
    </div>
  );
}

/**
 * 편집 모드의 접기 영역 — **항상 펼친 채로** 편집한다(내용이 접혀 있으면 편집할 수 없다).
 * 학습자가 처음 볼 상태는 [기본 접힘 / 기본 펼침] 칩으로 따로 정한다.
 */
function CollapseEditor({
  entry,
  editor,
  viz,
  insertProps,
}: {
  entry: FlowDraftEntry;
  editor: FlowDraftEditor;
  viz: VizBundle | null;
  insertProps: { available: VizItem[]; viz: VizBundle | null; hiddenCode: FlowDraftEditor["hiddenCode"] };
}) {
  const block = entry.block as Extract<ConceptFlowBlock, { type: "collapse" }>;
  const children = entry.children ?? [];
  const open = block.default_open ?? false;
  return (
    <section className="my-4 rounded-card border border-dashed border-primary/45 bg-accent-surface/25">
      <div className="flex flex-wrap items-center gap-2 border-b border-primary/20 px-3 py-2">
        <span className="shrink-0 text-[11px] font-bold uppercase tracking-[0.06em] text-primary">
          접기 영역
        </span>
        <EditablePlainText
          path={`flow.${entry.k}.title`}
          value={block.title}
          placeholder="접힌 줄에 보일 제목 — 무엇이 들어 있는지 쓰세요"
        />
        <button
          type="button"
          onClick={() => editor.onToggleDefaultOpen(entry.k)}
          title="학습자가 이 절에 처음 들어왔을 때의 상태"
          className="shrink-0 rounded-[3px] border border-border-input bg-canvas px-2 py-1 text-[11.5px] font-semibold text-secondary transition-colors hover:text-ink"
        >
          {open ? "기본 펼침" : "기본 접힘"}
        </button>
      </div>
      <div className="px-3 pb-2 pt-1">
        {children.length === 0 && (
          <p className="m-0 py-3 text-center text-[12.5px] text-faint">
            비어 있는 접기 영역입니다 — 아래 삽입선으로 내용을 넣으세요.
            <br />
            (비어 있으면 저장 시 사라집니다.)
          </p>
        )}
        {children.map((child, ci) => (
          <div key={child.k} className="group/blk relative">
            <InsertBar
              {...insertProps}
              onAddText={() => editor.onAdd(ci, entry.k)}
              onAddVisual={(id) => editor.onAddVisual(ci, id, entry.k)}
              onAddCode={(k) => editor.onAddCode(ci, k, entry.k)}
            />
            <BlockControls
              index={ci}
              total={children.length}
              block={child.block}
              parentK={entry.k}
              onMove={editor.onMove}
              onDelete={editor.onDelete}
              onMoveOut={() => editor.onMoveOutOfCollapse(entry.k, ci)}
            />
            <FlowBlock block={child.block} viz={viz} prefix={`flow.${child.k}`} />
          </div>
        ))}
        <InsertBar
          {...insertProps}
          always
          onAddText={() => editor.onAdd(children.length, entry.k)}
          onAddVisual={(id) => editor.onAddVisual(children.length, id, entry.k)}
          onAddCode={(k) => editor.onAddCode(children.length, k, entry.k)}
        />
      </div>
    </section>
  );
}

/** 블록 우상단 컨트롤 — 위/아래 이동, 접기 안팎 이동, 삭제(텍스트)·숨김(시각자료·코드). hover 시 표시. */
function BlockControls({
  index,
  total,
  block,
  parentK = null,
  onMove,
  onDelete,
  onMoveInto,
  onMoveOut,
}: {
  index: number;
  total: number;
  block: ConceptFlowBlock;
  /** 접기 영역 안의 블록이면 그 접기의 안정 키 */
  parentK?: string | null;
  onMove: (index: number, dir: -1 | 1, parentK?: string | null) => void;
  onDelete: (index: number, parentK?: string | null) => void;
  /** 접기 영역 안으로 넣기(인접 접기가 있을 때만) */
  onMoveInto?: () => void;
  /** 접기 영역 밖으로 빼내기(접기 안 블록 전용) */
  onMoveOut?: () => void;
}) {
  const removable =
    block.type === "text" ||
    block.type === "visual" ||
    block.type === "code" ||
    block.type === "collapse";
  const hideNotDelete = block.type === "visual" || block.type === "code";
  const deleteTitle =
    block.type === "visual"
      ? "이 시각자료를 숨김 — 자료는 보관되어 다시 배치할 수 있습니다"
      : block.type === "code"
        ? "이 코드 셀을 숨김 — 보관되어 다시 배치할 수 있습니다"
        : block.type === "collapse"
          ? "접기 영역 삭제 — 안의 시각자료·코드는 보관되고 텍스트는 사라집니다"
          : "이 텍스트 박스 삭제";
  return (
    <div className="absolute right-0 top-1 z-[3] flex items-center gap-0.5 rounded-md border border-hairline bg-canvas px-0.5 py-0.5 opacity-0 shadow-card-idle transition-opacity group-hover/blk:opacity-100">
      <IconBtn
        label="위로 이동"
        disabled={index === 0}
        onClick={() => onMove(index, -1, parentK)}
      >
        ↑
      </IconBtn>
      <IconBtn
        label="아래로 이동"
        disabled={index === total - 1}
        onClick={() => onMove(index, 1, parentK)}
      >
        ↓
      </IconBtn>
      {onMoveInto && (
        <IconBtn label="접기 영역 안으로 넣기" onClick={onMoveInto}>
          ⤵
        </IconBtn>
      )}
      {onMoveOut && (
        <IconBtn label="접기 영역 밖으로 빼내기" onClick={onMoveOut}>
          ⤴
        </IconBtn>
      )}
      {removable && (
        <button
          type="button"
          onClick={() => onDelete(index, parentK)}
          title={deleteTitle}
          className="rounded px-1.5 py-0.5 text-[11px] font-semibold text-faint transition-colors hover:bg-err-surface hover:text-err"
        >
          {hideNotDelete ? "🙈 숨김" : "✕ 삭제"}
        </button>
      )}
    </div>
  );
}

function IconBtn({
  label,
  disabled = false,
  onClick,
  children,
}: {
  label: string;
  disabled?: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      title={label}
      aria-label={label}
      className="rounded px-1.5 py-0.5 text-[13px] leading-none text-muted transition-colors hover:bg-surface-muted hover:text-ink disabled:opacity-30 disabled:hover:bg-transparent"
    >
      {children}
    </button>
  );
}

/** 블록 사이 삽입선 — [+ 텍스트] · [+ 시각자료] · [+ 코드]. 평소엔 투명, hover/열림 시 표시(주피터식). */
function InsertBar({
  available,
  viz,
  hiddenCode,
  always = false,
  onAddText,
  onAddVisual,
  onAddCode,
  onAddCollapse,
}: {
  available: VizItem[];
  viz: VizBundle | null;
  hiddenCode: FlowDraftEditor["hiddenCode"];
  always?: boolean;
  onAddText: () => void;
  onAddVisual: (vizId: string) => void;
  onAddCode: (hiddenKey: string) => void;
  /** 최상위 삽입선에만 전달 — 접기 안에는 접기를 넣을 수 없다(깊이 1) */
  onAddCollapse?: () => void;
}) {
  const [picker, setPicker] = useState<"viz" | "code" | null>(null);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!picker) return;
    const onDown = (e: MouseEvent) => {
      if (!ref.current?.contains(e.target as Node)) setPicker(null);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setPicker(null);
    };
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onKey);
    };
  }, [picker]);

  const visible = always || picker !== null;
  const pillCls = (active: boolean) =>
    `rounded-pill border bg-canvas px-2.5 py-0.5 text-[11px] font-bold transition-all ${
      active
        ? "border-primary text-primary"
        : "border-hairline text-faint hover:border-primary hover:text-primary"
    }`;
  return (
    <div
      ref={ref}
      className={`group/ins relative flex h-6 items-center justify-center ${always ? "" : "-my-1"}`}
    >
      <div
        className={`absolute inset-x-0 top-1/2 h-px bg-primary/30 transition-opacity ${
          visible ? "opacity-100" : "opacity-0 group-hover/ins:opacity-100"
        }`}
        aria-hidden
      />
      <div
        className={`relative z-[2] flex items-center gap-1 transition-opacity ${
          visible ? "opacity-100" : "opacity-0 group-hover/ins:opacity-100"
        }`}
      >
        <button
          type="button"
          onClick={onAddText}
          className="rounded-pill border border-hairline bg-canvas px-2.5 py-0.5 text-[11px] font-bold text-faint transition-all hover:border-primary hover:text-primary"
        >
          + 텍스트
        </button>
        <button
          type="button"
          onClick={() => setPicker((p) => (p === "viz" ? null : "viz"))}
          aria-expanded={picker === "viz"}
          className={pillCls(picker === "viz")}
        >
          + 시각자료
        </button>
        <button
          type="button"
          onClick={() => setPicker((p) => (p === "code" ? null : "code"))}
          aria-expanded={picker === "code"}
          className={pillCls(picker === "code")}
        >
          + 코드
        </button>
        {onAddCollapse && (
          <button
            type="button"
            onClick={onAddCollapse}
            title="심화·보충처럼 매번 읽지 않아도 되는 묶음을 접어 둡니다"
            className="rounded-pill border border-hairline bg-canvas px-2.5 py-0.5 text-[11px] font-bold text-faint transition-all hover:border-primary hover:text-primary"
          >
            + 접기
          </button>
        )}
      </div>
      {picker === "viz" && (
        <VizPicker
          available={available}
          viz={viz}
          onPick={(id) => {
            onAddVisual(id);
            setPicker(null);
          }}
        />
      )}
      {picker === "code" && (
        <CodePicker
          hiddenCode={hiddenCode}
          onPick={(k) => {
            onAddCode(k);
            setPicker(null);
          }}
        />
      )}
    </div>
  );
}

/** 미배치 시각자료 선택 패널 — 썸네일(frames) + 제목 + 유형. 삽입선 아래로 드롭. */
function VizPicker({
  available,
  viz,
  onPick,
}: {
  available: VizItem[];
  viz: VizBundle | null;
  onPick: (vizId: string) => void;
}) {
  const thumbUrl = (item: VizItem): string | null => {
    if (item.type !== "frames" || !viz?.assetBaseUrl || !item.frames) return null;
    const st =
      item.frames.states.find((s) => s.id === item.frames?.default_state) ??
      item.frames.states[0];
    return st ? `${viz.assetBaseUrl}/${st.frame}` : null;
  };
  return (
    <div className="absolute left-1/2 top-full z-[20] mt-1 w-[min(440px,92vw)] -translate-x-1/2 rounded-card border border-hairline bg-canvas p-3 shadow-float">
      <div className="mb-2 text-[11px] font-bold uppercase tracking-[0.06em] text-faint">
        이 목차의 시각자료 — 배치할 자료 선택
      </div>
      {available.length === 0 ? (
        <p className="m-0 px-1 py-3 text-center text-[12.5px] text-faint">
          배치할 수 있는 시각자료가 없습니다.
          <br />
          (이미 모두 배치했거나, 이 목차에 등록된 자료가 없습니다.)
        </p>
      ) : (
        <div className="ssb-scroll grid max-h-[280px] grid-cols-2 gap-2 overflow-y-auto">
          {available.map((item) => {
            const thumb = thumbUrl(item);
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onPick(item.id)}
                className="flex flex-col overflow-hidden rounded-md border border-hairline text-left transition-colors hover:border-primary"
              >
                <div className="flex h-[84px] items-center justify-center bg-surface-code">
                  {thumb ? (
                    // eslint-disable-next-line @next/next/no-img-element
                    <img
                      src={thumb}
                      alt=""
                      className="h-full w-full object-contain"
                      loading="lazy"
                    />
                  ) : (
                    <span className="text-[11px] text-faint">
                      {item.type === "frames" ? "프레임" : "HTML"} 미리보기 없음
                    </span>
                  )}
                </div>
                <div className="flex items-center justify-between gap-1 px-2 py-1.5">
                  <span className="min-w-0 truncate text-[11.5px] font-semibold text-ink">
                    {item.title}
                  </span>
                  <span className="shrink-0 rounded-pill bg-accent-surface px-1.5 py-0.5 text-[9.5px] font-bold text-primary">
                    {item.type}
                  </span>
                </div>
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}

/** 숨긴 코드 셀 선택 패널 — 코드 앞 3줄 미리보기 + framework 칩. 삽입선 아래로 드롭.
 *  풀은 세션 내 보관(숨김)분만 — 신규 코드 셀 작성은 미지원(코드 본문 잠금 정책). */
function CodePicker({
  hiddenCode,
  onPick,
}: {
  hiddenCode: FlowDraftEditor["hiddenCode"];
  onPick: (hiddenKey: string) => void;
}) {
  return (
    <div className="absolute left-1/2 top-full z-[20] mt-1 w-[min(440px,92vw)] -translate-x-1/2 rounded-card border border-hairline bg-canvas p-3 shadow-float">
      <div className="mb-2 text-[11px] font-bold uppercase tracking-[0.06em] text-faint">
        숨긴 코드 셀 — 다시 배치할 셀 선택
      </div>
      {hiddenCode.length === 0 ? (
        <p className="m-0 px-1 py-3 text-center text-[12.5px] text-faint">
          숨긴 코드 셀이 없습니다.
          <br />
          (코드 셀의 🙈 숨김으로 보관한 셀을 여기서 다시 배치할 수 있습니다.)
        </p>
      ) : (
        <div className="ssb-scroll flex max-h-[280px] flex-col gap-2 overflow-y-auto">
          {hiddenCode.map(({ k, block }) => (
            <button
              key={k}
              type="button"
              onClick={() => onPick(k)}
              className="flex flex-col overflow-hidden rounded-md border border-hairline text-left transition-colors hover:border-primary"
            >
              <pre className="m-0 max-h-[64px] overflow-hidden bg-surface-code px-2.5 py-2 font-mono text-[11px] leading-relaxed text-secondary">
                {block.code.split("\n").slice(0, 3).join("\n")}
              </pre>
              <div className="flex items-center justify-between gap-1 px-2 py-1.5">
                <span className="min-w-0 truncate text-[11.5px] font-semibold text-ink">
                  {block.code.split("\n")[0] || "코드 셀"}
                </span>
                <span className="shrink-0 rounded-pill bg-accent-surface px-1.5 py-0.5 text-[9.5px] font-bold text-primary">
                  {block.framework ?? "code"}
                </span>
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

/** 시각자료 캡션 — 편집 모드에선 항상 편집 필드 노출(빈 캡션도 채울 수 있게),
 *  아니면 캡션이 있을 때만 표시. body_md와 같은 registry 경로 규약(flow.{k}.caption). */
function VisualCaption({ prefix, caption }: { prefix: string; caption?: string }) {
  const { editing } = useConceptEdit();
  if (!editing && !caption) return null;
  return (
    <div className="cm-viz-caption -mt-3 mb-3 text-center text-[12.5px] font-semibold text-primary">
      <EditableMarkdown path={`${prefix}.caption`} body={caption ?? ""} dense />
    </div>
  );
}

function FlowBlock({
  block,
  viz,
  prefix,
}: {
  block: ConceptFlowBlock;
  viz: VizBundle | null;
  prefix: string;
}) {
  switch (block.type) {
    case "text":
      return <EditableMarkdown path={`${prefix}.body_md`} body={block.body_md} />;

    case "visual": {
      const item = viz?.index.items.find((v) => v.id === block.viz);
      return (
        <div className="my-1">
          <div className="relative">
            <LockBadge label="시각자료" />
            {item?.type === "frames" && viz?.assetBaseUrl ? (
              <FrameViewer item={item} baseUrl={viz.assetBaseUrl} />
            ) : item && viz?.assets[item.id] ? (
              <VisualizationFrame item={item} html={viz.assets[item.id]} />
            ) : null}
          </div>
          {/* 캡션 — 시각자료 박스에 묶인 짧은 설명(편집 모드에서 body_md와 함께 편집 가능) */}
          <VisualCaption prefix={prefix} caption={block.caption} />
          {/* [시각→설명] 단위 — 시각자료 바로 아래 해설(저작 필수) */}
          <EditableMarkdown path={`${prefix}.body_md`} body={block.body_md} />
        </div>
      );
    }

    case "formula":
      return (
        <div className="my-4 rounded-card border border-hairline bg-canvas px-4 py-4">
          <FormulaDisplay formula={block} pathPrefix={prefix} />
        </div>
      );

    case "code":
      return (
        <CodeIllustration
          code={{
            language: block.language ?? "python",
            framework: block.framework ?? "numpy",
            code: block.code,
            explanation_md: block.explanation_md,
            static_output: block.static_output,
          }}
          pathPrefix={prefix}
        />
      );

    case "collapse":
      return <CollapseView block={block} viz={viz} prefix={prefix} />;

    default:
      return null;
  }
}

/**
 * 접기 영역(학습자 렌더) — 네이티브 `<details>`/`<summary>` 위에 Paper & Ink 스킨.
 *
 * 커스텀 버튼+상태 대신 네이티브를 쓰는 이유: disclosure 시맨틱·키보드 조작이 공짜로
 * 따라오고, Chromium 계열은 **접힌 내용도 브라우저 찾기(Ctrl+F)로 자동 펼쳐 준다**.
 * 자식은 항상 마운트된 채라 시각자료의 상태 버튼 선택 같은 내부 상태도 접었다 펴도 남는다.
 */
function CollapseView({
  block,
  viz,
  prefix,
}: {
  block: Extract<ConceptFlowBlock, { type: "collapse" }>;
  viz: VizBundle | null;
  prefix: string;
}) {
  return (
    <details
      open={block.default_open ?? false}
      className="group/col my-4 rounded-card border border-hairline bg-surface-muted/50"
    >
      <summary className="flex cursor-pointer list-none items-center gap-2 rounded-card px-4 py-2.5 transition-colors marker:content-none hover:bg-surface-muted [&::-webkit-details-marker]:hidden">
        <span
          aria-hidden
          className="shrink-0 text-[11px] leading-none text-muted transition-transform group-open/col:rotate-90"
        >
          ▶
        </span>
        <span className="min-w-0 flex-1 text-[14.5px] font-bold text-ink">{block.title}</span>
        <span className="shrink-0 text-[12px] font-medium text-faint">
          <span className="group-open/col:hidden">펼치기</span>
          <span className="hidden group-open/col:inline">접기</span>
        </span>
      </summary>
      <div className="border-t border-hairline px-4 pb-3 pt-1">
        {block.blocks.map((child, i) => (
          <FlowBlock key={i} block={child} viz={viz} prefix={`${prefix}.blocks.${i}`} />
        ))}
      </div>
    </details>
  );
}
