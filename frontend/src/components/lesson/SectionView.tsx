"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import type { ConceptDoc, ConceptFlowBlock, Depth, Lesson, VizBundle } from "@/lib/types";
import { ApiError, getCurriculum, putConcept, putSectionProgress } from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import { getStoredUser } from "@/lib/auth";
import { DepthToggle } from "@/components/concept/DepthToggle";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { VisualizationFrame } from "@/components/concept/VisualizationFrame";
import { SummaryCard } from "@/components/concept/SummaryCard";
import { CodeIllustration } from "@/components/concept/CodeIllustration";
import { ConceptFlow } from "@/components/concept/ConceptFlow";
import { ConceptEditProvider } from "@/components/lesson/edit/ConceptEditContext";
import { EditableMarkdown } from "@/components/lesson/edit/EditableMarkdown";
import { setByPath } from "@/components/lesson/edit/paths";
import { TRACK_TITLE } from "./LessonView";
import { CurriculumToc } from "./CurriculumToc";

/**
 * 세부 목차(개념 섹션) 단위 학습 페이지 — 커리큘럼 세부 목차 클릭으로 진입.
 * 진도: 진입 시 studying, "다음/챕터 완료" 클릭 시 completed 기록(silent, api+로그인만).
 *
 * 인라인 편집(F-CONTENT-001 슬라이스1): 검수 권한(instructor/org_admin/super_admin) +
 * api 모드 + 편집 가능 상태(draft/in_review)일 때 헤더에 편집/저장/취소 노출. 편집은
 * 개념 산문을 그 자리에서(구글독스 방식) 수정하고 PUT /lessons/{id}/concept로 저장한다.
 */
export function SectionView({
  lessonId,
  lesson,
  concept: initialConcept,
  viz = null,
  sectionNo,
  previewBadge = false,
}: {
  lessonId: string;
  lesson: Lesson;
  concept: ConceptDoc;
  viz?: VizBundle | null;
  /** 1-based — concept.sections 순서(=커리큘럼 sub_topics 순서) */
  sectionNo: number;
  previewBadge?: boolean;
}) {
  const router = useRouter();
  const [depth, setDepth] = useState<Depth>("easy");
  const [concept, setConcept] = useState<ConceptDoc>(initialConcept);

  // ---- 인라인 편집 상태 ----
  const [canEdit, setCanEdit] = useState(false);
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [updatedAt, setUpdatedAt] = useState<string | undefined>(
    lesson.metadata.updated_at
  );
  const registryRef = useRef<Map<string, () => string>>(new Map());
  // 주피터식 구조 편집 초안(flow 섹션 전용, 2026-07-08) — 블록 추가/삭제는 이
  // 초안에서 일어나고 저장 시 flow로 반영. 안정 키(k)로 필드 registry와 연결.
  const [draftFlow, setDraftFlow] = useState<Array<{
    k: string;
    block: ConceptFlowBlock;
  }> | null>(null);
  const draftKeyRef = useRef(0);
  // 숨긴 시각자료 보관 풀(세션 내) — 삭제가 아니라 보관이라 다시 배치하면 작성한
  // 설명(body_md)까지 복원된다. viz 에셋 자체는 index.json에 상시 남아있다.
  const [hiddenViz, setHiddenViz] = useState<
    Array<{ k: string; block: Extract<ConceptFlowBlock, { type: "visual" }> }>
  >([]);

  const m = lesson.metadata;
  const sections = concept.sections;
  const idx = sectionNo - 1;
  const section = sections[idx];
  const prev = idx > 0 ? sections[idx - 1] : null;
  const next = idx < sections.length - 1 ? sections[idx + 1] : null;

  // 챕터의 마지막 섹션 도달 시 다음 챕터 1번 목차로 이어지는 링크(2026-07-09) —
  // 커리큘럼에서 같은 트랙 내 다음 레슨을 찾아 그 1번 세부 목차로 연결한다.
  const [nextChapter, setNextChapter] = useState<{ href: string; title: string } | null>(null);
  useEffect(() => {
    if (next) {
      setNextChapter(null);
      return;
    }
    let alive = true;
    void getCurriculum().then((curriculum) => {
      if (!alive) return;
      const dot = lessonId.indexOf(".");
      if (dot < 0) return;
      const trackId = lessonId.slice(0, dot);
      const slug = lessonId.slice(dot + 1);
      const track = curriculum.tracks.find((t) => t.id === trackId);
      const flat = track?.levels.flatMap((lv) => lv.lessons) ?? [];
      const curIdx = flat.findIndex((ls) => ls.slug === slug);
      const nextLesson = curIdx >= 0 ? flat[curIdx + 1] : undefined;
      if (!nextLesson) return;
      const nextId = `${trackId}.${nextLesson.slug}`;
      const href = nextLesson.sub_topics?.length
        ? `/lessons/${nextId}/s/1`
        : `/lessons/${nextId}`;
      setNextChapter({ href, title: nextLesson.title });
    });
    return () => {
      alive = false;
    };
  }, [lessonId, next]);

  // 편집 권한/조건은 클라이언트에서만 판정(localStorage 세션 → 하이드레이션 안전).
  useEffect(() => {
    const role = getStoredUser()?.role;
    const editableStatus = m.status === "draft" || m.status === "in_review";
    setCanEdit(
      DATA_SOURCE === "api" &&
        (role === "instructor" || role === "org_admin" || role === "super_admin") &&
        editableStatus
    );
  }, [m.status]);

  // 진입 = 공부 중 (completed 강등은 백엔드에서 방지)
  useEffect(() => {
    if (!section) return;
    void putSectionProgress({
      lesson_id: lessonId,
      section_id: section.id,
      state: "studying",
    });
  }, [lessonId, section?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!section) return null;

  const hasDepth = Boolean(section.depth);
  const body = section.body ?? section.depth?.[depth];
  // math 신규 표준: flow 존재 시 렌더 정본(레거시 필드 미렌더, content-schema §3.2)
  const flow = section.body?.flow;
  const legacyBodyMd = section.body?.body_md;

  function completeAndGo(href: string) {
    void putSectionProgress({
      lesson_id: lessonId,
      section_id: section.id,
      state: "completed",
    });
    router.push(href);
  }

  function startEdit() {
    setSaveError(null);
    registryRef.current.clear();
    setHiddenViz([]);
    // flow 섹션이면 구조 편집 초안 구성(안정 키 부여)
    if (flow?.length) {
      setDraftFlow(flow.map((block, i) => ({ k: `b${i}`, block })));
      draftKeyRef.current = 0;
    }
    setEditing(true);
  }
  function cancelEdit() {
    setEditing(false);
    setSaveError(null);
    setDraftFlow(null);
    setHiddenViz([]);
    registryRef.current.clear();
  }

  function addTextBlock(index: number) {
    setDraftFlow((prev) => {
      if (!prev) return prev;
      const next = [...prev];
      next.splice(index, 0, {
        k: `n${draftKeyRef.current++}`,
        block: { type: "text", body_md: "" },
      });
      return next;
    });
  }
  function deleteBlock(index: number) {
    setDraftFlow((prev) => {
      if (!prev) return prev;
      const entry = prev[index];
      // 시각자료는 삭제가 아니라 보관 풀로 이동(작성한 설명까지, 재배치 시 복원).
      if (entry && entry.block.type === "visual") {
        const vblock = entry.block;
        const getter = registryRef.current.get(`flow.${entry.k}.body_md`);
        const body_md = getter ? getter() : vblock.body_md;
        setHiddenViz((h) => [...h, { k: entry.k, block: { ...vblock, body_md } }]);
      }
      return prev.filter((_, i) => i !== index);
    });
  }
  /** 시각자료 블록 삽입 — 보관 풀에 있으면(숨겼던 자료) 설명까지 복원, 아니면
   *  새 블록(body_md는 게이트 통과 위해 자료 제목으로 시드). viz 에셋은 index.json 상시 보존. */
  function addVisualBlock(index: number, vizId: string) {
    const hidden = hiddenViz.find((h) => h.block.viz === vizId);
    const item = viz?.index.items.find((v) => v.id === vizId);
    const block: Extract<ConceptFlowBlock, { type: "visual" }> = hidden
      ? structuredClone(hidden.block)
      : {
          type: "visual",
          viz: vizId,
          caption: "",
          body_md: item?.title ?? "이 시각자료에 대한 설명을 작성하세요.",
        };
    if (hidden) setHiddenViz((h) => h.filter((x) => x.block.viz !== vizId));
    setDraftFlow((prev) => {
      if (!prev) return prev;
      const next = [...prev];
      next.splice(index, 0, { k: `n${draftKeyRef.current++}`, block });
      return next;
    });
  }
  /** 블록을 위(-1)/아래(+1)로 이동 — 안정 키 유지라 registry 매핑 보존. */
  function moveBlock(index: number, dir: -1 | 1) {
    setDraftFlow((prev) => {
      if (!prev) return prev;
      const j = index + dir;
      if (j < 0 || j >= prev.length) return prev;
      const next = [...prev];
      [next[index], next[j]] = [next[j], next[index]];
      return next;
    });
  }

  async function onSave() {
    setSaving(true);
    setSaveError(null);
    // 등록된 편집 필드 → 현재 섹션 사본에 반영
    const nextDoc: ConceptDoc = structuredClone(concept);
    const sec = nextDoc.sections[idx];
    if (draftFlow && sec.body?.flow) {
      // 구조 편집 초안 → 최종 flow 조립: 블록 순서/추가/삭제는 초안을 따르고,
      // 각 블록의 산문 필드는 registry(안정 키 경로 flow.{k}.{field})에서 수집.
      const newFlow: ConceptFlowBlock[] = [];
      for (const { k, block } of draftFlow) {
        const b = structuredClone(block);
        const prefix = `flow.${k}.`;
        for (const [path, getValue] of registryRef.current) {
          if (path.startsWith(prefix)) {
            setByPath(b as unknown as Record<string, unknown>, path.slice(prefix.length), getValue());
          }
        }
        // 내용 없는 텍스트 박스는 저장하지 않음(게이트: text.body_md 비어있지 않음)
        if (b.type === "text" && !b.body_md.trim()) continue;
        newFlow.push(b);
      }
      sec.body.flow = newFlow;
    } else {
      for (const [path, getValue] of registryRef.current) {
        setByPath(sec, path, getValue());
      }
    }
    try {
      const resp = await putConcept(lessonId, nextDoc, updatedAt);
      setConcept(resp.concept);
      setUpdatedAt(resp.updated_at);
      setEditing(false);
      setDraftFlow(null);
      registryRef.current.clear();
    } catch (e) {
      setSaveError(describeSaveError(e));
    } finally {
      setSaving(false);
    }
  }

  return (
    <CurriculumToc lessonId={lessonId} sectionNo={sectionNo}>
    <div className="bg-canvas">
      <div className="mx-auto max-w-[860px] px-6 pb-16 pt-6">
        {/* breadcrumb */}
        <div className="flex flex-wrap items-center gap-2 text-[13px] text-faint">
          <span>{TRACK_TITLE[m.track] ?? m.track}</span>
          <span>›</span>
          <Link href={`/curriculum`} className="hover:text-primary hover:underline">
            {m.title}
          </Link>
          <span>›</span>
          <span className="font-semibold text-primary">
            {sectionNo}. {section.title}
          </span>
        </div>

        {/* header */}
        <div className="mt-3 flex flex-wrap items-center gap-3">
          <h1 className="m-0 text-[26px] leading-snug text-ink">
            {sectionNo}. {section.title}
          </h1>
          <span className="rounded-pill bg-accent-surface px-3 py-1 text-[12px] font-semibold text-primary">
            {sectionNo}/{sections.length}
          </span>
          {previewBadge && (
            <span className="rounded-pill border border-primary/40 bg-canvas px-3 py-1 text-[12px] font-semibold text-primary">
              검수 미리보기 · 미발행
            </span>
          )}

        </div>

        {/* 편집 모드 안내 / 에러 배너 */}
        {editing && (
          <div className="mt-3 rounded-card border border-primary/30 bg-accent-surface px-4 py-2.5 text-[12.5px] text-primary">
            편집 모드{" "}
            <span className="rounded-pill bg-canvas px-1.5 py-0.5 text-[10px] font-bold text-faint">
              v4
            </span>{" "}
            — 파란 영역을 클릭해 본문을 직접 수정합니다. 볼드 <b>Cmd/Ctrl+B</b>,
            기울임 <b>Cmd/Ctrl+I</b>, 강제 줄바꿈 <b>Shift+Enter</b>, 새 문단 <b>Enter</b>. 블록
            사이에 마우스를 올리면 <b>+ 텍스트</b>·<b>+ 시각자료</b>(이 챕터의 자료를 골라 배치)로
            추가하고, 블록 우상단에서 <b>↑ ↓</b>로 위아래 이동, <b>✕ 삭제</b>(텍스트)·
            <b>🙈 숨김</b>(시각자료 — 삭제가 아니라 보관되어 다시 배치 가능)을 할 수 있습니다(저장
            전까지는 초안). 필드마다 <b>플랫폼 보기·마크다운 보기</b> 토글, 필드 클릭 시{" "}
            <b>서식 툴바</b>. 저장·취소는 위 고정 바에서 언제든. 수식·코드·시각자료 내용은
            잠금(배치만 편집).
          </div>
        )}
        {/* 스티키 바 — 페이지 어디서든 편집/저장 가능(2026-07-08, 사용자 요청) */}
        <div className="sticky top-0 z-[2] mt-5 border-b-2 border-ink bg-canvas pb-2.5 pt-1">
          <div className="flex items-center justify-between gap-3">
            <h2 className="m-0 text-[16px] font-bold text-ink">개념</h2>
            <div className="flex items-center gap-2">
              {hasDepth && !editing && <DepthToggle depth={depth} onChange={setDepth} />}
              {canEdit &&
                (editing ? (
                  <>
                    <button
                      type="button"
                      onClick={cancelEdit}
                      disabled={saving}
                      className="rounded-btn px-3 py-1 text-[13px] font-semibold text-secondary transition-colors hover:text-ink disabled:opacity-50"
                    >
                      취소
                    </button>
                    <button
                      type="button"
                      onClick={onSave}
                      disabled={saving}
                      className="rounded-btn border border-primary bg-primary px-4 py-1 text-[13px] font-bold text-on-dark transition-transform active:scale-[0.98] disabled:opacity-60"
                    >
                      {saving ? "저장 중…" : "저장"}
                    </button>
                  </>
                ) : (
                  <button
                    type="button"
                    onClick={startEdit}
                    className="rounded-btn border border-hairline px-3 py-1 text-[13px] font-semibold text-primary transition-colors hover:border-primary"
                  >
                    ✏️ 편집
                  </button>
                ))}
            </div>
          </div>
          {saveError && (
            <div className="mt-2 rounded-card border border-err-border bg-err-surface px-4 py-2 text-[12.5px] text-err">
              {saveError}
            </div>
          )}
        </div>

        {/* body + viz — flow(신규 정본) 우선, 부재 시 레거시 폴백 */}
        <ConceptEditProvider editing={editing} registryRef={registryRef}>
          <article className="mt-5">
            {flow?.length ? (
              <ConceptFlow
                flow={flow}
                viz={viz}
                editPathBase="body.flow"
                sectionId={section.id}
                editor={
                  editing && draftFlow
                    ? {
                        entries: draftFlow,
                        onAdd: addTextBlock,
                        onAddVisual: addVisualBlock,
                        onDelete: deleteBlock,
                        onMove: moveBlock,
                      }
                    : undefined
                }
              />
            ) : (
              <>
                {/* 상단 정리 카드 — depth 토글과 무관하게 항상 표시(시각자료는 아래 본문 것만 렌더) */}
                {section.summary && <SummaryCard summary={section.summary} />}
                {legacyBodyMd !== undefined ? (
                  <EditableMarkdown path="body.body_md" body={legacyBodyMd} />
                ) : (
                  <MarkdownKatex body={body?.body_md ?? ""} />
                )}
                {body?.media?.map((vizId) => {
                  const item = viz?.index.items.find((v) => v.id === vizId);
                  const html = viz?.assets[vizId];
                  if (!item || !html) return null;
                  return <VisualizationFrame key={vizId} item={item} html={html} />;
                })}
                {/* 읽기 전용 예시 코드 셀 — depth 토글과 무관하게 항상 표시 */}
                {section.code_illustration && (
                  <CodeIllustration
                    code={section.code_illustration}
                    pathPrefix="code_illustration"
                  />
                )}
              </>
            )}
          </article>
        </ConceptEditProvider>

        {/* prev / next */}
        <nav className="mt-10 flex items-stretch justify-between gap-3 border-t border-hairline pt-5">
          {prev ? (
            <Link
              href={`/lessons/${lessonId}/s/${sectionNo - 1}`}
              className="group flex min-w-0 max-w-[46%] flex-col rounded-card border border-hairline px-4 py-3 transition-colors hover:border-primary"
            >
              <span className="text-[11.5px] text-faint">← 이전</span>
              <span className="truncate text-[13.5px] font-semibold text-ink group-hover:text-primary">
                {prev.title}
              </span>
            </Link>
          ) : (
            <span />
          )}
          {next ? (
            <button
              type="button"
              onClick={() => completeAndGo(`/lessons/${lessonId}/s/${sectionNo + 1}`)}
              className="group flex min-w-0 max-w-[46%] flex-col items-end rounded-card border border-hairline px-4 py-3 text-right transition-colors hover:border-primary"
            >
              <span className="text-[11.5px] text-faint">다음 →</span>
              <span className="truncate text-[13.5px] font-semibold text-ink group-hover:text-primary">
                {next.title}
              </span>
            </button>
          ) : nextChapter ? (
            <button
              type="button"
              onClick={() => completeAndGo(nextChapter.href)}
              className="group flex min-w-0 max-w-[46%] flex-col items-end rounded-card border border-primary bg-primary px-4 py-3 text-right transition-transform active:scale-[0.98]"
            >
              <span className="text-[11.5px] text-white/80">다음 챕터 →</span>
              <span className="truncate text-[13.5px] font-bold text-on-dark">
                {nextChapter.title}
              </span>
            </button>
          ) : (
            <button
              type="button"
              onClick={() => completeAndGo("/curriculum")}
              className="rounded-card border border-primary bg-primary px-5 py-3 text-[13.5px] font-bold text-on-dark transition-transform active:scale-[0.98]"
            >
              챕터 완료 — 커리큘럼으로 ✓
            </button>
          )}
        </nav>
      </div>
    </div>
    </CurriculumToc>
  );
}

/** ApiError(code/detail) → 사용자용 한국어 메시지. */
function describeSaveError(e: unknown): string {
  if (e instanceof ApiError) {
    const detail =
      e.detail == null
        ? ""
        : typeof e.detail === "string"
          ? ` (${e.detail})`
          : ` (${JSON.stringify(e.detail)})`;
    switch (e.code) {
      case "EDIT_CONFLICT":
        return `다른 세션에서 먼저 저장되었습니다${detail}. 페이지를 새로고침한 뒤 다시 시도하세요(덮어쓰면 상대 변경분이 사라집니다).`;
      case "EDIT_FORBIDDEN_STATUS":
        return `현재 상태에서는 편집할 수 없습니다${detail}. 편집 가능 상태는 draft·in_review이며, 발행본은 새 버전 분기가 필요합니다.`;
      case "CONCEPT_INVALID":
        return `문서 구조 검증에 실패했습니다${detail}. 저장이 취소되었습니다(변경분은 유지됩니다).`;
      case "FORBIDDEN":
        return "편집 권한이 없습니다.";
      case "LESSON_NOT_FOUND":
        return "레슨을 찾을 수 없습니다(비가시/미발행).";
      case "CONTENT_EXPORT_FAILED":
        return "저장에 실패했습니다(콘텐츠 파일 내보내기). 잠시 후 다시 시도하세요.";
      default:
        return `저장에 실패했습니다: ${e.code || e.message}${detail}`;
    }
  }
  return e instanceof Error ? `저장에 실패했습니다: ${e.message}` : "저장에 실패했습니다.";
}
