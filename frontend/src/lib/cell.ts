/**
 * Shared block-placement geometry derived from a cell variant.
 * Used by BOTH the notebook UI (rendering slots/palette) and verify.ts
 * (matching) so the two never drift.
 */
import type { CellVariant, Difficulty, Implementation } from "./types";

/**
 * §4.2 변형 해석 — 요청 난이도가 없으면 medium → easy → hard 순 폴백.
 * (hard 미저작 scratch 2변형은 medium, ML 트랙 단일 구성(2026-07-24, easy 단독)은
 * 어느 회차 요청에도 easy가 서빙된다.)
 */
export function resolveVariant(
  impl: Implementation,
  difficulty: Difficulty
): CellVariant {
  return (
    impl.variants[difficulty] ??
    impl.variants.medium ??
    impl.variants.easy ??
    impl.variants.hard!
  );
}

/** 이 구현이 단일 변형(난이도 축 없음 — ML 단일 구성)인가. */
export function isSingleVariant(impl: Implementation): boolean {
  return Object.keys(impl.variants).length === 1;
}

/** 폴백이 일어난 회차인지 — UI 안내 문구 표시에만 사용(검증 판정에는 영향 없음). */
export function isFallbackVariant(
  impl: Implementation,
  difficulty: Difficulty
): boolean {
  return impl.variants[difficulty] === undefined;
}

export interface DropPosition {
  key: string;
  expected: string;
}

/**
 * "Whole-cell" reconstruction mode (hard): a single slot whose answer is the
 * entire full_solution, and the palette blocks must be ordered to rebuild it.
 * Distinguished from multi-slot inline mode (easy/medium).
 */
export function isWholeCell(variant: CellVariant): boolean {
  return (
    variant.slots.length === 1 &&
    variant.slots[0].answer.trim() === variant.full_solution.trim()
  );
}

/** Ordered drop positions with their expected block value. */
export function getPositions(variant: CellVariant): DropPosition[] {
  if (isWholeCell(variant)) {
    return variant.block_split.blocks.map((b, i) => ({
      key: `cell#${i}`,
      expected: b,
    }));
  }
  return variant.slots.map((s) => ({ key: s.id, expected: s.answer }));
}

/**
 * Palette = correct blocks (+ distractors for medium only).
 * easy/hard expose correct blocks only — by design, not a bug.
 */
export function getPaletteBlocks(
  variant: CellVariant,
  difficulty: Difficulty
): string[] {
  const correct = variant.block_split.blocks;
  const distractors =
    difficulty === "medium" && variant.distractors ? variant.distractors : [];
  return [...correct, ...distractors];
}

/** Deterministic shuffle (seeded by content) so palette order is stable per render set. */
export function seededShuffle<T>(items: T[], seed: number): T[] {
  const arr = [...items];
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}

/** Simple stable hash for seeding the shuffle. */
export function hashString(str: string): number {
  let h = 0;
  for (let i = 0; i < str.length; i++) {
    h = (h << 5) - h + str.charCodeAt(i);
    h |= 0;
  }
  return Math.abs(h);
}
