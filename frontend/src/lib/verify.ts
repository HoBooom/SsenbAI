/**
 * Deterministic slot matching — mirrors the future
 * `POST /notebooks/{id}/cells/{cid}/verify` response shape.
 * No code execution, no LLM. Pure comparison of placed blocks vs expected.
 */
import type {
  BlockVerifyResponse,
  CellVariant,
  Difficulty,
  Framework,
  OutputType,
  VerifyOutput,
} from "./types";
import { getPositions } from "./cell";

function normalize(s: string): string {
  return s.replace(/\s+/g, " ").trim();
}

export function classifyOutput(
  staticOutput: string,
  intentionalError: boolean
): OutputType {
  if (intentionalError) return "error";
  const t = staticOutput.toLowerCase();
  if (t.includes("traceback") || t.includes("error")) return "error";
  if (t.includes("[matplotlib figure]") || t.includes("chart") || t.includes("곡선"))
    return "chart";
  // tabular if multiple lines share a column separator
  const lines = staticOutput.split("\n").filter(Boolean);
  if (lines.length >= 2 && lines.every((l) => l.includes("|"))) return "table";
  return "stream";
}

export interface VerifyParams {
  cellId: string;
  difficulty: Difficulty;
  framework: Framework;
  variant: CellVariant;
  intentionalError: boolean;
  /** ordered block values placed by the learner */
  placements: string[];
}

export function verifyPlacement(params: VerifyParams): BlockVerifyResponse {
  const { cellId, difficulty, framework, variant, intentionalError, placements } =
    params;
  const positions = getPositions(variant);

  const slot_results = positions.map((pos, i) => {
    const placed = placements[i] ?? null;
    const correct = placed !== null && normalize(placed) === normalize(pos.expected);
    return { slot_id: pos.key, placed, correct };
  });

  const correct =
    slot_results.length > 0 && slot_results.every((r) => r.correct);

  // static_output is only attached once the placement is correct (the UI
  // gates visibility further via reveal_on_complete).
  const outputs: VerifyOutput[] = correct
    ? [
        {
          type: classifyOutput(variant.static_output, intentionalError),
          text: variant.static_output,
        },
      ]
    : [];

  return {
    cell_id: cellId,
    difficulty,
    framework,
    correct,
    slot_results,
    outputs,
    reveal_on_complete: variant.reveal_on_complete,
    meta: { deterministic: true, llm_cost_usd: 0 },
  };
}
