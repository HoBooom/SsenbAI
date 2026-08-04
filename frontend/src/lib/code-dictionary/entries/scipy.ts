/**
 * SciPy 사전 엔트리. 저작 규칙은 numpy.ts 상단 주석 참조.
 */

import type { ApiDictionaryEntry } from "../types";

export const SCIPY_ENTRIES: ApiDictionaryEntry[] = [
  {
    key: "scipy",
    displayName: "scipy",
    library: "scipy",
    kind: "library",
    summary: "NumPy 위에 얹은 과학·통계 계산 도구 모음입니다.",
    purpose:
      "NumPy만으로는 직접 짜야 하는 통계·최적화·신호처리 계산을 이미 검증된 함수로 쓰려고 불러옵니다. 배열을 다루는 기본기는 NumPy가 맡고, SciPy는 그 위에서 확률분포·엔트로피·거리 계산처럼 한 단계 전문적인 도구를 얹어 줍니다.",
    typicalUses: [
      "확률분포 다루기(stats)",
      "엔트로피·KL 발산 같은 정보량 계산",
      "최적화·수치 적분",
      "거리·유사도 계산",
    ],
    importForms: ["from scipy import stats", "import scipy"],
    officialDocsUrl: "https://docs.scipy.org/doc/scipy/",
  },
  {
    key: "scipy.stats",
    displayName: "scipy.stats",
    library: "scipy",
    kind: "module",
    summary: "확률분포와 통계 함수(엔트로피·검정 등)를 모아 둔 모듈입니다.",
    purpose:
      "SciPy에서 확률·통계 부분만 골라 쓰려고 불러옵니다. 정규분포 같은 분포를 객체로 다루거나, 엔트로피·KL 발산처럼 손으로 짜면 실수하기 쉬운 계산을 안전하게 처리합니다.",
    typicalUses: ["확률분포 만들고 표본 뽑기", "엔트로피·KL 발산 계산", "통계 검정"],
    importForms: ["from scipy import stats"],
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
