/**
 * SciPy 사전 엔트리. 저작 규칙은 numpy.ts 상단 주석 참조.
 */

import type { ApiDictionaryEntry } from "../types";

export const SCIPY_ENTRIES: ApiDictionaryEntry[] = [
  {
    key: "scipy.stats",
    displayName: "scipy.stats",
    library: "scipy",
    kind: "module",
    summary: "확률분포와 통계 함수(엔트로피·검정 등)를 모아 둔 모듈입니다.",
    example: "from scipy import stats",
    officialDocsUrl: "https://docs.scipy.org/doc/scipy/reference/stats.html",
  },
  {
    key: "scipy.stats.entropy",
    displayName: "stats.entropy",
    library: "scipy",
    kind: "function",
    summary: "확률분포의 엔트로피, 또는 두 분포의 KL 발산을 계산합니다.",
    signature: "stats.entropy(pk, qk=None, base=None)",
    parameters: [
      { name: "pk", meaning: "기준 확률분포(합이 1이 되도록 자동 정규화)" },
      { name: "qk", meaning: "주면 pk에서 qk로의 KL 발산을 계산" },
      { name: "base", meaning: "로그의 밑(기본 e = nat, 2면 bit)" },
    ],
    returns: "엔트로피(qk 없음) 또는 KL 발산(qk 있음) 값.",
    example: "stats.entropy([0.5, 0.5], base=2)   # → 1.0 (bit)",
    caution: "qk를 주면 엔트로피가 아니라 KL 발산이 됩니다 — 인자 순서에 주의하세요.",
    officialDocsUrl: "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.entropy.html",
  },
];
