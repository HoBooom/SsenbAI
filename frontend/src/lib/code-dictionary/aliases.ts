/**
 * import alias 해석 — `np.array` → `numpy.array` 정규화의 앞단.
 *
 * 노트북/개념 코드 셀은 대개 앞 셀에서 import하고 뒤 셀은 alias만 쓰므로,
 * 셀 자체에 import가 없어도 동작하도록 관용 기본값(DEFAULT_ALIAS_MAP)을 두고
 * 셀 내 import 파싱 결과가 그것을 덮어쓴다.
 */

export interface AliasContext {
  /** 접두 alias — "np" → "numpy", "F" → "torch.nn.functional" */
  prefix: Map<string, string>;
  /** from-import 단일명 — "norm" → "numpy.linalg.norm" */
  bare: Map<string, string>;
}

/** 관용 기본 alias(콘텐츠 실측 기준). 셀 내 import가 있으면 덮어쓴다. */
const DEFAULT_PREFIX: ReadonlyArray<[string, string]> = [
  ["np", "numpy"],
  ["numpy", "numpy"],
  ["torch", "torch"],
  ["tf", "tensorflow"],
  ["tensorflow", "tensorflow"],
  ["nn", "torch.nn"],
  ["F", "torch.nn.functional"],
  ["optim", "torch.optim"],
  ["layers", "tensorflow.keras.layers"],
  ["keras", "tensorflow.keras"],
  ["transforms", "torchvision.transforms"],
  ["datasets", "torchvision.datasets"],
  ["scipy", "scipy"],
];

const DEFAULT_BARE: ReadonlyArray<[string, string]> = [
  ["DataLoader", "torch.utils.data.DataLoader"],
];

const IMPORT_AS_RE = /^\s*import\s+([\w.]+)\s+as\s+(\w+)\s*$/;
const IMPORT_PLAIN_RE = /^\s*import\s+([\w.]+)\s*$/;
const FROM_IMPORT_RE = /^\s*from\s+([\w.]+)\s+import\s+(.+?)\s*$/;

/**
 * 코드 셀 단위 import 파서. 라인 정규식 기반(파이썬 파서 불요 —
 * 교육 콘텐츠 코드는 저작 통제 하의 단순 import만 쓴다).
 */
export function parseImportAliases(code: string): AliasContext {
  const prefix = new Map(DEFAULT_PREFIX);
  const bare = new Map(DEFAULT_BARE);

  for (const line of code.split("\n")) {
    let m = IMPORT_AS_RE.exec(line);
    if (m) {
      prefix.set(m[2], m[1]);
      continue;
    }
    m = IMPORT_PLAIN_RE.exec(line);
    if (m) {
      // `import torch.nn.functional` → 첫 세그먼트로 접근하므로 루트만 등록
      const root = m[1].split(".")[0];
      prefix.set(root, root);
      continue;
    }
    m = FROM_IMPORT_RE.exec(line);
    if (m) {
      const mod = m[1];
      for (const part of m[2].split(",")) {
        const seg = part.trim();
        if (!seg) continue;
        const asMatch = /^(\w+)\s+as\s+(\w+)$/.exec(seg);
        const name = asMatch ? asMatch[1] : seg;
        const local = asMatch ? asMatch[2] : seg;
        if (!/^\w+$/.test(name) || !/^\w+$/.test(local)) continue;
        const full = `${mod}.${name}`;
        // `from torch import nn` → nn은 모듈(접두)로도, 단일명으로도 쓰인다
        prefix.set(local, full);
        bare.set(local, full);
      }
    }
  }
  return { prefix, bare };
}
