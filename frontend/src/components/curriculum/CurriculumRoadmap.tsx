"use client";

/**
 * 커리큘럼 흐름 맵 (2026-07-11) — 커리큘럼 페이지 좌측.
 * 기초 → 코어 → LLM·에이전트 코어 → 전공 브랜치 → 수렴 5단계로 학습 경로를 보여준다.
 * 입문자 친화 원칙(사용자 확정): 과목 카드는 번호·제목·대표 토픽 칩만. 별표·"계보 맵/병행
 * 앵커" 같은 내부 라벨은 넣지 않는다. 클릭하면 우측에서 그 과목의 목차를 본다.
 */
import { ROADMAP, type RoadmapStage, type RoadmapSubject } from "@/content/roadmap";

function StageConnector() {
  return (
    <div className="flex justify-center py-2" aria-hidden>
      <svg
        width="16"
        height="16"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        className="text-border-arrow"
      >
        <path d="M12 5v14M6 13l6 6 6-6" />
      </svg>
    </div>
  );
}

function TagBadge({ tag }: { tag: NonNullable<RoadmapSubject["tag"]> }) {
  const cls =
    tag.tone === "hot"
      ? "bg-err text-on-dark"
      : tag.tone === "info"
        ? "bg-accent-surface text-primary"
        : "bg-surface-muted text-muted";
  return (
    <span className={`shrink-0 rounded-pill px-2 py-[2px] text-[10px] font-bold ${cls}`}>
      {tag.label}
    </span>
  );
}

function StageHeader({ stage }: { stage: RoadmapStage }) {
  return (
    <div className="text-center">
      <div className="inline-flex flex-wrap items-center justify-center gap-x-2 gap-y-1">
        <span className="text-[13px] font-bold text-strong">{stage.label}</span>
        <span className="text-[9.5px] font-semibold tracking-[0.08em] text-faint">
          {stage.sub}
        </span>
        <span
          className={`rounded-pill px-2 py-[2px] text-[10px] font-bold ${
            stage.required ? "bg-accent-surface text-primary" : "bg-surface-muted text-muted"
          }`}
        >
          {stage.required ? "필수" : "선택"}
        </span>
      </div>
      {stage.note && (
        <p className="mx-auto mt-1 max-w-[300px] text-[11.5px] leading-snug text-faint">
          {stage.note}
        </p>
      )}
    </div>
  );
}

function SubjectCard({
  subject,
  selected,
  studying,
  onSelect,
}: {
  subject: RoadmapSubject;
  selected: boolean;
  studying?: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onSelect}
      aria-pressed={selected}
      className={`flex h-full w-full flex-col rounded-card border px-3.5 py-3 text-left outline-none transition-[border-color,box-shadow] focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 ${
        selected
          ? "border-primary bg-accent-surface/50 shadow-card-sel"
          : "border-hairline bg-canvas shadow-card-idle hover:border-primary/50"
      }`}
    >
      <div className="flex items-start gap-2.5">
        <span
          className={`mt-0.5 inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[12px] font-bold ${
            selected ? "bg-primary text-on-dark" : "bg-surface-muted text-muted"
          }`}
        >
          {subject.no}
        </span>
        <span className="min-w-0 flex-1 text-[14px] font-bold leading-snug text-ink">
          {subject.title}
        </span>
        {subject.tag && <TagBadge tag={subject.tag} />}
      </div>

      <div className="ml-[34px] mt-2 flex flex-wrap gap-1.5">
        {subject.chips.map((c) => (
          <span
            key={c}
            className="rounded-pill bg-surface-muted px-2 py-[3px] text-[11px] font-medium text-muted"
          >
            {c}
          </span>
        ))}
      </div>

      <div className="ml-[34px] mt-auto pt-2 text-[11px] font-semibold">
        {subject.status === "available" ? (
          <span className="text-primary">
            {studying ? "공부 중 · 이어서 학습 →" : "지금 학습 가능 →"}
          </span>
        ) : (
          <span className="font-normal text-faint">콘텐츠 준비 중</span>
        )}
      </div>
    </button>
  );
}

export function CurriculumRoadmap({
  selectedId,
  onSelect,
  studyingSubjectIds,
}: {
  selectedId: string;
  onSelect: (subject: RoadmapSubject) => void;
  /** 진행 기록이 있는 과목 id (공부 중 표시용) */
  studyingSubjectIds?: Set<string>;
}) {
  return (
    <nav aria-label="커리큘럼 로드맵" className="flex flex-col">
      {ROADMAP.map((stage, i) => (
        <div key={stage.key}>
          {i > 0 && <StageConnector />}
          <StageHeader stage={stage} />
          <div
            className={`mt-2.5 grid items-stretch gap-2 ${
              stage.columns === 2 ? "sm:grid-cols-2" : "grid-cols-1"
            }`}
          >
            {stage.subjects.map((s) => (
              <SubjectCard
                key={s.id}
                subject={s}
                selected={s.id === selectedId}
                studying={studyingSubjectIds?.has(s.id)}
                onSelect={() => onSelect(s)}
              />
            ))}
          </div>
        </div>
      ))}
    </nav>
  );
}
