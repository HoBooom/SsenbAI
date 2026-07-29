/**
 * Deterministic slot matching — mirrors the future
 * `POST /notebooks/{id}/cells/{cid}/verify` response shape.
 * No code execution, no LLM. Pure comparison of placed blocks vs expected.
 */
import type {
  BlockVerifyResponse,
  CellOutputItem,
  CellVariant,
  Difficulty,
  ErrorOutput,
  Stack,
  StreamOutput,
} from "./types";
import { getPositions } from "./cell";

function normalize(s: string): string {
  return s.replace(/\s+/g, " ").trim();
}

/**
 * 예외 헤더 줄 — `NameError: ...` / `  ValueError:` 형태.
 * **엔진(`engine/app/matcher.py::_ERROR_LINE`)과 문자 단위로 동일해야 한다**
 * (계약 §6.3 원문 — 두 구현이 같은 판정을 내는 것이 계약의 요구).
 *   `^\s*[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception|Warning):` + MULTILINE
 * 콜론 뒤 후행 공백을 두지 않는다 — 메시지 없는 예외(`"ValueError:"`)에서 엔진과 갈린다.
 * 대소문자를 구분한다(`toLowerCase()` 선처리 폐기가 오탐 차단의 핵심 — `max error:`는
 * 소문자라 매칭되지 않고, `MergeError` 같은 본문 언급도 줄 머리가 아니면 매칭되지 않는다).
 */
const EXC_HEADER = /^\s*[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception|Warning):/m;
const TRACEBACK = "Traceback (most recent call last)";

/**
 * 레거시 문자열 `static_output`의 출력 종류 판정 — **`outputs` 부재 경로에만** 쓴다.
 *
 * 계약 §6.3으로 두 가지를 교정했다:
 *  1. `chart` 분기 폐기 — 저작 불가 타입이었고, 유일한 효과가 placeholder 문장
 *     (`[matplotlib figure] …`)에 "출력 (차트)" 라벨을 잘못 붙이는 것이었다.
 *     진짜 그림은 저작된 `outputs[]`의 `image` 원소로만 표현한다.
 *  2. `table` 휴리스틱 폐기 — 렌더가 어차피 `<pre>`라 라벨만 틀렸다. 진짜 표는
 *     구조화 `TableOutput`으로만.
 *  3. `error` 오탐 차단 — 부분문자열 `"error"` 매칭이 정상 출력 수십 건
 *     (`relation max error: 0.000000`, `credential=<API_KEY> error=timeout` 등)을
 *     붉은 에러 프레임으로 렌더하고 있었다. 트레이스백 머리글 또는 예외 헤더 줄로 좁힌다.
 */
export function classifyOutput(
  staticOutput: string,
  intentionalError: boolean
): "stream" | "error" {
  if (intentionalError) return "error";
  if (staticOutput.includes(TRACEBACK)) return "error";
  if (EXC_HEADER.test(staticOutput)) return "error";
  return "stream";
}

/**
 * **하위호환 seam의 단일 지점**(계약 §3.3 / §7.4.2).
 * 렌더러는 문자열 `static_output`을 직접 읽지 않고 항상 이 함수를 통과한다.
 *
 *  - `outputs`가 있으면 그대로가 렌더 정본.
 *  - 없고 `static_output`이 비어있지 않으면 레거시 1원소로 감싼다(오늘과 동형).
 *  - 둘 다 없으면 빈 배열 — 렌더러는 아무것도 그리지 않는다.
 */
export function resolveOutputs(
  variant: { static_output?: string; outputs?: CellOutputItem[] },
  intentionalError: boolean
): CellOutputItem[] {
  if (variant.outputs && variant.outputs.length > 0) return variant.outputs;
  const text = variant.static_output ?? "";
  if (!text.trim()) return [];
  const type = classifyOutput(text, intentionalError);
  return [{ type, text } as StreamOutput | ErrorOutput];
}

export interface VerifyParams {
  cellId: string;
  difficulty: Difficulty;
  stack: Stack;
  variant: CellVariant;
  intentionalError: boolean;
  /** ordered block values placed by the learner */
  placements: string[];
}

export function verifyPlacement(params: VerifyParams): BlockVerifyResponse {
  const { cellId, difficulty, stack, variant, intentionalError, placements } =
    params;
  const positions = getPositions(variant);

  const slot_results = positions.map((pos, i) => {
    const placed = placements[i] ?? null;
    const correct = placed !== null && normalize(placed) === normalize(pos.expected);
    return { slot_id: pos.key, placed, correct };
  });

  const correct =
    slot_results.length > 0 && slot_results.every((r) => r.correct);

  // 출력은 배치가 정답일 때만 붙는다(UI는 reveal_on_complete로 한 번 더 게이트).
  // typed `outputs`가 있으면 그대로, 없으면 레거시 문자열 폴백 — resolveOutputs 단일 seam.
  const outputs: CellOutputItem[] = correct
    ? resolveOutputs(variant, intentionalError)
    : [];

  return {
    cell_id: cellId,
    difficulty,
    stack,
    correct,
    slot_results,
    outputs,
    reveal_on_complete: variant.reveal_on_complete,
    meta: { deterministic: true, llm_cost_usd: 0 },
  };
}
