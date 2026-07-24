import type { Difficulty, Notebook, Stack } from "@/lib/types";

/**
 * 노트북 인라인 편집 전용 registry 경로 규약 + 적용기 (계약 notebook-inline-edit §6.3).
 *
 * `paths.ts`의 `setByPath`는 **쓸 수 없다** — 그 모델은 "객체 키 + 숫자 배열 인덱스"의
 * dot-path인데, 노트북 경로는 `{cell_key}`·`{stack}` 같은 **값 조회(lookup)** 를 포함한다.
 * 게다가 cell_key는 정규식상 점(`.`)을 포함할 수 있어(`^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$`)
 * 단순 split이 성립하지 않는다. 그래서 뒤에서부터 알려진 접미사로 파싱한다.
 *
 * 경로 형태(모드와 무관한 **데이터 주소** — study/problem 어느 쪽에서 렌더되든 동일):
 *   cells.{cell_key}.source
 *   cells.{cell_key}.learning_objective
 *   cells.{cell_key}.impl.{stack}.{difficulty}.hints.{index}
 */

export type NotebookEditPath =
  | { kind: "source"; cellKey: string }
  | { kind: "learning_objective"; cellKey: string }
  | {
      kind: "hint";
      cellKey: string;
      stack: Stack;
      difficulty: Difficulty;
      index: number;
    };

const PREFIX = "cells.";

export function sourcePath(cellKey: string): string {
  return `${PREFIX}${cellKey}.source`;
}

export function objectivePath(cellKey: string): string {
  return `${PREFIX}${cellKey}.learning_objective`;
}

export function hintsPathBase(
  cellKey: string,
  stack: Stack,
  difficulty: Difficulty
): string {
  return `${PREFIX}${cellKey}.impl.${stack}.${difficulty}.hints`;
}

export function hintPath(
  cellKey: string,
  stack: Stack,
  difficulty: Difficulty,
  index: number
): string {
  return `${hintsPathBase(cellKey, stack, difficulty)}.${index}`;
}

/** 경로 문자열 → 구조화 주소. 규약 밖 경로는 null(방어적 무시). */
export function parseNotebookPath(path: string): NotebookEditPath | null {
  if (!path.startsWith(PREFIX)) return null;
  const rest = path.slice(PREFIX.length);

  if (rest.endsWith(".source")) {
    const cellKey = rest.slice(0, -".source".length);
    return cellKey ? { kind: "source", cellKey } : null;
  }
  if (rest.endsWith(".learning_objective")) {
    const cellKey = rest.slice(0, -".learning_objective".length);
    return cellKey ? { kind: "learning_objective", cellKey } : null;
  }

  // cells.{cell_key}.impl.{stack}.{difficulty}.hints.{index}
  // cell_key는 점을 포함할 수 있으므로 ".impl." 는 **마지막** 등장 기준으로 자른다.
  const at = rest.lastIndexOf(".impl.");
  if (at < 0) return null;
  const cellKey = rest.slice(0, at);
  const tail = rest.slice(at + ".impl.".length).split(".");
  if (cellKey === "" || tail.length !== 4 || tail[2] !== "hints") return null;
  const index = Number(tail[3]);
  if (!Number.isInteger(index) || index < 0) return null;
  return {
    kind: "hint",
    cellKey,
    stack: tail[0] as Stack,
    difficulty: tail[1] as Difficulty,
    index,
  };
}

/**
 * 단일 편집 값을 노트북 문서에 대입한다(제자리 변경). 대상이 없으면 조용히 무시.
 *
 * **쓰기 대상은 편집 가능 3필드뿐**이다(계약 §1.1) — 잠금 필드에는 절대 쓰지 않는다.
 * 구현(implementation) 조회는 `stack`으로 한다: 한 셀 안에서 같은 stack이 둘 이상인
 * 구성은 계약이 상정하지 않으며, 그 경우 **첫 번째 일치**를 쓴다.
 */
export function applyNotebookEdit(
  doc: Notebook,
  path: string,
  value: string
): void {
  const addr = parseNotebookPath(path);
  if (!addr) return;
  const cell = doc.cells.find((c) => c.id === addr.cellKey);
  if (!cell) return;

  if (addr.kind === "source") {
    if (cell.type !== "markdown") return;
    cell.source = value;
    return;
  }
  if (cell.type !== "code") return;

  if (addr.kind === "learning_objective") {
    cell.learning_objective = value;
    return;
  }

  const impl = cell.implementations.find((i) => i.stack === addr.stack);
  const variant = impl?.variants[addr.difficulty];
  if (!variant?.hints) return;
  if (addr.index >= variant.hints.length) return;
  variant.hints[addr.index] = value;
}

/**
 * registry 전체를 노트북 문서 사본에 반영한다(계약 §6.3의 `applyNotebookEdits`).
 * 원본은 건드리지 않고 깊은 복사본을 돌려준다.
 */
export function applyNotebookEdits(
  doc: Notebook,
  registry: Map<string, () => string>
): Notebook {
  const next = structuredClone(doc);
  for (const [path, getValue] of registry) {
    let value: string;
    try {
      value = getValue();
    } catch {
      continue; // 언마운트 잔재 등 — 해당 필드만 건너뛴다(전체 저장을 막지 않음)
    }
    applyNotebookEdit(next, path, value);
  }
  return next;
}

/**
 * 노트북 전용 registry (계약 §6.3의 "스냅샷 보존" 규약).
 *
 * **함정**: 같은 markdown 셀이 study/problem 양쪽에서 렌더되지만 같은 시점엔 한쪽만
 * 마운트된다. 기본 registry는 `unregister`에서 항목을 **삭제**하므로, 모드를 전환하면
 * 그 모드에서만 보이던 편집분이 조용히 사라진다.
 *
 * 그래서 `delete`(= unregister)를 가로채 **마지막 값을 스냅샷 getter로 치환**한다.
 * 추가로 `onCommit`으로 그 값을 초안 문서에 되돌려 심는다 — 스냅샷만으로는 부족하기
 * 때문이다: 모드를 **되돌아오면** 필드가 다시 마운트되며 `props.value`(=원본) 기준의
 * 새 getter로 스냅샷을 덮어쓴다. 초안에 커밋해 두면 재마운트 시 편집된 값이
 * `props.value`로 흘러 들어와 두 경로가 같은 값으로 수렴한다.
 *
 * 개념 registry의 동작은 바꾸지 않는다(개념 필드는 항상 마운트 상태라 문제가 없다).
 */
export class NotebookEditRegistry extends Map<string, () => string> {
  /** 언마운트로 확정된 값을 초안 문서에 반영하는 훅. SectionView가 설치한다. */
  onCommit: ((path: string, value: string) => void) | null = null;

  /**
   * 같은 경로를 새 인스턴스가 이미 선점한 상태에서 옛 인스턴스가 떠날 때 호출된다.
   * registry는 건드리지 않고 값만 초안에 커밋한다 — 새 인스턴스는 갱신된 초안 값을
   * props로 받아 DOM을 동기화한다(EditableText/InlineEditor의 value 동기화 효과).
   */
  commitDetached(path: string, getValue: () => string): void {
    try {
      this.onCommit?.(path, getValue());
    } catch {
      /* 언마운트 잔재 — 조용히 무시 */
    }
  }

  /** 편집 중/언마운트 시 확정된 값을 초안 문서에 반영한다. */
  commitValue(path: string, value: string): void {
    this.onCommit?.(path, value);
  }

  override delete(key: string): boolean {
    const getter = super.get(key);
    if (!getter) return false;
    let last: string;
    try {
      last = getter();
    } catch {
      return super.delete(key);
    }
    super.set(key, () => last);
    this.onCommit?.(key, last);
    return true;
  }
}
