/**
 * 코드 미니 사전 — 조립·공개 표면.
 *
 * API_DICTIONARY: canonical 키("numpy.array") → 엔트리 (alias-rooted 조회)
 * METHOD_INDEX : bare 메소드/속성명("reshape") → 후보 목록 (수신자 미상 조회)
 * PARAM_DICTIONARY: 공통 파라미터("axis") → 엔트리
 *
 * 수신자 타입 키(ndarray.*, Tensor.*, Model.*)는 METHOD_INDEX로,
 * 모듈 경로 키(numpy.*, torch.* …)는 API_DICTIONARY로 등록된다.
 */

import type { ApiDictionaryEntry, ParameterEntry } from "./types";
import { NUMPY_ENTRIES } from "./entries/numpy";
import { NDARRAY_ENTRIES } from "./entries/ndarray";
import { PYTORCH_ENTRIES } from "./entries/pytorch";
import { TENSORFLOW_ENTRIES } from "./entries/tensorflow";
import { PARAM_ENTRIES } from "./entries/params";
import { SCIPY_ENTRIES } from "./entries/scipy";
import { PYTHON_ENTRIES } from "./entries/python";
import { PYTHON_KEYWORD_ENTRIES } from "./entries/python-keywords";
import { PANDAS_ENTRIES } from "./entries/pandas";
import { SQL_ENTRIES } from "./entries/sql";
import { MATPLOTLIB_ENTRIES } from "./entries/matplotlib";
import { SKLEARN_ENTRIES } from "./entries/sklearn";
import type { Dicts } from "./lookup";

export type {
  ApiDictionaryEntry,
  ParameterEntry,
  ResolvedToken,
  DictKind,
  LibraryUsage,
} from "./types";
export type { Dicts, DottedPart } from "./lookup";
export {
  resolveDotted,
  resolveBare,
  resolveKwarg,
  resolveMethod,
  resolveImportPath,
} from "./lookup";
export { parseImportAliases, type AliasContext } from "./aliases";

/** 키의 첫 세그먼트가 수신자 타입이면 bare 메소드명으로 색인한다. */
const RECEIVER_ROOTS = new Set([
  "ndarray",
  "Tensor",
  "Model",
  "Generator",
  "DataFrame",
  "Timestamp",
  "Connection",
  // 파이썬 내장 타입 메소드(str.split 등) — 변수명이 무엇이든(row, line, ...)
  // bare 메소드명으로 조회되도록 ndarray와 같은 방식으로 등록한다.
  "str",
  "dict",
  "list",
  "set",
  "Path",
  "DictWriter",
  // 시각화·ML 수신자(2026-08-04) — ax/fig/model/clf/pipe 등 변수명이 제각각이라
  // 타입 루트로 등록해 bare 메소드명으로 조회한다.
  "Axes",
  "Figure",
  "Estimator",
  "Module",
  "Bunch",
  "Hash",
  "DictReader",
  "object",
]);

const ALL_ENTRIES: ApiDictionaryEntry[] = [
  ...NUMPY_ENTRIES,
  ...NDARRAY_ENTRIES,
  ...PYTORCH_ENTRIES,
  ...TENSORFLOW_ENTRIES,
  ...SCIPY_ENTRIES,
  ...PYTHON_ENTRIES,
  ...PYTHON_KEYWORD_ENTRIES,
  ...PANDAS_ENTRIES,
  ...SQL_ENTRIES,
  ...MATPLOTLIB_ENTRIES,
  ...SKLEARN_ENTRIES,
];

/**
 * 사전 조립 — overrides(관리자 편집분, GET /code-dictionary)를 정적 엔트리 위에
 * 병합한다. 키 규약: "entry:{canonical}"(ApiDictionaryEntry 부분 패치),
 * "param:{name}"(ParameterEntry 부분 패치). 정적 사전에 없는 키는 무시(안전).
 */
export function buildDicts(overrides?: Record<string, unknown>): Dicts {
  const api = new Map<string, ApiDictionaryEntry>();
  const methods = new Map<string, ApiDictionaryEntry[]>();

  const patched = (entry: ApiDictionaryEntry): ApiDictionaryEntry => {
    const doc = overrides?.[`entry:${entry.key}`];
    return doc && typeof doc === "object"
      ? { ...entry, ...(doc as Partial<ApiDictionaryEntry>), key: entry.key, kind: entry.kind, library: entry.library }
      : entry;
  };

  const register = (key: string, entry: ApiDictionaryEntry) => {
    const root = key.split(".")[0];
    if (RECEIVER_ROOTS.has(root)) {
      const bare = key.split(".").pop()!;
      const list = methods.get(bare) ?? [];
      if (!list.includes(entry)) list.push(entry);
      methods.set(bare, list);
    } else {
      if (process.env.NODE_ENV !== "production" && api.has(key)) {
        console.warn(`[code-dictionary] 중복 키: ${key}`);
      }
      api.set(key, entry);
    }
  };

  for (const raw of ALL_ENTRIES) {
    const entry = patched(raw);
    register(entry.key, entry);
    for (const alias of entry.aliases ?? []) register(alias, entry);
  }

  const params = new Map<string, ParameterEntry>();
  for (const raw of PARAM_ENTRIES) {
    if (process.env.NODE_ENV !== "production" && params.has(raw.key)) {
      console.warn(`[code-dictionary] 중복 파라미터 키: ${raw.key}`);
    }
    const doc = overrides?.[`param:${raw.key}`];
    params.set(
      raw.key,
      doc && typeof doc === "object"
        ? { ...raw, ...(doc as Partial<ParameterEntry>), key: raw.key }
        : raw
    );
  }

  return { api, methods, params };
}

export const CODE_DICTIONARY: Dicts = buildDicts();
