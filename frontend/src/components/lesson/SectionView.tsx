"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { ButtonLink } from "@/components/ui/Button";
import { useRouter } from "next/navigation";
import type {
  ConceptDoc,
  ConceptFlowBlock,
  Difficulty,
  Lesson,
  LessonQuiz,
  MarkdownCell,
  Notebook,
  NotebookCell,
  Stack,
  VizBundle,
} from "@/lib/types";
import {
  ApiError,
  getCurriculum,
  postEvent,
  putConcept,
  putNotebook,
  putSectionProgress,
  refetchLessonDocsAuthed,
} from "@/lib/api";
import { DATA_SOURCE } from "@/lib/config";
import { getStoredUser } from "@/lib/auth";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { VisualizationFrame } from "@/components/concept/VisualizationFrame";
import { SummaryCard } from "@/components/concept/SummaryCard";
import { CodeIllustration } from "@/components/concept/CodeIllustration";
import { ConceptFlow, type FlowDraftEntry } from "@/components/concept/ConceptFlow";
import { ConceptEditProvider } from "@/components/lesson/edit/ConceptEditContext";
import { EditableMarkdown } from "@/components/lesson/edit/EditableMarkdown";
import { setByPath } from "@/components/lesson/edit/paths";
import {
  buildFlowFromDraft,
  insertEntry,
  moveEntry,
  moveIntoCollapse,
  moveOutOfCollapse,
  removeEntry,
  toDraftEntries,
  toggleDefaultOpen,
} from "@/components/lesson/edit/flowDraft";
import {
  applyNotebookEdits,
  NotebookEditRegistry,
} from "@/components/lesson/edit/notebookPaths";
import type { NotebookEditOps } from "@/components/notebook/NotebookEditContext";
import { SectionPractice } from "@/components/notebook/SectionPractice";
import { SectionQuizModal } from "@/components/lesson/SectionQuizModal";
import { ChapterQuizModal } from "@/components/lesson/ChapterQuizModal";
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

/** 개념+실습 절의 보기 모드 — 같이보기(기본) / 개념만 / 코드만 */
type ViewMode = "both" | "concept" | "code";

const VIEW_MODE_KEY = "ssenbai:section-view-mode";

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
  quiz: initialQuiz = null,
  sectionNo,
  previewBadge = false,
}: {
  lessonId: string;
  lesson: Lesson;
  concept: ConceptDoc;
  viz?: VizBundle | null;
  /** 레슨 노트북 전체. 현재 절의 binds_cells로 걸러 우측 실습 pane을 만든다. */
  notebook?: Notebook | null;
  /** 섹션 점검 문제(F-QUIZ-001) — 발행 문항만. 현재 절에 문항이 없으면 버튼을 숨긴다. */
  quiz?: LessonQuiz | null;
  /** 1-based — concept.sections 순서(=커리큘럼 sub_topics 순서) */
  sectionNo: number;
  previewBadge?: boolean;
}) {
  const router = useRouter();
  const [concept, setConcept] = useState<ConceptDoc>(initialConcept);

  /* ---- 잠긴 응답 보정(2026-08-06) ----
     이 페이지는 서버 컴포넌트가 콘텐츠를 읽어 넘겨준다. 접근 토큰은 localStorage에
     있어 서버 렌더가 들고 갈 수 없으므로, 서버가 받은 응답은 언제나 비로그인 응답이다.
     열람 게이트를 붙인 뒤로 **로그인한 사람에게도 2절부터 잠긴 화면**이 나갔다.
     로그인 상태라면 자기 토큰으로 한 번 더 받아 교체한다. 차단 자체는 여전히 서버가
     한다 — 비로그인은 이 경로로도 본문을 받지 못한다. */
  const [authChecked, setAuthChecked] = useState(false);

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
  // 문항도 잠금 보정 대상이라 상태로 든다(서버는 비로그인에게 1절 문항만 준다).
  const [quiz, setQuiz] = useState<LessonQuiz | null>(initialQuiz);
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
  // 접기 영역(2026-07-28)은 children으로 자식 블록을 갖는다(깊이 1). 자식도 **자기
  // 안정 키**를 가지므로 registry 경로는 중첩 여부와 무관하게 늘 `flow.{k}.{field}`다
  // — 접기 안팎으로 옮겨도 편집 중인 값이 따라간다.
  const [draftFlow, setDraftFlow] = useState<FlowDraftEntry[] | null>(null);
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

  // ---- 섹션 점검 문제(F-QUIZ-001) ----
  // 발행 문항이 있는 절에서만 버튼이 뜬다 — 저작 전 절에 빈 버튼을 두면
  // 학습자가 "눌렀는데 아무것도 없다"를 겪는다.
  const quizItems = (section && quiz?.sections[section.id]) || [];
  const [quizOpen, setQuizOpen] = useState(false);

  // ---- 장 진단(2026-08-06) — 장의 마지막 절에서만 연다 ----
  // 커리큘럼의 "진단 문제 풀기"와 같은 기능이다. 학습 전에는 커리큘럼에서 눌러 어디부터
  // 볼지 잡고, 학습 후에는 마지막 절에서 눌러 장 전체가 남았는지 확인한다.
  const [chapterQuizOpen, setChapterQuizOpen] = useState(false);
  const chapterQuizSections = useMemo(
    () => sections.map((s, i) => ({ id: s.id, title: s.title, no: i + 1 })),
    [sections]
  );
  const chapterQuizCount = useMemo(
    () =>
      chapterQuizSections.reduce(
        (n, s) => n + (quiz?.sections[s.id]?.length ?? 0),
        0
      ),
    [chapterQuizSections, quiz]
  );

  useEffect(() => {
    if (concept.locked !== true) return;
    if (getStoredUser() === null) {
      setAuthChecked(true); // 비로그인 — 잠금 안내가 맞다
      return;
    }
    let alive = true;
    void refetchLessonDocsAuthed(lessonId).then((docs) => {
      if (!alive) return;
      if (docs.concept) setConcept(docs.concept);
      if (docs.notebook) setNotebookDoc(docs.notebook);
      if (docs.quiz) setQuiz(docs.quiz);
      // 실패해도 잠금 안내로 떨어진다 — 토큰이 만료됐다면 그 안내가 맞다.
      setAuthChecked(true);
    });
    return () => {
      alive = false;
    };
  }, [concept.locked, lessonId]);

  // ---- 보기 모드(2026-07-27) — 개념+실습 절에서 한쪽만 보기 지원 ----
  // 기본은 같이보기. 선택은 localStorage에 남겨 절·챕터를 넘어가도 유지한다.
  const [viewMode, setViewMode] = useState<ViewMode>("both");
  useEffect(() => {
    const stored = localStorage.getItem(VIEW_MODE_KEY);
    if (stored === "both" || stored === "concept" || stored === "code") setViewMode(stored);
  }, []);
  function changeViewMode(next: ViewMode) {
    setViewMode(next);
    try {
      localStorage.setItem(VIEW_MODE_KEY, next);
    } catch {
      /* storage 불가 환경은 세션 내 상태만 유지 */
    }
  }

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
  // (보기 모드 전환 시에도 다시 측정 — 2단이 아니면 ref가 없어 그대로 빠져나가고,
  //  이때 오버레이는 고정 폭 모드로 렌더된다.)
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
  }, [peekId, viewMode, editing]);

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

  /* 비로그인 열람 게이트(2026-08-05) — 서버가 본문을 지운 절이면 안내만 그린다.
     제목과 목차는 그대로 두는 이유: 무엇을 배우는지 보여야 가입할 이유가 생긴다.
     실제 차단은 서버가 했고 이 화면은 그 사실을 설명할 뿐이다. */
  /* 로그인 여부를 확인하기 전에는 잠금 안내를 띄우지 않는다.
     초기 상태를 localStorage로 정하면 서버 렌더(항상 비로그인)와 첫 클라이언트
     렌더가 갈려 하이드레이션이 어긋난다. 그래서 서버·클라이언트 모두 이 중립 화면에서
     출발하고, 마운트 직후 토큰을 본 뒤에야 잠금 안내나 본문으로 간다 — 로그인한
     사람에게 "로그인하세요"가 한 프레임이라도 보이면 정말 막힌 줄 안다. */
  if (section.locked && !authChecked) {
    return (
      <div className="mx-auto max-w-[680px] px-6 py-24 text-center">
        <p className="text-[14px] text-muted">본문을 불러오는 중입니다…</p>
      </div>
    );
  }

  if (section.locked) {
    return (
      <div className="mx-auto max-w-[680px] px-6 py-20 text-center">
        <span className="inline-flex items-center gap-1.5 rounded-[3px] bg-[#EBECED] px-2.5 py-1 text-[12.5px] font-medium text-[#64645F]">
          🔒 로그인하면 열립니다
        </span>
        <h1 className="mt-4 text-[26px] font-bold leading-[1.25] text-ink">
          {section.title}
        </h1>
        <p className="mx-auto mt-3 max-w-[520px] text-[15px] leading-[1.65] text-secondary">
          각 챕터의 첫 절은 로그인 없이 볼 수 있습니다. 이어지는 절부터는 진도가 계정에
          쌓이기 때문에 로그인이 필요합니다.
        </p>
        <div className="mt-8 flex flex-wrap justify-center gap-3">
          <ButtonLink href="/login" variant="primary">
            로그인하고 이어서 읽기
          </ButtonLink>
          <ButtonLink href="/signup" variant="secondary">
            회원가입
          </ButtonLink>
        </div>
        <p className="mt-6 text-[13px] text-muted">
          <Link href={`/lessons/${lessonId}/s/1`} className="underline">
            이 챕터 1절로 돌아가기
          </Link>
        </p>
      </div>
    );
  }

  // 절별 실습 바인딩(B안 계약 §2) — binds_cells에 나열된 셀 중 노트북에 실제로 존재하는
  // 것만 실습으로 인정한다. 없으면(수학 트랙 등) 기존 단일 컬럼 개념 레이아웃 유지.
  // 편집 중에는 초안(구조 편집 반영본)을 정본으로 삼는다.
  const activeNotebook = (editing ? draftNotebook : notebookDoc) ?? notebookDoc;
  const activeBinds = (editing ? draftBinds : section.binds_cells) ?? section.binds_cells ?? [];
  const notebookCellIds = new Set((activeNotebook?.cells ?? []).map((c) => c.id));
  const boundCellIds = activeBinds.filter((id) => notebookCellIds.has(id));
  const hasPractice = activeNotebook !== null && boundCellIds.length > 0;

  /* 보기 모드 적용 — 실습이 없는 절(수학 등)에는 토글 자체가 없고, 편집 중에는 개념·
     실습을 함께 저장하므로 항상 같이보기로 고정한다(한쪽만 보이면 반대쪽 편집 필드가
     언마운트된 채로 저장 흐름에 들어간다). */
  const effectiveMode: ViewMode = !hasPractice || editing ? "both" : viewMode;
  const showConcept = effectiveMode !== "code";
  const showPractice = hasPractice && effectiveMode !== "concept";
  /** 좌(개념)+우(실습) 2단 — 스플리터·드로어 좌측 경계 측정이 이 모드에서만 유효 */
  const twoPane = showConcept && showPractice;
  /** 2단이 아닌 화면에서 드로어가 열렸을 때 — 본문을 드로어 폭만큼 왼쪽으로 민다 */
  const peekPadded = peekId !== null && !twoPane;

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
    // 마지막 절을 완료하면 그 레슨(챕터)이 끝난 것이다 — 퍼널의 chapter_complete는
    // 여기서만 발화한다. 중간 절마다 쏘면 "완료"의 의미가 흐려진다.
    if (!next) {
      postEvent("chapter_complete", { lesson_id: lessonId, section_id: section.id });
    }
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
    // flow 섹션이면 구조 편집 초안 구성(안정 키 부여 — 접기 자식까지)
    if (flow?.length) {
      let n = 0;
      setDraftFlow(toDraftEntries(flow, () => `b${n++}`));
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

  /** 삭제·이동 시 편집 중이던 값을 블록에 심는다(보관 풀로 갈 때 편집분 보존). */
  function withEditedProse(block: ConceptFlowBlock, k: string): ConceptFlowBlock {
    const field =
      block.type === "visual" ? "body_md" : block.type === "code" ? "explanation_md" : null;
    if (!field) return block;
    const getter = registryRef.current.get(`flow.${k}.${field}`);
    return getter ? { ...block, [field]: getter() } : block;
  }

  /** 시각자료·코드 블록을 보관 풀로 옮긴다(텍스트·공식은 그대로 사라진다). */
  function stash(entry: FlowDraftEntry) {
    const block = withEditedProse(entry.block, entry.k);
    if (block.type === "visual") {
      setHiddenViz((h) => [...h, { k: entry.k, block }]);
    } else if (block.type === "code") {
      setHiddenCode((h) => [...h, { k: entry.k, block }]);
    }
  }

  function addEntry(index: number, parentK: string | null | undefined, block: ConceptFlowBlock) {
    setDraftFlow((prev) =>
      prev
        ? insertEntry(prev, index, parentK, { k: `n${draftKeyRef.current++}`, block })
        : prev
    );
  }

  function addTextBlock(index: number, parentK?: string | null) {
    addEntry(index, parentK, { type: "text", body_md: "" });
  }
  /** 접기 영역 추가 — 빈 채로 넣고 그 자리에서 제목·내용을 채운다(최상위 전용). */
  function addCollapseBlock(index: number) {
    setDraftFlow((prev) =>
      prev
        ? insertEntry(prev, index, null, {
            k: `n${draftKeyRef.current++}`,
            block: { type: "collapse", title: "", default_open: false, blocks: [] },
            children: [],
          })
        : prev
    );
  }
  function deleteBlock(index: number, parentK?: string | null) {
    setDraftFlow((prev) => {
      if (!prev) return prev;
      const { entries, removed } = removeEntry(prev, index, parentK);
      if (removed) {
        // 시각자료·코드는 삭제가 아니라 보관 풀로(작성한 설명까지, 재배치 시 복원).
        stash(removed);
        // 접기 영역을 지우면 안에 있던 시각자료·코드도 보관 풀로 내려보낸다.
        for (const child of removed.children ?? []) stash(child);
      }
      return entries;
    });
  }
  /** 시각자료 블록 삽입 — 보관 풀에 있으면(숨겼던 자료) 설명까지 복원, 아니면
   *  새 블록(body_md는 게이트 통과 위해 자료 제목으로 시드). viz 에셋은 index.json 상시 보존. */
  function addVisualBlock(index: number, vizId: string, parentK?: string | null) {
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
    addEntry(index, parentK, block);
  }
  /** 숨긴 코드 셀 재배치 — 보관 시의 안정 키(hiddenKey)로 식별, 편집한 설명까지 복원.
   *  (신규 코드 셀 작성은 미지원 — 코드 본문 잠금 정책 유지, 2026-07-16 사용자 확정) */
  function addCodeBlock(index: number, hiddenKey: string, parentK?: string | null) {
    const hidden = hiddenCode.find((h) => h.k === hiddenKey);
    if (!hidden) return;
    const block = structuredClone(hidden.block);
    setHiddenCode((h) => h.filter((x) => x.k !== hiddenKey));
    addEntry(index, parentK, block);
  }
  /** 블록을 위(-1)/아래(+1)로 이동 — 안정 키 유지라 registry 매핑 보존. */
  function moveBlock(index: number, dir: -1 | 1, parentK?: string | null) {
    setDraftFlow((prev) => (prev ? moveEntry(prev, index, dir, parentK) : prev));
  }
  /** 접기 영역의 기본 상태(학습자가 처음 볼 때 접힘/펼침) 토글. */
  function toggleCollapseDefault(k: string) {
    setDraftFlow((prev) => (prev ? toggleDefaultOpen(prev, k) : prev));
  }
  /** 이동 전 편집 중이던 값을 블록에 심어 옮긴다(경로는 키 기준이라 값 자체는 유지). */
  const withProse = (e: FlowDraftEntry) => ({ ...e, block: withEditedProse(e.block, e.k) });
  /** 최상위 블록을 바로 위(없으면 바로 아래) 접기 영역 안으로 옮긴다. */
  function moveInto(index: number) {
    setDraftFlow((prev) => (prev ? moveIntoCollapse(prev, index, withProse) : prev));
  }
  /** 접기 영역 안의 블록을 바깥(접기 바로 뒤)으로 빼낸다. */
  function moveOut(parentK: string, index: number) {
    setDraftFlow((prev) => (prev ? moveOutOfCollapse(prev, parentK, index, withProse) : prev));
  }

  async function onSave() {
    setSaving(true);
    setSaveError(null);
    // 등록된 편집 필드 → 현재 섹션 사본에 반영
    const nextDoc: ConceptDoc = structuredClone(concept);
    const sec = nextDoc.sections[idx];
    if (draftFlow && sec.body?.flow) {
      // 구조 편집 초안 → 최종 flow 조립(순수 함수, edit/flowDraft.ts): 블록 순서·추가·
      // 삭제는 초안을 따르고, 산문 필드는 registry(경로 flow.{k}.{field})에서 수집한다.
      const newFlow = buildFlowFromDraft(draftFlow, registryRef.current);
      // 제목 없는 접기는 접힌 줄에 아무 단서가 없다 — 서버 422 전에 여기서 막는다.
      if (newFlow.some((b) => b.type === "collapse" && !b.title)) {
        setSaveError("접기 영역의 제목을 입력하세요(접힌 상태에서 보이는 유일한 단서입니다).");
        setSaving(false);
        return;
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
      {/* 실습이 보이거나 사이드 피크가 열려 있으면 전폭, 아니면 읽기 폭.
          2단이 아닌데 피크(lg): 드로어 폭만큼 우측 패딩을 넣어 본문 전체가 드로어에
          가려지지 않고 자연스럽게 밀려난다(패딩 전환 애니메이션, RelatedConcepts의
          드로어 폭 clamp와 짝) — 개념+노트북 챕터와 동일한 오버레이 UX(2026-07-21 통일).
          한쪽만 보기(개념만·코드만)도 같은 규칙을 따른다(2026-07-27). */}
      <div
        className={`${
          showPractice || peekPadded ? "w-full px-5" : "mx-auto max-w-[820px] px-6"
        } pb-24 pt-6${
          peekPadded
            ? " transition-[padding] duration-300 ease-out lg:pr-[calc(20px+clamp(400px,42vw,640px))]"
            : ""
        }`}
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

        {/* 스티키 바 — 편집 컨트롤(권한자) + 보기 모드 + 관련 개념 같이보기(모든 학습자) */}
        {(canEdit || related.length > 0 || hasPractice) && (
          <div className="sticky top-0 z-[5] mt-5 flex flex-wrap items-center gap-x-3 gap-y-2 border-b border-hairline bg-canvas pb-2.5 pt-2">
            <span className="text-[13px] font-semibold text-ink">
              {effectiveMode === "code" ? "코드" : "개념"}
            </span>
            <div className="ml-auto flex flex-wrap items-center justify-end gap-2">
              {hasPractice && !editing && (
                <ViewModeToggle mode={viewMode} onChange={changeViewMode} />
              )}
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
            사이에 마우스를 올리면 <b>+ 텍스트</b>·<b>+ 시각자료</b>(이 챕터의 자료를 골라 배치)·
            <b>+ 접기</b>(심화·보충을 접어 두는 영역)로 추가하고, 블록 우상단에서 <b>↑ ↓</b>로 위아래
            이동, <b>⤵ ⤴</b>로 접기 영역 안팎 이동, <b>✕ 삭제</b>(텍스트)·
            <b>🙈 숨김</b>(시각자료 — 삭제가 아니라 보관되어 다시 배치 가능)을 할 수 있습니다(저장
            전까지는 초안). 접기 영역은 제목을 반드시 채우고, 칩으로 <b>기본 접힘/기본 펼침</b>을 정합니다. 필드마다 <b>플랫폼 보기·마크다운 보기</b> 토글, 필드 클릭 시{" "}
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
                        onAddCollapse: addCollapseBlock,
                        onDelete: deleteBlock,
                        onMove: moveBlock,
                        onToggleDefaultOpen: toggleCollapseDefault,
                        onMoveIntoCollapse: moveInto,
                        onMoveOutOfCollapse: moveOut,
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
            /* 개념+노트북: 같이보기는 원래 2단 레이아웃 그대로(드로어는 고정 오버레이로
               노트북 위에 얹힌다 — 개념 영역 불침범, 아래 peek 렌더 참조). 한쪽만 보기는
               같은 트리를 유지한 채 반대쪽을 CSS로 숨겨 실습 진행 상태를 보존한다. */
            return (
              <ResizableSplit
                hide={twoPane ? null : showConcept ? "right" : "left"}
                leftClassName=""
                rightClassName={
                  twoPane
                    ? "ssb-scroll self-stretch lg:sticky lg:top-4 lg:max-h-[calc(100vh-32px)] lg:self-start lg:overflow-y-auto"
                    : ""
                }
                left={
                  /* 페인이 넓어져도 산문 읽기 폭은 개념 전용과 같은 820px 캡 */
                  <div className="mx-auto w-full max-w-[820px]">{conceptArticle}</div>
                }
                right={
                  /* 회색 데스크 + 흰 노트북 시트 — 조립은 PracticePane(SectionPractice
                     경유). ref는 드로어의 좌측 경계 측정용(개념 불침범 보장).
                     코드만 보기에서는 전폭이면 셀이 지나치게 길어지므로 폭을 캡한다. */
                  <div
                    ref={practiceWrapRef}
                    className={twoPane ? "" : "mx-auto w-full max-w-[1080px]"}
                  >
                    <SectionPractice
                      // 구조 편집 후 재마운트 — 인덱스 기반 registry 경로를 초기화한다
                      key={`practice:${draftVersion}`}
                      notebookId={lessonId}
                      notebook={activeNotebook}
                      bindsCells={boundCellIds}
                      editing={editing}
                      registryRef={nbRegistryRef}
                      editOps={editing ? notebookEditOps : null}
                      // 절 하단 점검 문제가 이 절의 코드 셀에서 뽑은 블록 배치 문항을
                      // 이미 담고 있으면 진입점을 하나로 모은다 — 같은 코드를 가리키는
                      // "문제 풀기" 버튼이 화면에 둘 뜨는 것을 막는다.
                      showProblemEntry={quizItems.length === 0}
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
            leftPx={twoPane ? peekLeft : null}
            onClose={() => setPeekId(null)}
          >
            {peekBody}
          </RelatedPeekOverlay>
        )}

        {/* 섹션 점검 문제(F-QUIZ-001) — 발행 문항이 있을 때만. 하단 내비 바로 위에
            둬서 "읽었으면 확인하고 넘어간다"는 순서가 되게 한다. */}
        {quizItems.length > 0 && !editing ? (
          <div className="mt-10 flex items-center gap-4 rounded-[6px] border border-hairline bg-surface-muted px-5 py-4">
            <div className="min-w-0">
              <p className="text-[14px] font-bold text-ink">이 절을 소화하셨는지 확인해 보세요</p>
              <p className="mt-0.5 text-[13px] text-body-muted">
                {quizItems.length}문항 · 풀면 바로 정답과 해설을 봅니다
              </p>
            </div>
            <div className="ml-auto flex shrink-0 items-center gap-2">
              {/* 장 전체 점검 — 마지막 절에서만. 중간 절에 두면 아직 읽지 않은 절의
                  문항까지 섞여 나와 "이 절을 확인한다"는 흐름이 끊긴다. */}
              {!next && chapterQuizCount > quizItems.length ? (
                <button
                  type="button"
                  onClick={() => setChapterQuizOpen(true)}
                  className="rounded-[4px] border border-border-input bg-canvas px-4 py-2.5 text-[14px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
                >
                  장 전체 점검하기
                </button>
              ) : null}
              <button
                type="button"
                onClick={() => setQuizOpen(true)}
                className="rounded-[3px] bg-primary px-5 py-2.5 text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
              >
                문제 풀기
              </button>
            </div>
          </div>
        ) : null}

        {quizOpen && section ? (
          <SectionQuizModal
            items={quizItems}
            lessonId={lessonId}
            sectionId={section.id}
            sectionTitle={section.title}
            viz={viz}
            onClose={() => setQuizOpen(false)}
          />
        ) : null}

        {chapterQuizOpen && quiz ? (
          <ChapterQuizModal
            lessonId={lessonId}
            chapterTitle={m.title}
            sections={chapterQuizSections}
            quiz={quiz}
            viz={viz}
            onClose={() => setChapterQuizOpen(false)}
          />
        ) : null}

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

/**
 * 보기 모드 세그먼트 컨트롤 — [개념만 | 코드만 | 같이보기].
 * 개념+실습이 함께 있는 절에서만 노출한다(실습 없는 절은 원래 단일 컬럼).
 * 스타일은 FrameViewer의 상태 세그먼트와 동일 계열(연회색 트랙 + 흰 활성 칩).
 */
function ViewModeToggle({
  mode,
  onChange,
}: {
  mode: ViewMode;
  onChange: (next: ViewMode) => void;
}) {
  // 좁은 화면에서는 "…보기"를 접어 한 줄에 들어가게 한다(라벨 의미는 동일).
  const options: Array<{ id: ViewMode; label: string; tail?: string }> = [
    { id: "concept", label: "개념만", tail: " 보기" },
    { id: "code", label: "코드만", tail: " 보기" },
    { id: "both", label: "같이보기" },
  ];
  return (
    <div
      role="group"
      aria-label="보기 모드"
      className="inline-flex gap-[3px] rounded-[4px] border border-hairline bg-surface-muted p-[3px]"
    >
      {options.map((o) => {
        const active = o.id === mode;
        return (
          <button
            key={o.id}
            type="button"
            onClick={() => onChange(o.id)}
            aria-pressed={active}
            className={`whitespace-nowrap rounded-[3px] px-2.5 py-[5px] text-[12.5px] leading-none transition-colors ${
              active
                ? "bg-canvas font-bold text-ink shadow-card"
                : "font-medium text-secondary hover:text-ink"
            }`}
          >
            {o.label}
            {o.tail && <span className="hidden sm:inline">{o.tail}</span>}
          </button>
        );
      })}
    </div>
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
