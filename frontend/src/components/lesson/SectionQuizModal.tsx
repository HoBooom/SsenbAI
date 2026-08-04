"use client";

/**
 * 섹션 점검 문제 모달 (F-QUIZ-001 — 계약 _workspace/contracts/decision-section-quiz.md §6).
 *
 * 흐름: 문항 하나씩 → 보기 선택 **즉시 정오 판정 + 해설** → "다음" → … → 마지막에 결과 요약.
 * 채점은 결정론(선택지 `correct` 매칭)이라 서버 왕복이 없다.
 *
 * 해설 규칙(사용자 확정): 정답 근거 + **고른 오답이 왜 틀렸는지**를 함께 보여준다.
 * 그래서 오답을 골랐을 때 그 선택지의 explanation_md와 정답 선택지를 같이 띄운다.
 *
 * 닫기(X)는 곧바로 닫지 않는다 — 풀던 걸 잃으므로 "포기하시겠습니까?"로 한 번 받는다.
 * 단, 아직 아무 문항도 풀지 않았거나 이미 다 푼 뒤에는 잃을 게 없어 바로 닫는다.
 */

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { MarkdownKatex } from "@/components/concept/MarkdownKatex";
import { VisualizationFrame } from "@/components/concept/VisualizationFrame";
import { CodeSkeleton } from "@/components/notebook/CodeSkeleton";
import { BlockPalette, type PaletteItem } from "@/components/notebook/BlockPalette";
import { CodeTokens } from "@/components/notebook/PyCode";
import { hashString, seededShuffle, type DropPosition } from "@/lib/cell";
import type { QuizBlockPlacement, QuizItem, SlotResult, VizBundle } from "@/lib/types";

const CHOICE_LABELS = ["A", "B", "C", "D", "E", "F"];

/**
 * 정답 코드 — 빈칸이 채워진 `full_solution`의 각 빈칸 줄 끝에 `# ← 설명`을 붙인다.
 *
 * 여러 줄짜리 정답 블록은 **마지막 줄**에 붙인다. 첫 줄에 붙이면 열린 괄호 뒤에 주석이
 * 끼어 코드가 읽히지 않는다. `note`가 없는 슬롯은 그냥 넘어간다(주석 없는 정답 코드).
 */
function annotatedSolution(bp: QuizBlockPlacement): string {
  let out = bp.full_solution;
  for (const slot of bp.slots) {
    if (!slot.note) continue;
    const at = out.indexOf(slot.answer);
    if (at === -1) continue;
    const end = at + slot.answer.length;
    out = `${out.slice(0, end)}  # ← ${slot.note}${out.slice(end)}`;
  }
  return out;
}

/** OX는 O/X 두 버튼으로 렌더한다 — 계약상 options는 id "o","x" 두 개로 고정돼 있다. */
const TF_GLYPH: Record<string, string> = { o: "O", x: "X" };

export function SectionQuizModal({
  items,
  sectionTitle,
  viz = null,
  onClose,
}: {
  items: QuizItem[];
  sectionTitle: string;
  /** 절의 시각자료 묶음 — 문항의 `viz_ref`가 가리키는 그림을 문두에 함께 띄운다.
      "그림에서 …" 하고 묻는 문항은 그림이 없으면 풀 수 없다. */
  viz?: VizBundle | null;
  onClose: () => void;
}) {
  const [index, setIndex] = useState(0);
  const [chosen, setChosen] = useState<string | null>(null);
  const [hintOpen, setHintOpen] = useState(false);
  const [confirmQuit, setConfirmQuit] = useState(false);
  const [results, setResults] = useState<boolean[]>([]);
  const [done, setDone] = useState(false);
  const dialogRef = useRef<HTMLDivElement>(null);

  const item = items[index];
  const total = items.length;
  const isTrueFalse = item?.answer_format === "true_false";
  const isBlock = item?.answer_format === "block_placement";

  /* ── 블록 배치 문항 ──
     실습 셀과 같은 배치·채점 규칙을 쓴다(`lib/cell.ts`의 위치·팔레트·셔플).
     따로 만들면 같은 코드에 대해 실습과 문항의 판정이 갈린다. 다만 문항에는
     실행 출력이 없으므로 서버 검증(verifyCell) 없이 슬롯 문자열만 대조한다. */
  const bp = isBlock ? item.block_placement : null;
  const positions: DropPosition[] = useMemo(
    () => (bp ? bp.slots.map((s) => ({ key: s.id, expected: s.answer })) : []),
    [bp]
  );
  const palette: PaletteItem[] = useMemo(() => {
    if (!bp) return [];
    const values = [...bp.block_split.blocks, ...(bp.distractors ?? [])];
    return seededShuffle(values, hashString(item.item_key)).map((value, id) => ({ id, value }));
  }, [bp, item?.item_key]);
  // 첫 렌더부터 슬롯 수만큼 채워 둔다 — 나중에 useEffect로만 맞추면 그 한 프레임 동안
  // 인덱스 접근이 undefined가 되어 하위 렌더가 깨진다.
  const [placements, setPlacements] = useState<({ value: string; paletteId: number } | null)[]>(
    () => Array(positions.length).fill(null)
  );
  const [slotResults, setSlotResults] = useState<SlotResult[] | null>(null);
  useEffect(() => {
    setPlacements(Array(positions.length).fill(null));
    setSlotResults(null);
  }, [positions.length, index]);
  const usedIds = useMemo(
    () => new Set(placements.filter((p) => p !== null).map((p) => p!.paletteId)),
    [placements]
  );
  const allFilled = positions.length > 0 && placements.every((p) => p !== null);

  const answered = isBlock ? slotResults !== null : chosen !== null;
  const chosenOption = item?.options.find((o) => o.id === chosen) ?? null;
  const isCorrect = isBlock
    ? slotResults !== null && slotResults.every((r) => r.correct)
    : chosenOption?.correct === true;

  // 문항이 참조하는 시각자료. index와 asset이 둘 다 있어야 렌더한다
  // (frames 타입은 HTML 자산이 없어 자연히 걸러진다).
  const vizItem = item?.viz_ref ? viz?.index.items.find((v) => v.id === item.viz_ref) : null;
  const vizHtml = item?.viz_ref ? viz?.assets[item.viz_ref] : undefined;

  /** 아직 아무것도 안 풀었거나(잃을 게 없음) 이미 끝났으면 확인 없이 닫는다. */
  const requestClose = useCallback(() => {
    if (done || (results.length === 0 && chosen === null)) {
      onClose();
      return;
    }
    setConfirmQuit(true);
  }, [done, results.length, chosen, onClose]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.stopPropagation();
        if (confirmQuit) setConfirmQuit(false);
        else requestClose();
      }
    };
    document.addEventListener("keydown", onKey);
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = prevOverflow;
    };
  }, [confirmQuit, requestClose]);

  useEffect(() => {
    dialogRef.current?.focus();
  }, []);

  function choose(optionId: string) {
    if (answered) return; // 판정 후 번복 금지 — 즉시 공개 채점의 전제
    const picked = item.options.find((o) => o.id === optionId);
    setChosen(optionId);
    setResults((r) => [...r, picked?.correct === true]);
  }

  /** 팔레트에서 고른 블록을 앞쪽 빈 슬롯에 넣는다(실습과 같은 규칙). */
  function pickBlock(id: number) {
    if (answered) return;
    const firstEmpty = placements.findIndex((p) => p === null);
    if (firstEmpty < 0) return;
    const chosenBlock = palette.find((it) => it.id === id);
    if (!chosenBlock) return;
    const next = [...placements];
    next[firstEmpty] = { value: chosenBlock.value, paletteId: id };
    setPlacements(next);
  }

  /** 배치된 슬롯을 클릭하면 블록을 팔레트로 되돌린다. */
  function clearSlot(idx: number) {
    if (answered || placements[idx] === null) return;
    const next = [...placements];
    next[idx] = null;
    setPlacements(next);
  }

  /** 채점 — 슬롯 문자열 대조(결정론). 실행이 없으므로 서버 왕복도 없다. */
  function submitBlocks() {
    if (!bp || !allFilled || answered) return;
    const res: SlotResult[] = positions.map((pos, i) => ({
      slot_id: pos.key,
      placed: placements[i]?.value ?? null,
      correct: (placements[i]?.value ?? "").trim() === pos.expected.trim(),
    }));
    setSlotResults(res);
    setResults((r) => [...r, res.every((x) => x.correct)]);
  }

  function goNext() {
    if (index + 1 >= total) {
      setDone(true);
      return;
    }
    setIndex((i) => i + 1);
    setChosen(null);
    setHintOpen(false);
  }

  const score = results.filter(Boolean).length;

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-ink/40 px-4 py-8"
      role="presentation"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) requestClose();
      }}
    >
      <div
        ref={dialogRef}
        role="dialog"
        aria-modal="true"
        aria-label={`${sectionTitle} 점검 문제`}
        tabIndex={-1}
        className="w-full max-w-[720px] rounded-lg border border-hairline bg-canvas shadow-xl outline-none"
      >
        {/* ── 헤더 ── */}
        <div className="flex items-center gap-3 border-b border-hairline px-6 py-4">
          <div className="min-w-0">
            <p className="text-[11px] font-bold uppercase tracking-[0.08em] text-muted">
              점검 문제
            </p>
            <h2 className="truncate text-[16px] font-bold text-ink">{sectionTitle}</h2>
          </div>
          <button
            type="button"
            onClick={requestClose}
            aria-label="점검 문제 닫기"
            className="ml-auto rounded-[4px] px-2 py-1 text-[18px] leading-none text-muted transition-colors hover:bg-surface-muted hover:text-ink"
          >
            ✕
          </button>
        </div>

        {done ? (
          <div className="px-6 py-8">
            <p className="text-[13px] text-muted">결과</p>
            <p className="mt-1 text-[28px] font-bold text-ink">
              {total}문항 중 {score}문항 정답
            </p>
            <p className="mt-3 text-[14px] leading-relaxed text-body-muted">
              {score === total
                ? "이 절의 판단 기준을 잡으셨습니다. 다음 절로 넘어가셔도 좋습니다."
                : "틀린 문항의 해설을 다시 읽어 보시면 어디서 갈렸는지 보입니다."}
            </p>
            <div className="mt-6 flex gap-2">
              <button
                type="button"
                onClick={() => {
                  setIndex(0);
                  setChosen(null);
                  setHintOpen(false);
                  setResults([]);
                  setDone(false);
                }}
                className="rounded-[4px] border border-border-input bg-canvas px-4 py-2.5 text-[14px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
              >
                다시 풀기
              </button>
              <button
                type="button"
                onClick={onClose}
                className="rounded-[3px] bg-primary px-4 py-2.5 text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
              >
                닫기
              </button>
            </div>
          </div>
        ) : (
          <div className="px-6 py-5">
            <p className="text-[13px] font-medium text-muted">
              {index + 1} / {total}
            </p>

            <div className="mt-3 text-[15px] leading-relaxed text-ink">
              <MarkdownKatex body={item.stem_md} inheritSize />
            </div>

            {vizItem && vizHtml ? (
              <div className="mt-4 rounded-[6px] border border-hairline bg-canvas px-3 pb-1 pt-2">
                <VisualizationFrame item={vizItem} html={vizHtml} />
              </div>
            ) : null}

            {item.stimulus?.code ? (
              <pre className="mt-4 overflow-x-auto rounded-[4px] border border-hairline bg-surface-muted px-4 py-3 text-[13px] leading-relaxed">
                <code>{item.stimulus.code}</code>
              </pre>
            ) : null}

            {/* ── 보기 ──
                판정 후 해설은 **그 선택지 상자 안**에 들어간다. 상자 사이에 끼워 넣으면
                어느 선택지의 근거인지 눈으로 다시 이어 붙여야 한다.
                그래서 테두리·배경은 바깥 div가 갖고, 버튼은 그 안을 채우는 투명 클릭
                영역이 된다. 상자 안에는 구분선을 두지 않는다 — 한 상자가 두 칸으로
                쪼개져 보인다. 색 규칙은 globals.css의
                `.quiz-reason-correct/.quiz-reason-wrong` — `.concept-prose`가 자기 color를
                갖고 있어 자손 선택자로만 덮인다. */}
            {/* ── 코드 블록 배치 ──
                실습 캔버스와 같은 컴포넌트를 쓴다(CodeSkeleton + BlockPalette). 문항에는
                실행 출력이 없어 채점만 슬롯 문자열 대조로 대신한다. */}
            {isBlock && bp ? (
              <div className="mt-5">
                <CodeSkeleton
                  fullSolution={bp.full_solution}
                  positions={positions}
                  placements={placements.map((p) => p?.value ?? null)}
                  slotResults={slotResults}
                  mode="inline"
                  onSlotClick={clearSlot}
                />
                <div className="mt-3.5">
                  <BlockPalette
                    items={palette}
                    usedIds={usedIds}
                    hasDistractors={!!bp.distractors?.length}
                    onPick={pickBlock}
                  />
                </div>
                {!answered ? (
                  <button
                    type="button"
                    onClick={submitBlocks}
                    disabled={!allFilled}
                    className="mt-3 rounded-sm bg-ink px-[15px] py-2 text-[13px] text-on-dark transition-transform duration-100 active:scale-95 disabled:opacity-40"
                  >
                    {allFilled ? "확인" : "빈칸을 모두 채우세요"}
                  </button>
                ) : null}

                {/* ── 정답 코드 셀 (채점 후) ──
                    팔레트와 판정 사이에 둔다. 빈칸이 채워진 완성 코드를 한 번 더 통으로
                    보여 주고, 각 빈칸 줄에는 `# ← …`로 그 자리를 그렇게 채우는 이유를
                    붙인다. 맞힌 사람에게도 근거를 남기려면 정오와 무관하게 보여야 한다. */}
                {answered ? (
                  <div className="mt-4">
                    <p className="mb-1.5 text-[12px] font-bold text-muted">정답 코드</p>
                    <pre className="ssb-scroll m-0 min-w-0 overflow-x-auto rounded-slot border border-muted bg-canvas p-3.5 font-mono text-[12.5px] leading-[1.7] text-ink">
                      <CodeTokens code={annotatedSolution(bp)} />
                    </pre>
                    {/* 실행 결과 — 실습(study→problem)의 "빈칸을 다 채우면 출력이 열린다"를
                        점검 문제가 흡수한 자리. 출력이 확정되지 않은 문항은 이 칸이 없다. */}
                    {bp.static_output ? (
                      <>
                        <p className="mb-1.5 mt-3 text-[12px] font-bold text-muted">실행 결과</p>
                        <pre className="ssb-scroll m-0 min-w-0 overflow-x-auto whitespace-pre rounded-slot border border-hairline bg-surface-muted p-3.5 font-mono text-[12.5px] leading-[1.7] text-body-muted">
                          {bp.static_output}
                        </pre>
                      </>
                    ) : null}
                  </div>
                ) : null}
              </div>
            ) : null}

            <div
              className={
                isBlock
                  ? "hidden"
                  : isTrueFalse
                    ? "mt-5 flex items-start gap-3"
                    : "mt-5 space-y-2"
              }
            >
              {item.options.map((opt, i) => {
                const picked = chosen === opt.id;
                const revealCorrect = answered && opt.correct;
                const revealWrong = picked && !opt.correct;
                const tone = revealCorrect
                  ? "border-success bg-tag-green-bg"
                  : revealWrong
                    ? "border-err-border bg-err-surface"
                    : answered
                      ? "border-hairline bg-canvas"
                      : "border-hairline bg-canvas hover:bg-surface-muted";
                return (
                  <div
                    key={opt.id}
                    className={[
                      "overflow-hidden rounded-[4px] border transition-colors",
                      isTrueFalse ? "min-w-0 flex-1" : "w-full",
                      tone,
                    ].join(" ")}
                  >
                    <button
                      type="button"
                      disabled={answered}
                      onClick={() => choose(opt.id)}
                      aria-pressed={picked}
                      className={[
                        "flex w-full items-start gap-3 bg-transparent px-4 text-left text-[14px] leading-relaxed text-ink",
                        isTrueFalse ? "justify-center py-5" : "py-3",
                        answered ? "cursor-default" : "cursor-pointer",
                      ].join(" ")}
                    >
                      <span className="font-bold text-muted">
                        {isTrueFalse ? TF_GLYPH[opt.id] ?? opt.id.toUpperCase() : CHOICE_LABELS[i]}
                      </span>
                      {isTrueFalse ? null : (
                        <span className="min-w-0 flex-1">
                          <MarkdownKatex body={opt.body_md} inheritSize />
                        </span>
                      )}
                    </button>
                    {answered && opt.explanation_md ? (
                      <div
                        className={[
                          "px-4 pb-3 text-[13px] leading-relaxed",
                          isTrueFalse ? "pt-0" : "-mt-1",
                          opt.correct ? "quiz-reason-correct" : "quiz-reason-wrong",
                        ].join(" ")}
                      >
                        <MarkdownKatex body={opt.explanation_md} inheritSize />
                      </div>
                    ) : null}
                  </div>
                );
              })}
            </div>

            {/* ── 판정 + 종합 해설 ──
                선택지별 근거는 위에 붙었으므로 여기서는 되풀이하지 않는다. */}
            {answered ? (
              <div className="mt-5 rounded-[4px] border border-hairline bg-surface-muted px-4 py-4">
                <p className={`text-[14px] font-bold ${isCorrect ? "text-success" : "text-err"}`}>
                  {isCorrect ? "정답입니다" : "아쉽습니다"}
                </p>
                {item.explanation_md ? (
                  <div className="mt-2 text-[14px] leading-relaxed text-body-muted">
                    <MarkdownKatex body={item.explanation_md} inheritSize />
                  </div>
                ) : null}
              </div>
            ) : null}

            {/* ── 하단: 힌트(있을 때만) · 다음 ── */}
            <div className="mt-5 flex items-center gap-3">
              {item.hint_md && !answered ? (
                <button
                  type="button"
                  onClick={() => setHintOpen((v) => !v)}
                  aria-expanded={hintOpen}
                  className="text-[13px] font-medium text-muted transition-colors hover:text-ink"
                >
                  힌트 {hintOpen ? "▲" : "▼"}
                </button>
              ) : null}
              <button
                type="button"
                disabled={!answered}
                onClick={goNext}
                className="ml-auto rounded-[3px] bg-primary px-5 py-2.5 text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active disabled:cursor-not-allowed disabled:opacity-40"
              >
                {index + 1 >= total ? "결과 보기" : "다음"}
              </button>
            </div>

            {item.hint_md && hintOpen && !answered ? (
              <div className="mt-3 rounded-[4px] border border-hairline bg-surface-muted px-4 py-3 text-[14px] leading-relaxed text-body-muted">
                <MarkdownKatex body={item.hint_md} inheritSize />
              </div>
            ) : null}
          </div>
        )}
      </div>

      {/* ── 포기 확인 ── */}
      {confirmQuit ? (
        <div
          className="fixed inset-0 z-10 flex items-center justify-center bg-ink/40 px-4"
          role="presentation"
          onMouseDown={(e) => {
            if (e.target === e.currentTarget) setConfirmQuit(false);
          }}
        >
          <div
            role="alertdialog"
            aria-modal="true"
            aria-label="문제 풀기 포기 확인"
            className="w-full max-w-[380px] rounded-lg border border-hairline bg-canvas p-6 shadow-xl"
          >
            <p className="text-[15px] font-bold text-ink">문제 풀기를 포기하시겠습니까?</p>
            <p className="mt-2 text-[13px] leading-relaxed text-body-muted">
              지금까지 푼 {results.length}문항의 결과는 저장되지 않습니다.
            </p>
            <div className="mt-5 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setConfirmQuit(false)}
                className="rounded-[4px] border border-border-input bg-canvas px-4 py-2.5 text-[14px] font-medium leading-none text-ink transition-colors hover:bg-surface-muted"
              >
                계속 풀기
              </button>
              <button
                type="button"
                onClick={onClose}
                className="rounded-[3px] bg-primary px-4 py-2.5 text-[14px] font-medium leading-none text-on-dark transition-colors hover:bg-primary-active"
              >
                포기하기
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}
