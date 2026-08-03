"use client";

/**
 * 진단 문항 검수 뷰 — 관리 콘솔(/admin)의 "진단 문항" 탭 (Paper & Ink, Admin.dc.html 톤).
 *
 * 구성: 보드 헤더(요약 스트립 = 상태별 카운트 칩 4 + 전체 + 6유형 커버리지, 필터 바)
 *       → 목록 테이블(헤어라인 행: item_key·유형 칩·난이도 칩·gap_tag·상태 칩·수정일)
 *       → 행 클릭 시 하단 확장 상세(stem·stimulus·선택지(정답 그린)·종합 해설·메타·상태 전이).
 *
 * 데이터: GET /admin/diagnostics/items (필터 서버사이드, q 디바운스 300ms) —
 *         요약 카운트는 무필터 전체 목록(allItems)에서 계산하고, 상태 전이 성공 시
 *         PUT 응답으로 items/allItems를 로컬 패치해 목록·카운트를 즉시 반영한다.
 * mock:  읽기 전용(diag-core-v1 뱅크 + 레슨 assessment.json 사상) — 전이 버튼 비활성.
 *        레슨 퀴즈는 status 무관 전체를 넘긴다(검수 큐는 draft를 봐야 한다).
 */
import { useEffect, useRef, useState } from "react";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { VisualizationFrame } from "@/components/concept/VisualizationFrame";
import { TYPE_STYLE, TypeChip } from "@/components/diagnosis/chips";
import {
  ApiError,
  getAdminDiagItems,
  getAdminLessonViz,
  putAdminDiagItemStatus,
} from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import type {
  AdminDiagnosticItem,
  ContentStatus,
  DiagnosticItemType,
  Difficulty,
  VizBundle,
} from "@/lib/types";

const IS_API = DATA_SOURCE === "api";

/* ══════════════════ 표시 스펙(태그 페어 — Admin.dc.html 톤) ══════════════════ */

type Tone = { bg: string; tx: string };

const STATUS_META: Record<ContentStatus, { label: string; tone: Tone }> = {
  draft: { label: "초안", tone: { bg: "#EBECED", tx: "#64645F" } },
  in_review: { label: "검수 중", tone: { bg: "#FBF3DB", tx: "#DFAB01" } },
  approved: { label: "승인됨", tone: { bg: "#DDEDEA", tx: "#0F7B6C" } },
  published: { label: "발행됨", tone: { bg: "#DDEBF1", tx: "#0B6E99" } },
};
const STATUS_ORDER: ContentStatus[] = ["draft", "in_review", "approved", "published"];

const DIFF_META: Record<Difficulty, { label: string; tone: Tone }> = {
  easy: { label: "easy", tone: { bg: "#DDEDEA", tx: "#0F7B6C" } },
  medium: { label: "medium", tone: { bg: "#FBF3DB", tx: "#DFAB01" } },
  hard: { label: "hard", tone: { bg: "#FBE4E4", tx: "#E03E3E" } },
};

/** 6유형 고정 순서(진단 결과 areas와 동일) — 커버리지 미니 카운트용 */
const TYPE_ORDER: DiagnosticItemType[] = [
  "math_model_link",
  "code_reading",
  "data_eval_judgment",
  "ai_code_verification",
  "next_prompt_choice",
  "pipeline_judgment",
];

/** 상태별 유효 전이 — 이 목록 밖의 버튼은 렌더하지 않는다(무효 전이는 서버 409). */
const TRANSITIONS: Record<
  ContentStatus,
  { to: ContentStatus; label: string; kind: "green" | "blue" | "bordered"; confirm?: string }[]
> = {
  draft: [{ to: "in_review", label: "검수 요청", kind: "bordered" }],
  in_review: [
    { to: "approved", label: "승인", kind: "green" },
    { to: "draft", label: "반려", kind: "bordered" },
  ],
  approved: [
    { to: "published", label: "발행", kind: "blue" },
    { to: "draft", label: "반려", kind: "bordered" },
  ],
  published: [
    {
      to: "draft",
      label: "회수",
      kind: "bordered",
      confirm: "발행을 회수하여 초안(draft)으로 되돌릴까요? 학습자 출제에서 제외됩니다.",
    },
  ],
};

// 레슨 퀴즈가 같은 큐에 들어오면서 "어느 절 문항인가"가 목록에서 가장 먼저 필요한
// 정보가 됐다(F-QUIZ-001) — gap_tag 뒤에 바인딩 열을 둔다.
const GRID_COLS =
  "minmax(180px, 1.2fr) 132px 72px minmax(96px, 0.8fr) minmax(120px, 1fr) 72px 84px";

function fmtDate(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString("ko-KR", { month: "long", day: "numeric" });
}

/* ══════════════════ 프리미티브 ══════════════════ */

function ToneChip({ tone, children }: { tone: Tone; children: React.ReactNode }) {
  return (
    <span
      className="inline-flex shrink-0 items-center rounded-[3px] font-medium leading-none"
      style={{ background: tone.bg, color: tone.tx, fontSize: 11, padding: "3px 7px" }}
    >
      {children}
    </span>
  );
}

function FieldLabel({ children }: { children: React.ReactNode }) {
  return (
    <div
      className="text-[11px] font-semibold uppercase"
      style={{ color: "#9B9A97", letterSpacing: 1, marginBottom: 6 }}
    >
      {children}
    </div>
  );
}

const SELECT_STYLE: React.CSSProperties = {
  background: "#FFFFFF",
  border: "1px solid #E9E9E7",
  borderRadius: 3,
  color: "#37352F",
  fontSize: 13,
  padding: "6px 8px",
};

/* ══════════════════ 상세(하단 확장) ══════════════════ */

function TransitionBar({
  item,
  pendingTo,
  error,
  onTransition,
}: {
  item: AdminDiagnosticItem;
  pendingTo: ContentStatus | null;
  error: string | null;
  onTransition: (to: ContentStatus, confirm?: string) => void;
}) {
  const meta = STATUS_META[item.status];
  const buttons = TRANSITIONS[item.status];
  return (
    <div>
      <div className="flex flex-wrap items-center" style={{ gap: 8 }}>
        <ToneChip tone={meta.tone}>{meta.label}</ToneChip>
        <span className="text-[12px]" style={{ color: "#9B9A97" }}>
          {item.item_key}
        </span>
        <span className="flex-1" />
        {buttons.map((b) => {
          const solid = b.kind !== "bordered";
          const bg = b.kind === "green" ? "#0F7B6C" : b.kind === "blue" ? "#2EAADC" : "#FFFFFF";
          const busy = pendingTo === b.to;
          return (
            <button
              key={b.to + b.label}
              type="button"
              disabled={!IS_API || pendingTo !== null}
              onClick={() => onTransition(b.to, b.confirm)}
              className="rounded-[3px] text-[13px] font-medium leading-none"
              style={{
                background: bg,
                color: solid ? "#FFFFFF" : "#37352F",
                border: solid ? "1px solid transparent" : "1px solid #E9E9E7",
                padding: "7px 12px",
                opacity: !IS_API || pendingTo !== null ? 0.5 : 1,
                cursor: !IS_API || pendingTo !== null ? "default" : "pointer",
              }}
            >
              {busy ? "처리 중…" : b.label}
            </button>
          );
        })}
        {!IS_API && (
          <span className="text-[12px]" style={{ color: "#9B9A97" }}>
            API 모드에서 사용 가능
          </span>
        )}
      </div>
      {error && (
        <p className="text-[12px]" style={{ color: "#E03E3E", marginTop: 8 }}>
          {error}
        </p>
      )}
    </div>
  );
}

/* ══════════════════ 문항 시각자료 (F-QUIZ-001) ══════════════════ */

/** 레슨별 viz 번들 캐시 — 같은 레슨의 문항을 연달아 열어도 다시 받지 않는다. */
const vizCache = new Map<string, Promise<VizBundle | null>>();

function loadViz(lessonId: string): Promise<VizBundle | null> {
  let p = vizCache.get(lessonId);
  if (!p) {
    p = getAdminLessonViz(lessonId).catch(() => null);
    vizCache.set(lessonId, p);
  }
  return p;
}

/**
 * 문항이 참조하는 시각자료를 검수 화면에도 띄운다.
 *
 * "그림에서 …"로 묻는 문항은 그림 없이는 검수 자체가 불가능하다 — 학습자가 보는 것과
 * 같은 자산을 같은 렌더러로 보여 줘야 판단이 성립한다. 자산은 문항이 아니라 **레슨**에
 * 붙어 있으므로 `binds_lesson`으로 번들을 받아 `viz_ref`를 찾는다.
 */
function ItemViz({ lessonId, vizId }: { lessonId: string; vizId: string }) {
  const [viz, setViz] = useState<VizBundle | null>(null);
  const [state, setState] = useState<"loading" | "ready" | "missing">("loading");

  useEffect(() => {
    let alive = true;
    setState("loading");
    void loadViz(lessonId).then((b) => {
      if (!alive) return;
      const has = !!b?.index.items.find((v) => v.id === vizId) && !!b?.assets[vizId];
      setViz(b);
      setState(has ? "ready" : "missing");
    });
    return () => {
      alive = false;
    };
  }, [lessonId, vizId]);

  const vizItem = viz?.index.items.find((v) => v.id === vizId);
  const html = viz?.assets[vizId];

  return (
    <div>
      <div className="flex items-center" style={{ gap: 8, marginBottom: 6 }}>
        <FieldLabel>문항 시각자료</FieldLabel>
        <span className="font-mono text-[12px]" style={{ color: "#0B6E99", marginBottom: 6 }}>
          {vizId}
        </span>
      </div>
      {state === "loading" && (
        <div className="text-[13px]" style={{ color: "#9B9A97" }}>
          불러오는 중…
        </div>
      )}
      {state === "missing" && (
        <div
          className="text-[13px]"
          style={{ background: "#FBE4E4", border: "1px solid #F2B8B5", borderRadius: 4, color: "#E03E3E", padding: "10px 12px" }}
        >
          시각자료를 찾지 못했습니다 — {lessonId}의 visualizations에 <code>{vizId}</code>가 없거나
          HTML 자산이 아닙니다(frames 타입은 이 화면에서 렌더하지 않습니다).
        </div>
      )}
      {state === "ready" && vizItem && html && (
        <div style={{ background: "#FFFFFF", border: "1px solid #E9E9E7", borderRadius: 4, padding: "8px 12px 2px" }}>
          <VisualizationFrame item={vizItem} html={html} />
        </div>
      )}
    </div>
  );
}

function ItemDetail({
  item,
  pendingTo,
  error,
  onTransition,
}: {
  item: AdminDiagnosticItem;
  pendingTo: ContentStatus | null;
  error: string | null;
  onTransition: (to: ContentStatus, confirm?: string) => void;
}) {
  return (
    <div
      style={{
        background: "#FBFBFA",
        borderBottom: "1px solid #E9E9E7",
        padding: "18px 20px 22px",
        display: "flex",
        flexDirection: "column",
        gap: 18,
      }}
    >
      <TransitionBar item={item} pendingTo={pendingTo} error={error} onTransition={onTransition} />

      {/* 문항(stem) — markdown + KaTeX */}
      <div>
        <FieldLabel>문항</FieldLabel>
        <div style={{ fontSize: 14.5, lineHeight: 1.65, color: "#37352F" }}>
          <MarkdownKatex body={item.stem_md} inheritSize />
        </div>
      </div>

      {/* 문항 시각자료(viz_ref) — 그림을 보고 판단하는 문항은 검수에서도 그림이 필요하다 */}
      {item.viz_ref && item.binds_lesson && (
        <ItemViz lessonId={item.binds_lesson} vizId={item.viz_ref} />
      )}

      {/* 제시 코드(stimulus) */}
      {item.stimulus && (
        <div>
          <div className="flex items-center" style={{ gap: 8, marginBottom: 6 }}>
            <FieldLabel>제시 코드 · {item.stimulus.language}</FieldLabel>
            {item.stimulus.intentional_error && (
              <span style={{ marginBottom: 6 }}>
                <ToneChip tone={{ bg: "#FBE4E4", tx: "#E03E3E" }}>의도적 에러</ToneChip>
              </span>
            )}
          </div>
          <pre
            className="overflow-x-auto font-mono text-[13px]"
            style={{
              background: "#F7F6F3",
              border: "1px solid #E9E9E7",
              borderRadius: 4,
              color: "#37352F",
              lineHeight: 1.6,
              margin: 0,
              padding: "12px 14px",
              whiteSpace: "pre",
            }}
          >
            {item.stimulus.code}
          </pre>
        </div>
      )}

      {/* 선택지 — 정답 = 그린 ✓ + 그린 보더 */}
      <div>
        <FieldLabel>선택지</FieldLabel>
        <div className="flex flex-col" style={{ gap: 8 }}>
          {item.options.map((op) => (
            <div
              key={op.id}
              style={{
                background: op.correct ? "#F4FAF8" : "#FFFFFF",
                border: `1px solid ${op.correct ? "#0F7B6C" : "#E9E9E7"}`,
                borderRadius: 4,
                padding: "10px 12px",
              }}
            >
              <div className="flex items-start" style={{ gap: 8 }}>
                <span
                  className="font-mono text-[12px] font-semibold"
                  style={{ color: op.correct ? "#0F7B6C" : "#9B9A97", paddingTop: 2 }}
                >
                  {op.id.toUpperCase()}
                </span>
                {op.correct && (
                  <span className="text-[13px] font-bold" style={{ color: "#0F7B6C", paddingTop: 1 }}>
                    ✓
                  </span>
                )}
                <div className="min-w-0 flex-1" style={{ fontSize: 14, lineHeight: 1.6, color: "#37352F" }}>
                  <MarkdownKatex body={op.body_md} inheritSize />
                </div>
              </div>
              {op.explanation_md && (
                <div
                  style={{
                    color: "#787774",
                    fontSize: 12.5,
                    lineHeight: 1.6,
                    marginTop: 6,
                    paddingLeft: 22,
                  }}
                >
                  <MarkdownKatex body={op.explanation_md} inheritSize />
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* 종합 해설 */}
      {item.explanation_md && (
        <div>
          <FieldLabel>종합 해설</FieldLabel>
          <div
            style={{
              background: "#F7F6F3",
              border: "1px solid #E9E9E7",
              borderRadius: 4,
              color: "#37352F",
              fontSize: 13.5,
              lineHeight: 1.65,
              padding: "10px 14px",
            }}
          >
            <MarkdownKatex body={item.explanation_md} inheritSize />
          </div>
        </div>
      )}

      {/* 메타 */}
      <div>
        <FieldLabel>메타</FieldLabel>
        <div className="flex flex-wrap items-center" style={{ gap: 6 }}>
          {item.concept_tags.length > 0 ? (
            item.concept_tags.map((t) => (
              <ToneChip key={t} tone={{ bg: "#EBECED", tx: "#64645F" }}>
                {t}
              </ToneChip>
            ))
          ) : (
            <span className="text-[12px]" style={{ color: "#C4C3C0" }}>
              concept_tags 없음
            </span>
          )}
          <span className="text-[12px]" style={{ color: "#9B9A97" }}>
            · binds_lesson{" "}
            <span className="font-mono" style={{ color: item.binds_lesson ? "#37352F" : "#C4C3C0" }}>
              {item.binds_lesson ?? "—"}
            </span>
          </span>
          {item.bound_section ? (
            <span className="text-[12px]" style={{ color: "#9B9A97" }}>
              · bound_section{" "}
              <span className="font-mono" style={{ color: "#0B6E99" }}>
                {item.bound_section}
              </span>
            </span>
          ) : null}
          <span className="text-[12px]" style={{ color: "#9B9A97" }}>
            · content_version {item.content_version}
          </span>
        </div>
      </div>
    </div>
  );
}

/* ══════════════════ 목록 행 ══════════════════ */

function ItemRow({
  item,
  open,
  onToggle,
}: {
  item: AdminDiagnosticItem;
  open: boolean;
  onToggle: () => void;
}) {
  const cell: React.CSSProperties = { display: "flex", alignItems: "center", minWidth: 0 };
  return (
    <div
      role="button"
      tabIndex={0}
      onClick={onToggle}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onToggle();
        }
      }}
      className="diag-row cursor-pointer"
      style={{
        display: "grid",
        gridTemplateColumns: GRID_COLS,
        columnGap: 16,
        padding: "10px 20px",
        borderBottom: "1px solid #E9E9E7",
        background: open ? "#FBFBFA" : "#FFFFFF",
      }}
    >
      <div className="truncate font-mono text-[13px]" style={{ ...cell, color: "#37352F" }}>
        {item.item_key}
      </div>
      <div style={cell}>
        <TypeChip itemType={item.item_type} small />
      </div>
      <div style={cell}>
        <ToneChip tone={DIFF_META[item.difficulty].tone}>{DIFF_META[item.difficulty].label}</ToneChip>
      </div>
      <div className="truncate text-[13px]" style={{ ...cell, color: "#787774" }}>
        {item.gap_tag ?? "—"}
      </div>
      <div
        className="truncate font-mono text-[12px]"
        style={{ ...cell, color: item.bound_section ? "#0B6E99" : "#C4C3C0" }}
        title={item.bound_section ?? undefined}
      >
        {item.bound_section ?? "—"}
      </div>
      <div style={cell}>
        <ToneChip tone={STATUS_META[item.status].tone}>{STATUS_META[item.status].label}</ToneChip>
      </div>
      <div className="text-[13px]" style={{ ...cell, color: "#9B9A97", whiteSpace: "nowrap" }}>
        {fmtDate(item.updated_at)}
      </div>
    </div>
  );
}

/* ══════════════════ 패널 본체 ══════════════════ */

export function DiagItemsPanel() {
  // 요약 카운트 소스(무필터 전체) — 전이 성공 시 로컬 패치로 즉시 반영
  const [allItems, setAllItems] = useState<AdminDiagnosticItem[] | null>(null);
  // 목록(서버사이드 필터 결과). null = 로딩 중
  const [items, setItems] = useState<AdminDiagnosticItem[] | null>(null);
  const [listError, setListError] = useState<string | null>(null);

  const [status, setStatus] = useState<"" | ContentStatus>("");
  const [itemType, setItemType] = useState<"" | DiagnosticItemType>("");
  // 진단 뱅크와 레슨 퀴즈가 한 큐를 공유한다(F-QUIZ-001 계약 §5).
  const [usage, setUsage] = useState<"" | "diagnostic" | "lesson_quiz">("");
  const [qInput, setQInput] = useState("");
  const [q, setQ] = useState("");

  const [openKey, setOpenKey] = useState<string | null>(null);
  const [pendingTo, setPendingTo] = useState<ContentStatus | null>(null);
  const [transitionErr, setTransitionErr] = useState<string | null>(null);

  const reqSeq = useRef(0);

  // q 디바운스(300ms) — stem 부분 일치
  useEffect(() => {
    const t = setTimeout(() => setQ(qInput.trim()), 300);
    return () => clearTimeout(t);
  }, [qInput]);

  // 전체 목록(카운트용) — 최초 1회
  useEffect(() => {
    let alive = true;
    getAdminDiagItems({})
      .then((list) => {
        if (alive) setAllItems(list);
      })
      .catch(() => {
        /* 카운트는 보조 정보 — 실패 시 목록 에러가 대표한다 */
      });
    return () => {
      alive = false;
    };
  }, []);

  // 필터 목록 — 필터 변경마다 재조회(서버사이드 필터, GET ?status=&item_type=&q=)
  useEffect(() => {
    let alive = true;
    const seq = ++reqSeq.current;
    setItems(null);
    setListError(null);
    getAdminDiagItems({
      status: status || undefined,
      item_type: itemType || undefined,
      usage: usage || undefined,
      q: q || undefined,
    })
      .then((list) => {
        if (alive && seq === reqSeq.current) setItems(list);
      })
      .catch((e: unknown) => {
        if (alive && seq === reqSeq.current) {
          setListError(e instanceof Error ? e.message : "문항 목록을 불러오지 못했습니다.");
          setItems([]);
        }
      });
    return () => {
      alive = false;
    };
  }, [status, itemType, usage, q]);

  const toggleRow = (key: string) => {
    setTransitionErr(null);
    setOpenKey((cur) => (cur === key ? null : key));
  };

  const transition = async (item: AdminDiagnosticItem, to: ContentStatus, confirmMsg?: string) => {
    if (confirmMsg && !window.confirm(confirmMsg)) return;
    setPendingTo(to);
    setTransitionErr(null);
    try {
      const res = await putAdminDiagItemStatus(item.item_key, to);
      const patch = (list: AdminDiagnosticItem[] | null) =>
        list?.map((it) => (it.item_key === res.item_key ? { ...it, status: res.status } : it)) ?? list;
      setItems(patch);
      setAllItems(patch);
    } catch (e: unknown) {
      if (e instanceof ApiError && e.status === 409) {
        setTransitionErr(
          `허용되지 않는 상태 전이입니다 (409${e.code ? ` · ${e.code}` : ""}). 목록을 새로고침해 최신 상태를 확인해주세요.`
        );
      } else {
        setTransitionErr(e instanceof Error ? e.message : "상태 변경에 실패했습니다.");
      }
    } finally {
      setPendingTo(null);
    }
  };

  const statusCounts = STATUS_ORDER.map((s) => ({
    status: s,
    count: allItems?.filter((it) => it.status === s).length ?? 0,
  }));
  const typeCounts = TYPE_ORDER.map((t) => ({
    type: t,
    count: allItems?.filter((it) => it.item_type === t).length ?? 0,
  }));

  return (
    <>
      {/* 보드 헤더 — 흰 배경 스트립(콘텐츠 검수 뷰와 동일 패턴) */}
      <div style={{ background: "#FFFFFF", borderBottom: "1px solid #E9E9E7" }}>
        <div className="mx-auto max-w-[1200px]" style={{ padding: "32px 24px 20px" }}>
          <h1
            className="text-[28px] font-bold"
            style={{ color: "#37352F", letterSpacing: "-0.25px", marginBottom: 6 }}
          >
            🧪 진단 문항 검수
          </h1>
          <p className="text-[14px]" style={{ color: "#9B9A97", lineHeight: 1.5, marginBottom: 18 }}>
            행을 클릭해 문항 상세와 상태 전이를 확인하세요. 발행은 사람 검수 100% 통과 후에만
            가능합니다.
            {!IS_API && " — mock 모드: 읽기 전용(diag-core-v1 뱅크 + 레슨 점검 문제)"}
          </p>

          {/* 요약 스트립: 상태 4 + 전체 + 유형 커버리지 6 */}
          <div className="flex flex-wrap items-center" style={{ gap: 8, marginBottom: 8 }}>
            {statusCounts.map(({ status: s, count }) => (
              <span key={s} className="inline-flex items-center" style={{ gap: 5 }}>
                <ToneChip tone={STATUS_META[s].tone}>{STATUS_META[s].label}</ToneChip>
                <span className="text-[12px] font-semibold" style={{ color: "#64645F" }}>
                  {allItems ? count : "–"}
                </span>
              </span>
            ))}
            <span className="text-[12px]" style={{ color: "#C4C3C0" }}>
              |
            </span>
            <span className="text-[12px]" style={{ color: "#787774" }}>
              전체 <b style={{ color: "#37352F" }}>{allItems?.length ?? "–"}</b>문항
            </span>
          </div>
          <div className="flex flex-wrap items-center" style={{ gap: 6, marginBottom: 16 }}>
            <span
              className="text-[11px] font-semibold uppercase"
              style={{ color: "#9B9A97", letterSpacing: 1, marginRight: 2 }}
            >
              유형 커버리지
            </span>
            {typeCounts.map(({ type, count }) => (
              <span
                key={type}
                className="inline-flex items-center rounded-[3px] font-medium leading-none"
                style={{
                  background: TYPE_STYLE[type].bg,
                  color: TYPE_STYLE[type].fg,
                  fontSize: 11,
                  padding: "3px 7px",
                  gap: 4,
                }}
              >
                {TYPE_STYLE[type].label}
                <b>{allItems ? count : "–"}</b>
              </span>
            ))}
          </div>

          {/* 필터 바 */}
          <div className="flex flex-wrap items-center" style={{ gap: 8, paddingBottom: 12 }}>
            <select
              aria-label="상태 필터"
              value={status}
              onChange={(e) => setStatus(e.target.value as "" | ContentStatus)}
              style={SELECT_STYLE}
            >
              <option value="">전체 상태</option>
              {STATUS_ORDER.map((s) => (
                <option key={s} value={s}>
                  {STATUS_META[s].label}
                </option>
              ))}
            </select>
            <select
              aria-label="유형 필터"
              value={itemType}
              onChange={(e) => setItemType(e.target.value as "" | DiagnosticItemType)}
              style={SELECT_STYLE}
            >
              <option value="">전체 유형</option>
              {TYPE_ORDER.map((t) => (
                <option key={t} value={t}>
                  {TYPE_STYLE[t].label}
                </option>
              ))}
            </select>
            <select
              aria-label="용도 필터"
              value={usage}
              onChange={(e) => setUsage(e.target.value as "" | "diagnostic" | "lesson_quiz")}
              style={SELECT_STYLE}
            >
              <option value="">전체 용도</option>
              <option value="diagnostic">진단 뱅크</option>
              <option value="lesson_quiz">섹션 점검 문제</option>
            </select>
            <input
              type="search"
              aria-label="문항 검색"
              value={qInput}
              onChange={(e) => setQInput(e.target.value)}
              placeholder="🔍 질문(stem) 검색"
              style={{ ...SELECT_STYLE, flex: "1 1 220px", maxWidth: 320 }}
            />
          </div>
        </div>
      </div>

      {/* 목록 테이블 — 크림 데스크 위 흰 카드 */}
      <div className="mx-auto max-w-[1200px]" style={{ padding: "20px 24px 64px" }}>
        <div
          style={{ background: "#FFFFFF", border: "1px solid #E9E9E7", borderRadius: 8, overflow: "hidden" }}
        >
          {/* 헤더행 */}
          <div
            style={{
              display: "grid",
              gridTemplateColumns: GRID_COLS,
              columnGap: 16,
              background: "#F7F6F3",
              borderBottom: "1px solid #E9E9E7",
              padding: "10px 20px",
            }}
          >
            {["item_key", "유형", "난이도", "gap_tag", "바인딩", "상태", "수정일"].map((h) => (
              <div
                key={h}
                className="text-[11px] font-semibold uppercase"
                style={{ color: "#9B9A97", letterSpacing: 1 }}
              >
                {h}
              </div>
            ))}
          </div>

          {/* 로딩 / 에러 / 빈 상태 */}
          {items === null && (
            <div className="text-[13px]" style={{ color: "#9B9A97", padding: "28px 20px", textAlign: "center" }}>
              불러오는 중…
            </div>
          )}
          {items !== null && listError && (
            <div className="text-[13px]" style={{ color: "#E03E3E", padding: "28px 20px", textAlign: "center" }}>
              {listError}
            </div>
          )}
          {items !== null && !listError && items.length === 0 && (
            <div className="text-[13px]" style={{ color: "#9B9A97", padding: "28px 20px", textAlign: "center" }}>
              조건에 맞는 문항이 없습니다.
            </div>
          )}

          {/* 행 + 하단 확장 상세 */}
          {items?.map((item) => (
            <div key={item.item_key}>
              <ItemRow
                item={item}
                open={openKey === item.item_key}
                onToggle={() => toggleRow(item.item_key)}
              />
              {openKey === item.item_key && (
                <ItemDetail
                  item={item}
                  pendingTo={pendingTo}
                  error={transitionErr}
                  onTransition={(to, confirm) => void transition(item, to, confirm)}
                />
              )}
            </div>
          ))}
        </div>
      </div>

      <style>{`
        .diag-row:hover { background: #FBFBFA !important; }
      `}</style>
    </>
  );
}
