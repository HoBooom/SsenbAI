"use client";

import { useEffect, useState } from "react";
import type { AppliedDoc, ConceptDoc, Lesson, Notebook } from "@/lib/types";
import { API_BASE_URL, DATA_SOURCE } from "@/lib/config";
import { authFetch, getAccessToken } from "@/lib/auth";
import { LessonView, ComingSoon } from "./LessonView";

/**
 * 검수 미리보기 폴백 — 서버 렌더(무토큰)가 404를 받은 미발행 레슨을,
 * 검수 권한 세션(instructor/org_admin/super_admin)의 토큰으로 클라이언트에서
 * 다시 조회한다. 권한이 없으면(learner·비로그인) 기존 "준비 중"으로 남는다.
 */
export function LessonPreviewClient({ lessonId }: { lessonId: string }) {
  const [state, setState] = useState<
    | { phase: "loading" }
    | { phase: "denied" }
    | {
        phase: "ready";
        lesson: Lesson;
        concept: ConceptDoc;
        notebook: Notebook | null;
        applied: AppliedDoc | null;
      }
  >({ phase: "loading" });

  useEffect(() => {
    if (DATA_SOURCE !== "api" || !getAccessToken()) {
      setState({ phase: "denied" });
      return;
    }
    let alive = true;
    const get = async <T,>(path: string): Promise<T | null> => {
      const res = await authFetch(`${API_BASE_URL}${path}`);
      if (!res.ok) return null; // 404(미보유 문서·권한 없음) → null
      return (await res.json()) as T;
    };
    const base = `/lessons/${encodeURIComponent(lessonId)}`;
    void Promise.all([
      get<Lesson>(base),
      get<ConceptDoc>(`${base}/concept`),
      get<Notebook>(`${base}/notebook`),
      get<AppliedDoc>(`${base}/applied`),
    ]).then(([lesson, concept, notebook, applied]) => {
      if (!alive) return;
      if (lesson && concept) {
        setState({ phase: "ready", lesson, concept, notebook, applied });
      } else {
        setState({ phase: "denied" });
      }
    });
    return () => {
      alive = false;
    };
  }, [lessonId]);

  // 콘텐츠가 늦게 마운트되므로 브라우저 기본 해시 스크롤이 무산됨 — 준비 후 직접 스크롤
  useEffect(() => {
    if (state.phase !== "ready") return;
    const hash = window.location.hash;
    if (!hash) return;
    document.getElementById(hash.slice(1))?.scrollIntoView({ block: "start" });
  }, [state.phase]);

  if (state.phase === "loading") {
    return (
      <div className="mx-auto max-w-[860px] px-6 pb-20 pt-10">
        <div className="h-8 w-80 animate-pulse rounded-sm bg-surface-muted" />
        <div className="mt-6 h-4 w-full animate-pulse rounded-sm bg-surface-muted" />
        <div className="mt-2 h-4 w-5/6 animate-pulse rounded-sm bg-surface-muted" />
      </div>
    );
  }
  if (state.phase === "denied") return <ComingSoon lessonId={lessonId} />;

  return (
    <LessonView
      lessonId={lessonId}
      lesson={state.lesson}
      concept={state.concept}
      notebook={state.notebook}
      applied={state.applied}
      previewBadge
    />
  );
}
