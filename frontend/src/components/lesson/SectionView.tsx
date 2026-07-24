"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import type {
  ConceptDoc,
  ConceptFlowBlock,
  Difficulty,
  Lesson,
  MarkdownCell,
  Notebook,
  NotebookCell,
  Stack,
  VizBundle,
} from "@/lib/types";
import {
  ApiError,
  getCurriculum,
  putConcept,
  putNotebook,
  putSectionProgress,
} from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import { getStoredUser } from "@/lib/auth";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { VisualizationFrame } from "@/components/concept/VisualizationFrame";
import { SummaryCard } from "@/components/concept/SummaryCard";
import { CodeIllustration } from "@/components/concept/CodeIllustration";
import { ConceptFlow } from "@/components/concept/ConceptFlow";
import { ConceptEditProvider } from "@/components/lesson/edit/ConceptEditContext";
import { EditableMarkdown } from "@/components/lesson/edit/EditableMarkdown";
import { setByPath } from "@/components/lesson/edit/paths";
import {
  applyNotebookEdits,
  NotebookEditRegistry,
} from "@/components/lesson/edit/notebookPaths";
import type { NotebookEditOps } from "@/components/notebook/NotebookEditContext";
import { SectionPractice } from "@/components/notebook/SectionPractice";
import {
  fetchRelatedConcept,
  RelatedConceptsButton,
  RelatedPeekBody,
  RelatedPeekOverlay,
  type RelatedDoc,
  type RelatedTitleMap,
} from "./RelatedConcepts";
import { TRACK_TITLE } from "./LessonView";
import { CurriculumToc } from "./CurriculumToc";
import { ResizableSplit } from "./ResizableSplit";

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
  notebook = null,
  sectionNo,
  previewBadge = false,
}: {
  lessonId: string;
  lesson: Lesson;
  concept: ConceptDoc;
  viz?: VizBundle | null;
  /** 레슨 노트북 전체. 현재 절의 binds_cells로 걸러 우측 실습 pane을 만든다. */
  notebook?: Notebook | null;
  /** 1-based — concept.sections 순서(=커리큘럼 sub_topics 순서) */
  sectionNo: number;
  previewBadge?: boolean;
}) {
  const router = useRouter();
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

  // ---- 노트북(실습) 인라인 편집 상태 — 슬라이스4 ----
  // 개념과 **독립 토큰·독립 registry·독립 PUT**이다(계약 §2.5 D-A, §6.1, §6.4 D-F).
  const [notebookDoc, setNotebookDoc] = useState<Notebook | null>(notebook);
  const [notebookToken, setNotebookToken] = useState<string | undefined>(
    notebook?.updated_at
  );
  // 스냅샷 보존 registry — study↔problem 모드 전환으로 필드가 언마운트돼도 마지막 값을
  // 잃지 않는다(계약 §6.3의 함정).
  const nbRegistryRef = useRef<NotebookEditRegistry>(new NotebookEditRegistry());
  // 편집 세션 초안(값 + markdown 구조). 저장 성공 시에만 notebookDoc로 승격.
  const [draftNotebook, setDraftNotebook] = useState<Notebook | null>(null);
  // 이 절의 binds_cells 초안 — markdown 셀 추가/삭제가 개념 쪽 참조와 함께 움직인다.
  const [draftBinds, setDraftBinds] = useState<string[] | null>(null);
  // 구조가 바뀌면 실습 서브트리를 통째로 재마운트한다(인덱스 기반 registry 경로가
  // 어긋나는 것을 막는 가장 단순하고 안전한 방법).
  const [draftVersion, setDraftVersion] = useState(0);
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
  // 숨긴 코드 셀 보관 풀(세션 내, 2026-07-16) — 시각자료와 동일 모델. 코드 셀은 외부
  // id가 없어 보관 시의 안정 키(k)로 식별하고, 재배치 시 편집한 설명까지 복원한다.
  const [hiddenCode, setHiddenCode] = useState<
    Array<{ k: string; block: Extract<ConceptFlowBlock, { type: "code" }> }>
  >([]);

  const m = lesson.metadata;
  const sections = concept.sections;
  const idx = sectionNo - 1;
  const section = sections[idx];
  const prev = idx > 0 ? sections[idx - 1] : null;
  const next = idx < sections.length - 1 ? sections[idx + 1] : null;

  // ---- 관련 개념 같이보기(2026-07-21 v2) — 노션식 사이드 피크 드로어 ----
  const related = m.related_lessons ?? [];
  const [relTitles, setRelTitles] = useState<RelatedTitleMap>({});
  // 드로어에 열린 챕터(한 번에 한 장) + 문서 캐시(다시 열면 즉시)
  const [peekId, setPeekId] = useState<string | null>(null);
  const [relDocs, setRelDocs] = useState<Record<string, RelatedDoc>>({});
  // lg 오버레이 모드의 좌측 경계 — 노트북 페인의 왼쪽 끝(뷰포트 px)
  const practiceWrapRef = useRef<HTMLDivElement | null>(null);
  const [peekLeft, setPeekLeft] = useState<number | null>(null);

  // 커리큘럼에서 현재 챕터 번호(상단 바 브레드크럼)와, 마지막 섹션에서 이어지는
  // 다음 챕터 1번 목차 링크, 관련 개념 드롭다운용 챕터 제목 맵을 함께 계산한다.
  const [chapterNo, setChapterNo] = useState<number | null>(null);
  const [nextChapter, setNextChapter] = useState<{ href: string; title: string } | null>(null);
  useEffect(() => {
    let alive = true;
    void getCurriculum()
      .catch(() => null)
      .then((curriculum) => {
        if (!alive || !curriculum) return;
        // 관련 개념 표시용 — 전 트랙 lessonId → {챕터 제목, 교과목명}
        const titles: RelatedTitleMap = {};
        for (const t of curriculum.tracks) {
          for (const lv of t.levels) {
            for (const ls of lv.lessons) {
              titles[`${t.id}.${ls.slug}`] = { title: ls.title, trackTitle: t.title };
            }
          }
        }
        setRelTitles(titles);
        const dot = lessonId.indexOf(".");
        if (dot < 0) return;
        const trackId = lessonId.slice(0, dot);
        const slug = lessonId.slice(dot + 1);
        const track = curriculum.tracks.find((t) => t.id === trackId);
        const flat = track?.levels.flatMap((lv) => lv.lessons) ?? [];
        const curIdx = flat.findIndex((ls) => ls.slug === slug);
        if (curIdx >= 0) setChapterNo(curIdx + 1);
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
  }, [lessonId]);

  /** 드로어 열기 — 문서는 최초 1회만 로드(캐시), 이후엔 즉시 표시. */
  function openRelated(relId: string) {
    setPeekId(relId);
    if (relDocs[relId]) return;
    setRelDocs((d) => ({ ...d, [relId]: { state: "loading" } }));
    void fetchRelatedConcept(relId)
      .catch(() => null)
      .then((bundle) => {
        setRelDocs((d) => ({
          ...d,
          [relId]: bundle
            ? { state: "ready", concept: bundle.concept, viz: bundle.viz }
            : { state: "error" },
        }));
      });
  }

  // lg 오버레이 모드 — 노트북 페인의 왼쪽 끝을 측정해 드로어 좌측 경계로 쓴다
  // (스플리터 드래그·창 리사이즈에 추종). 개념 전용 챕터는 인플로우 패널이라 불요.
  useEffect(() => {
    if (!peekId) return;
    const el = practiceWrapRef.current;
    if (!el) return;
    const update = () => {
      const rect = el.getBoundingClientRect();
      setPeekLeft(rect.width > 0 ? Math.max(rect.left, 0) : null);
    };
    update();
    window.addEventListener("resize", update);
    const ro = new ResizeObserver(update);
    ro.observe(el);
    return () => {
      window.removeEventListener("resize", update);
      ro.disconnect();
    };
  }, [peekId]);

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

  // 언마운트로 확정된 노트북 편집값을 초안 문서에 되돌려 심는다. 스냅샷만으로는
  // 부족하다 — 모드를 되돌아오면 필드가 재마운트되며 `props.value`(원본) 기준의 새
  // getter가 스냅샷을 덮어쓰기 때문이다. 초안에 커밋해 두면 재마운트가 편집된 값을
  // 읽어 두 경로가 같은 값으로 수렴한다(계약 §6.3).
  useEffect(() => {
    const registry = nbRegistryRef.current;
    registry.onCommit = (path, value) => {
      setDraftNotebook((prev) =>
        prev ? applyNotebookEdits(prev, new Map([[path, () => value]])) : prev
      );
    };
    return () => {
      registry.onCommit = null;
    };
  }, []);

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

  // 절별 실습 바인딩(B안 계약 §2) — binds_cells에 나열된 셀 중 노트북에 실제로 존재하는
  // 것만 실습으로 인정한다. 없으면(수학 트랙 등) 기존 단일 컬럼 개념 레이아웃 유지.
  // 편집 중에는 초안(구조 편집 반영본)을 정본으로 삼는다.
  const activeNotebook = (editing ? draftNotebook : notebookDoc) ?? notebookDoc;
  const activeBinds = (editing ? draftBinds : section.binds_cells) ?? section.binds_cells ?? [];
  const notebookCellIds = new Set((activeNotebook?.cells ?? []).map((c) => c.id));
  const boundCellIds = activeBinds.filter((id) => notebookCellIds.has(id));
  const hasPractice = activeNotebook !== null && boundCellIds.length > 0;

  // 전 트랙 단일 본문(이중 깊이 폐지, F-DEPTH-001) — 레거시 depth 데이터는 easy 우선 폴백
  const body = section.body ?? section.depth?.easy;
  // math 신규 표준: flow 존재 시 렌더 정본(레거시 필드 미렌더, content-schema §3.2)
  const flow = section.body?.flow;
  const legacyBodyMd = section.body?.body_md;

  // 드로어 본문 — 오버레이(고정)와 인플로우 패널(개념 전용 lg)이 공유
  const peekInfo = peekId ? relTitles[peekId] : undefined;
  const peekBody = peekId ? (
    <RelatedPeekBody
      lessonId={peekId}
      title={peekInfo?.title ?? peekId}
      trackTitle={
        peekInfo?.trackTitle ?? TRACK_TITLE[peekId.split(".")[0]] ?? peekId.split(".")[0]
      }
      doc={relDocs[peekId]}
      onClose={() => setPeekId(null)}
    />
  ) : null;

  function completeAndGo(href: string) {
    void putSectionProgress({
      lesson_id: lessonId,
      section_id: section.id,
      state: "completed",
    });
    router.push(href);
  }

  function startEdit() {
    setPeekId(null); // 편집은 노트북 페인을 쓰므로 드로어를 닫는다
    setSaveError(null);
    registryRef.current.clear();
    nbRegistryRef.current.clear();
    setDraftNotebook(notebookDoc ? structuredClone(notebookDoc) : null);
    setDraftBinds(section.binds_cells ? [...section.binds_cells] : null);
    setDraftVersion((v) => v + 1);
    setHiddenViz([]);
    setHiddenCode([]);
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
    setDraftNotebook(null);
    setDraftBinds(null);
    setHiddenViz([]);
    setHiddenCode([]);
    registryRef.current.clear();
    nbRegistryRef.current.clear();
  }

  /* ---------- 노트북 구조 편집 (계약 §1.1 "편집 가능(조건부)" 범위) ----------
   * 코드 셀의 집합·상대 순서는 잠금이라 대응 연산이 없다. markdown 셀의 이동은
   * 코드 셀끼리의 상대 순서를 바꾸지 않으므로 안전하다.
   *
   * 모든 연산은 (1) registry를 초안에 flush → (2) 구조 변경 → (3) registry 비우고
   * draftVersion을 올려 서브트리 재마운트, 순서로 진행한다. 인덱스 기반 경로
   * (`hints.{i}`)가 구조 변경 후에도 유효하도록 만드는 유일하게 단순한 방법이다. */
  function mutateNotebookDraft(fn: (cells: NotebookCell[]) => void) {
    setDraftNotebook((prev) => {
      if (!prev) return prev;
      const flushed = applyNotebookEdits(prev, nbRegistryRef.current);
      fn(flushed.cells);
      return flushed;
    });
    nbRegistryRef.current.clear();
    setDraftVersion((v) => v + 1);
  }

  /** V3 제약(`^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$`) + 문서 내 유일을 만족하는 새 셀 id. */
  function nextMarkdownId(cells: NotebookCell[]): string {
    const taken = new Set(cells.map((c) => c.id));
    for (let n = 1; ; n++) {
      const id = `md-new-${n}`;
      if (!taken.has(id)) return id;
    }
  }

  const notebookEditOps: NotebookEditOps = {
    addMarkdownAfter(afterCellId) {
      const bound = new Set(activeBinds);
      mutateNotebookDraft((cells) => {
        const id = nextMarkdownId(cells);
        // V5: markdown 셀의 source는 비어 있으면 안 된다 → 자리표시 문구로 시드.
        const cell: MarkdownCell = {
          id,
          type: "markdown",
          source: "새 설명을 입력하세요.",
        };
        const at = afterCellId ? cells.findIndex((c) => c.id === afterCellId) : -1;
        if (at >= 0) {
          cells.splice(at + 1, 0, cell);
        } else {
          const firstBound = cells.findIndex((c) => bound.has(c.id));
          cells.splice(firstBound >= 0 ? firstBound : cells.length, 0, cell);
        }
        // 새 셀이 이 절의 실습에 실제로 나타나려면 개념의 binds_cells가 참조해야 한다
        // (SectionView가 binds_cells로 실습 pane을 구성). 개념 PUT이 먼저 나가므로
        // 참조 추가는 노트북에 셀이 생기기 전에 반영된다.
        setDraftBinds((b) => [...(b ?? []), id]);
      });
    },
    deleteMarkdown(cellId) {
      mutateNotebookDraft((cells) => {
        const at = cells.findIndex((c) => c.id === cellId);
        if (at < 0 || cells[at].type !== "markdown") return;
        cells.splice(at, 1);
        // D-6 가드: binds_cells가 참조 중인 셀을 지우면 서버가 422로 막는다.
        // 개념 PUT이 먼저 나가므로 여기서 참조를 함께 제거하면 순서상 안전하다.
        setDraftBinds((b) => (b ?? []).filter((id) => id !== cellId));
      });
    },
    moveMarkdown(cellId, dir) {
      const bound = new Set(activeBinds);
      mutateNotebookDraft((cells) => {
        // 이동은 **보이는(=바인딩된) 이웃**과의 교환으로 정의한다. 전체 배열의 물리적
        // 이웃과 바꾸면 이 절에 보이지 않는 셀을 건너뛰며 화면에서 사라질 수 있다.
        const visible = cells.filter((c) => bound.has(c.id));
        const vi = visible.findIndex((c) => c.id === cellId);
        const neighbor = vi < 0 ? undefined : visible[vi + dir];
        if (vi < 0 || !neighbor) return;
        const from = cells.findIndex((c) => c.id === cellId);
        if (from < 0 || cells[from].type !== "markdown") return;
        const [cell] = cells.splice(from, 1);
        const nAt = cells.findIndex((c) => c.id === neighbor.id);
        cells.splice(dir === -1 ? nAt : nAt + 1, 0, cell);
      });
    },
    addHint(cellId, stack, difficulty) {
      mutateNotebookDraft((cells) => {
        const v = findVariant(cells, cellId, stack, difficulty);
        if (v) v.hints = [...(v.hints ?? []), "새 힌트를 입력하세요."];
      });
    },
    removeHint(cellId, stack, difficulty, index) {
      mutateNotebookDraft((cells) => {
        const v = findVariant(cells, cellId, stack, difficulty);
        if (!v?.hints) return;
        const next = v.hints.filter((_, i) => i !== index);
        // 빈 배열 대신 키 생략 — 응답에서 생략되는 optional 키는 요청에서도 생략한
        // 상태로 왕복해야 한다(계약 §2.2).
        if (next.length === 0) delete v.hints;
        else v.hints = next;
      });
    },
  };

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
      // 코드 셀도 동일 — 편집 중인 설명(explanation_md)까지 보관 풀로.
      if (entry && entry.block.type === "code") {
        const cblock = entry.block;
        const getter = registryRef.current.get(`flow.${entry.k}.explanation_md`);
        const explanation_md = getter ? getter() : cblock.explanation_md;
        setHiddenCode((h) => [...h, { k: entry.k, block: { ...cblock, explanation_md } }]);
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
  /** 숨긴 코드 셀 재배치 — 보관 시의 안정 키(hiddenKey)로 식별, 편집한 설명까지 복원.
   *  (신규 코드 셀 작성은 미지원 — 코드 본문 잠금 정책 유지, 2026-07-16 사용자 확정) */
  function addCodeBlock(index: number, hiddenKey: string) {
    const hidden = hiddenCode.find((h) => h.k === hiddenKey);
    if (!hidden) return;
    const block = structuredClone(hidden.block);
    setHiddenCode((h) => h.filter((x) => x.k !== hiddenKey));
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
    // 이 절의 binds_cells 초안(markdown 셀 추가·삭제와 연동) 반영
    if (draftBinds) sec.binds_cells = draftBinds;

    // 노트북 초안 = 구조 초안 + registry의 최신 값(스냅샷 포함)
    const nextNotebook = draftNotebook
      ? applyNotebookEdits(draftNotebook, nbRegistryRef.current)
      : null;

    /* 계약 §6.4 D-F — 진입점은 하나, 저장은 문서별 독립 PUT 2회.
     * 1) dirty 검사로 흔한 경우 PUT 1회 → 부분 실패 표면이 대부분의 세션에서 0
     * 2) **개념 먼저**. 개념 실패 시 노트북 PUT을 아예 보내지 않아 "노트북만 저장됨"
     *    상태가 생기지 않는다(상태 공간이 절반으로 줄어든다).
     * 3) 부분 실패 시 편집 모드를 유지하고 성공한 쪽 토큰만 갱신 → 재저장은 실패한
     *    쪽만 다시 쏘므로 자동으로 멱등하다. */
    const conceptDirty = !docEqual(nextDoc, concept);
    const notebookDirty =
      nextNotebook !== null && !docEqual(stripToken(nextNotebook), stripToken(notebookDoc));

    if (!conceptDirty && !notebookDirty) {
      // 네트워크 0회 — 아무것도 바뀌지 않았다
      setSaving(false);
      closeEdit();
      return;
    }

    if (conceptDirty) {
      try {
        const resp = await putConcept(lessonId, nextDoc, updatedAt);
        setConcept(resp.concept);
        setUpdatedAt(resp.updated_at);
      } catch (e) {
        setSaveError(describeSaveError(e));
        setSaving(false);
        return; // 노트북 PUT 미발사
      }
    }

    if (notebookDirty && nextNotebook) {
      try {
        const resp = await putNotebook(lessonId, nextNotebook, notebookToken);
        setNotebookDoc(resp.notebook);
        setNotebookToken(resp.updated_at);
      } catch (e) {
        // 개념은 이미 저장됐을 수 있다 — 어느 쪽이 저장됐는지 명시하지 않으면
        // 사용자가 개념 변경분까지 다시 입력하게 된다(계약 §6.4-4).
        setSaveError(
          conceptDirty
            ? `개념은 저장되었습니다. 실습 저장에 실패했습니다: ${describeSaveError(e)}`
            : describeSaveError(e)
        );
        // 편집 모드 유지 + 노트북 초안 유지(재저장 시 노트북만 재시도된다)
        setDraftNotebook(nextNotebook);
        nbRegistryRef.current.clear();
        setDraftVersion((v) => v + 1);
        setSaving(false);
        return;
      }
    }

    setSaving(false);
    closeEdit();
  }

  /** 저장 성공 후 편집 세션 정리(취소와 달리 초안 값은 이미 서버 응답으로 승격됨). */
  function closeEdit() {
    setEditing(false);
    setDraftFlow(null);
    setDraftNotebook(null);
    setDraftBinds(null);
    registryRef.current.clear();
    nbRegistryRef.current.clear();
  }

  return (
    <CurriculumToc lessonId={lessonId} sectionNo={sectionNo}>
    <div className="min-h-screen bg-canvas">
      {/* 실습 바인딩이 있거나 사이드 피크가 열려 있으면 전폭, 아니면 읽기 폭.
          개념 전용 + 피크(lg): 드로어 폭만큼 우측 패딩을 넣어 개념 전체가 드로어에
          가려지지 않고 자연스럽게 밀려난다(패딩 전환 애니메이션, RelatedConcepts의
          드로어 폭 clamp와 짝) — 개념+노트북 챕터와 동일한 오버레이 UX(2026-07-21 통일). */}
      <div
        className={
          hasPractice
            ? "w-full px-5 pb-24 pt-6"
            : peekId !== null
              ? "w-full px-5 pb-24 pt-6 transition-[padding] duration-300 ease-out lg:pr-[calc(20px+clamp(400px,42vw,640px))]"
              : "mx-auto max-w-[820px] px-6 pb-24 pt-6"
        }
      >
        {/* breadcrumb 행 (시안 학습 상단 바의 내용) — 트랙 / 챕터 N · 챕터명 / 목차 N + 상태 */}
        <div className="flex flex-wrap items-center gap-2 text-[13px] text-muted">
          <Link href="/curriculum" className="truncate transition-colors hover:text-ink">
            {TRACK_TITLE[m.track] ?? m.track}
          </Link>
          <span className="text-faint">/</span>
          <Link href="/curriculum" className="truncate transition-colors hover:text-ink">
            {chapterNo ? `챕터 ${chapterNo} · ` : ""}
            {m.title}
          </Link>
          <span className="text-faint">/</span>
          <span className="whitespace-nowrap font-medium text-ink">목차 {sectionNo}</span>
          <span className="ml-auto flex shrink-0 items-center gap-2.5">
            {previewBadge && (
              <span className="rounded-[3px] border border-primary/40 px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-primary">
                검수 미리보기 · 미발행
              </span>
            )}
            <span className="rounded-[3px] bg-tag-blue-bg px-2 py-0.5 text-[12px] font-medium leading-[1.2] text-tag-blue-text">
              공부 중
            </span>
            <span className="text-[13px] text-muted">
              {sectionNo} / {sections.length}
            </span>
          </span>
        </div>

        {/* header — eyebrow + 제목(시안 Section.dc.html) */}
        <div className="mt-6">
          <span className="block text-[12px] font-semibold uppercase tracking-[1px] text-muted">
            개념 · Section {sectionNo}
          </span>
          <h1 className="m-0 mt-2 text-[28px] font-bold leading-[1.25] tracking-[-0.25px] text-ink">
            {section.title}
          </h1>
        </div>

        {/* 스티키 바 — 편집 컨트롤(권한자) + 관련 개념 같이보기(모든 학습자) */}
        {(canEdit || related.length > 0) && (
          <div className="sticky top-0 z-[5] mt-5 flex items-center gap-3 border-b border-hairline bg-canvas pb-2.5 pt-2">
            <span className="text-[13px] font-semibold text-ink">개념</span>
            <div className="ml-auto flex items-center gap-2">
              {!editing && (
                <RelatedConceptsButton
                  related={related}
                  titles={relTitles}
                  openId={peekId}
                  onOpen={openRelated}
                />
              )}
              {canEdit && (editing ? (
                  <>
                    <button
                      type="button"
                      onClick={cancelEdit}
                      disabled={saving}
                      className="px-1.5 text-[13px] font-medium text-secondary transition-colors hover:text-ink disabled:opacity-50"
                    >
                      취소
                    </button>
                    <button
                      type="button"
                      onClick={onSave}
                      disabled={saving}
                      className="rounded-[3px] bg-primary px-3.5 py-[7px] text-[13px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active disabled:opacity-60"
                    >
                      {saving ? "저장 중…" : "저장"}
                    </button>
                  </>
                ) : (
                  <button
                    type="button"
                    onClick={startEdit}
                    className="rounded-[3px] border border-border-input px-3 py-[6px] text-[13px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
                  >
                    ✏️ 편집
                  </button>
                ))}
            </div>
          </div>
        )}

        {/* 편집 모드 안내 / 에러 배너 */}
        {editing && (
          <div className="mt-4 rounded-card border border-primary/30 bg-accent-surface px-4 py-2.5 text-[12.5px] text-primary">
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
            {hasPractice && (
              <>
                {" "}
                실습(우측)은 <b>설명 문구·학습 목표·힌트</b>만 편집합니다. 코드·빈칸·블록·
                출력은 잠금입니다 — 출력은 실제 실행 결과여야 하는데 브라우저에서는 코드를
                실행할 수 없기 때문입니다.
              </>
            )}
          </div>
        )}
        {saveError && (
          <div className="mt-4 rounded-card border border-err-border bg-err-surface px-4 py-2 text-[12.5px] text-err">
            {saveError}
          </div>
        )}

        {/* body + viz — flow(신규 정본) 우선, 부재 시 레거시 폴백.
            실습 바인딩이 있으면 좌(개념)+우(그 절의 실습) 전폭 2단 + 리사이저블
            스플리터(ResizableSplit, 30~70%·더블클릭 리셋), 없으면 단일 컬럼. */}
        {(() => {
          const conceptArticle = (
        <ConceptEditProvider editing={editing} registryRef={registryRef}>
          <article className="mt-7">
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
                        hiddenCode,
                        onAdd: addTextBlock,
                        onAddVisual: addVisualBlock,
                        onAddCode: addCodeBlock,
                        onDelete: deleteBlock,
                        onMove: moveBlock,
                      }
                    : undefined
                }
              />
            ) : (
              <>
                {/* 상단 정리 카드 — 항상 표시(시각자료는 아래 본문 것만 렌더) */}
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
                {/* 읽기 전용 예시 코드 셀 — 항상 표시 */}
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
          );
          if (hasPractice && activeNotebook) {
            /* 개념+노트북: 원래 2단 레이아웃 그대로 — 드로어는 고정 오버레이로
               노트북 위에 얹힌다(개념 영역 불침범, 아래 peek 렌더 참조). */
            return (
              <ResizableSplit
                leftClassName=""
                rightClassName="ssb-scroll self-stretch lg:sticky lg:top-4 lg:max-h-[calc(100vh-32px)] lg:self-start lg:overflow-y-auto"
                left={
                  /* 페인이 넓어져도 산문 읽기 폭은 개념 전용과 같은 820px 캡 */
                  <div className="mx-auto w-full max-w-[820px]">{conceptArticle}</div>
                }
                right={
                  /* 회색 데스크 + 흰 노트북 시트 — 조립은 PracticePane(SectionPractice
                     경유). ref는 드로어의 좌측 경계 측정용(개념 불침범 보장). */
                  <div ref={practiceWrapRef}>
                    <SectionPractice
                      // 구조 편집 후 재마운트 — 인덱스 기반 registry 경로를 초기화한다
                      key={`practice:${draftVersion}`}
                      notebookId={lessonId}
                      notebook={activeNotebook}
                      bindsCells={boundCellIds}
                      editing={editing}
                      registryRef={nbRegistryRef}
                      editOps={editing ? notebookEditOps : null}
                    />
                  </div>
                }
              />
            );
          }
          if (peekId !== null) {
            /* 개념 전용 + 드로어: 컨테이너의 우측 패딩(드로어 폭)이 공간을 비워
               개념이 왼쪽으로 밀려난다 — 본문은 읽기 폭 캡으로 그 안에서 중앙 정렬. */
            return <div className="mx-auto w-full max-w-[820px]">{conceptArticle}</div>;
          }
          return conceptArticle;
        })()}

        {/* 사이드 피크 고정 오버레이 — 두 챕터 유형 공통 UX. 개념+노트북 챕터는
            좌측 경계 = 측정된 노트북 페인 왼쪽 끝(개념 불침범), 개념 전용 챕터는
            고정 폭 + 본문 패딩 짝(위 컨테이너 주석). 우측은 SideRail 안쪽. */}
        {peekId !== null && !editing && (
          <RelatedPeekOverlay
            leftPx={hasPractice ? peekLeft : null}
            onClose={() => setPeekId(null)}
          >
            {peekBody}
          </RelatedPeekOverlay>
        )}

        {/* 하단 내비 (시안): ← 이전/커리큘럼 · 목차 n/N · 완료하고 다음(앱블루) */}
        <nav className="mt-11 flex items-center gap-3 border-t border-hairline pt-5">
          {prev ? (
            <Link
              href={`/lessons/${lessonId}/s/${sectionNo - 1}`}
              title={prev.title}
              className="min-w-0 max-w-[40%] truncate rounded-[4px] border border-border-input bg-canvas px-4 py-2.5 text-[14px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
            >
              ← {prev.title}
            </Link>
          ) : (
            <Link
              href="/curriculum"
              className="rounded-[4px] border border-border-input bg-canvas px-4 py-2.5 text-[14px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
            >
              ← 커리큘럼
            </Link>
          )}
          <span className="ml-auto whitespace-nowrap text-[13px] text-muted">
            목차 {sectionNo} / {sections.length}
          </span>
          {next ? (
            <button
              type="button"
              onClick={() => completeAndGo(`/lessons/${lessonId}/s/${sectionNo + 1}`)}
              title={next.title}
              className="min-w-0 max-w-[46%] truncate rounded-[3px] bg-primary px-4 py-2.5 text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
            >
              완료하고 다음: {next.title} →
            </button>
          ) : nextChapter ? (
            <button
              type="button"
              onClick={() => completeAndGo(nextChapter.href)}
              title={nextChapter.title}
              className="min-w-0 max-w-[46%] truncate rounded-[3px] bg-primary px-4 py-2.5 text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
            >
              완료하고 다음 챕터: {nextChapter.title} →
            </button>
          ) : (
            <button
              type="button"
              onClick={() => completeAndGo("/curriculum")}
              className="rounded-[3px] bg-primary px-4 py-2.5 text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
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

/** 노트북 문서에서 편집자 한정 토큰 키를 제외한 사본 — dirty 비교용. */
function stripToken(doc: Notebook | null): Notebook | null {
  if (!doc) return null;
  const { updated_at: _t, ...rest } = doc;
  return rest as Notebook;
}

/**
 * 문서 동등성(dirty 검사). 비교 대상은 모두 같은 원본의 structuredClone 사본이라
 * 키 순서가 보존되므로 JSON 직렬화 비교로 충분하다.
 */
function docEqual(a: unknown, b: unknown): boolean {
  return JSON.stringify(a) === JSON.stringify(b);
}

/** 셀·구현(stack)·난이도로 변형을 찾는다. 없으면 undefined(방어적). */
function findVariant(
  cells: NotebookCell[],
  cellId: string,
  stack: Stack,
  difficulty: Difficulty
) {
  const cell = cells.find((c) => c.id === cellId);
  if (!cell || cell.type !== "code") return undefined;
  return cell.implementations.find((i) => i.stack === stack)?.variants[difficulty];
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
      case "NOTEBOOK_INVALID":
        return `실습 문서 구조 검증에 실패했습니다${detail}. 저장이 취소되었습니다(변경분은 유지됩니다).`;
      case "NOTEBOOK_LOCKED_FIELD_MODIFIED":
        return `편집할 수 없는 영역(코드·빈칸·출력)이 변경된 상태로 전송되었습니다${detail}. 페이지를 새로고침한 뒤 다시 시도하세요.`;
      case "NOTEBOOK_NOT_FOUND":
        return "이 레슨에는 실습 노트북이 없습니다(개념 전용). 실습 편집은 지원되지 않습니다.";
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
