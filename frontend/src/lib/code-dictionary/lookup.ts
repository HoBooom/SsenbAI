/**
 * 코드 미니 사전 — 토큰 → 사전 항목 해석(순수 함수).
 * 맵을 인자로 받아 순환 import 없이 테스트 가능하게 유지한다.
 */

import type { AliasContext } from "./aliases";
import type { ApiDictionaryEntry, ParameterEntry, ResolvedToken } from "./types";

export interface Dicts {
  /** canonical 키("numpy.array") → 엔트리 */
  api: Map<string, ApiDictionaryEntry>;
  /** bare 메소드/속성명("reshape") → 후보 엔트리 목록 */
  methods: Map<string, ApiDictionaryEntry[]>;
  /** 공통 파라미터("axis") → 엔트리 */
  params: Map<string, ParameterEntry>;
}

/** dotted 토큰의 세그먼트별 렌더 조각 — text를 이어 붙이면 원문과 동일. */
export interface DottedPart {
  text: string;
  entry: ApiDictionaryEntry | null;
}

/**
 * 메소드 후보가 여럿일 때 셀 import 컨텍스트로 선별.
 * (초기 데이터는 공통 개념을 대표 키 1개로 등록해 모호성을 데이터로 회피하지만,
 *  향후 라이브러리별 분리 등록을 대비한 안전판.)
 */
/** 사전 라이브러리 이름 → 실제 alias 루트 이름(대부분 같지만 예외 존재). */
function aliasRootOf(library: ApiDictionaryEntry["library"]): string {
  if (library === "pytorch") return "torch";
  if (library === "sql") return "sqlite3";
  return library;
}

function pickCandidate(
  cands: ApiDictionaryEntry[],
  alias: AliasContext
): ApiDictionaryEntry {
  if (cands.length === 1) return cands[0];
  const roots = new Set([...alias.prefix.values()].map((v) => v.split(".")[0]));
  // 콘텐츠 실측 기준 우선순위. sklearn을 tensorflow보다 앞에 둔 이유는 `.fit`이
  // 두 라이브러리에 모두 있는데, 우리 코드 셀에서는 sklearn 쪽이 압도적이기 때문이다
  // (Keras는 cv 레슨의 tf 변형에만 등장). 나머지는 등장 빈도 순.
  const pref = ["numpy", "pytorch", "pandas", "sql", "python", "scipy", "sklearn", "tensorflow"] as const;
  const inContext = cands.filter((c) => roots.has(aliasRootOf(c.library)));
  const pool = inContext.length ? inContext : cands;
  for (const lib of pref) {
    const hit = pool.find((c) => c.library === lib);
    if (hit) return hit;
  }
  return pool[0];
}

/**
 * dotted-path 토큰("np.linalg.norm", "v.reshape", "A.T") 해석.
 * 1) 첫 세그먼트가 alias면 canonical 최장 접두 매치(numpy.linalg.norm → numpy.linalg → numpy)
 * 2) alias가 아니면(사용자 변수) 수신자는 plain, 뒤 세그먼트만 METHOD_INDEX 개별 조회
 * 반환 조각의 text 결합은 항상 원문 토큰과 바이트 동일.
 */
export function resolveDotted(
  dicts: Dicts,
  alias: AliasContext,
  token: string
): DottedPart[] {
  const segs = token.split(".");
  const parts: DottedPart[] = [];
  let consumed = 0; // 처리한 원문 세그먼트 수

  const rootCanon = alias.prefix.get(segs[0]);
  if (rootCanon) {
    const rootSegs = rootCanon.split(".");
    const canonical = [...rootSegs, ...segs.slice(1)];
    // 최장 접두 매치 — canonical 길이 L은 최소 rootSegs.length(원문 1세그 대응)
    for (let L = canonical.length; L >= rootSegs.length; L--) {
      const entry = dicts.api.get(canonical.slice(0, L).join("."));
      if (entry) {
        consumed = L - rootSegs.length + 1;
        parts.push({ text: segs.slice(0, consumed).join("."), entry });
        break;
      }
    }
    if (consumed === 0) {
      // alias는 맞지만 사전에 없음 — 루트 세그먼트만 plain으로 소비
      parts.push({ text: segs[0], entry: null });
      consumed = 1;
    }
  } else {
    // 사용자 변수 수신자 — plain
    parts.push({ text: segs[0], entry: null });
    consumed = 1;
  }

  // 잔여 세그먼트: 메소드/속성 개별 조회(".reshape", ".T", ".grad")
  for (let i = consumed; i < segs.length; i++) {
    const cands = dicts.methods.get(segs[i]);
    parts.push({
      text: `.${segs[i]}`,
      entry: cands?.length ? pickCandidate(cands, alias) : null,
    });
  }
  return parts;
}

/**
 * 단일 메소드/속성명 해석 — `np.arange(12).reshape(2, 6)`처럼 호출 결과에
 * 체이닝된 메소드는 dotted 토큰으로 잡히지 않고(`)` 뒤의 `.` 단절) 단일
 * word로 온다. 직전 문자가 `.`일 때 이 함수로 METHOD_INDEX를 조회한다.
 */
export function resolveMethod(
  dicts: Dicts,
  alias: AliasContext,
  name: string
): ApiDictionaryEntry | null {
  const cands = dicts.methods.get(name);
  return cands?.length ? pickCandidate(cands, alias) : null;
}

/** 단일 identifier 토큰 — from-import 단일명(DataLoader, norm 등) 해석. */
export function resolveBare(
  dicts: Dicts,
  alias: AliasContext,
  word: string
): ApiDictionaryEntry | null {
  const canonical = alias.bare.get(word);
  return canonical ? (dicts.api.get(canonical) ?? null) : null;
}

/**
 * import 문에서의 모듈 경로 해석 — `import numpy as np`의 `numpy`,
 * `from torch.utils.data import DataLoader`의 `torch.utils.data`.
 * 일반 코드와 달리 alias 정규화 없이 경로 그대로 조회하고,
 * 사전에 없으면 상위 경로로 물러선다(torch.utils.data → torch.utils → torch).
 */
export function resolveImportPath(
  dicts: Dicts,
  path: string
): ApiDictionaryEntry | null {
  const segs = path.split(".");
  for (let L = segs.length; L >= 1; L--) {
    const hit = dicts.api.get(segs.slice(0, L).join("."));
    if (hit) return hit;
  }
  return null;
}

/**
 * 키로 엔트리 찾기 — 모듈 경로 키는 api 맵, 수신자 타입 키(Axes.set·DataFrame.merge …)는
 * METHOD_INDEX에 들어가 있으므로 양쪽을 모두 본다.
 */
function entryByKey(dicts: Dicts, key: string): ApiDictionaryEntry | null {
  const direct = dicts.api.get(key);
  if (direct) return direct;
  const bare = key.split(".").pop();
  return bare
    ? (dicts.methods.get(bare)?.find((e) => e.key === key) ?? null)
    : null;
}

/**
 * kwarg 이름 해석 — ① 호출 중인 함수의 parameters(함수별 의미)
 * ② 공통 파라미터 사전 폴백. 둘 다 없으면 null(클릭 불가).
 */
export function resolveKwarg(
  dicts: Dicts,
  callFnKey: string | null,
  name: string
): ResolvedToken | null {
  const param = dicts.params.get(name) ?? null;
  let inFunction: { fnEntry: ApiDictionaryEntry; meaning: string } | undefined;
  if (callFnKey) {
    const fnEntry = entryByKey(dicts, callFnKey);
    const p = fnEntry?.parameters?.find((x) => x.name === name);
    if (fnEntry && p) inFunction = { fnEntry, meaning: p.meaning };
  }
  if (!param && !inFunction) return null;
  return { type: "param", param, inFunction };
}
