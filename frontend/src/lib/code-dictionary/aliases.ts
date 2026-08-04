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
  // 프로그래밍·데이터 트랙 — 노트북 첫 셀만 import하고 뒤 셀은 alias만
  // 쓰는 구성이 많아(§3-1 규칙과 동일 사유) 관용 기본값을 둔다.
  ["pd", "pandas"],
  ["pandas", "pandas"],
  ["json", "json"],
  ["csv", "csv"],
  ["os", "os"],
  ["pathlib", "pathlib"],
  ["sqlite3", "sqlite3"],
  ["tempfile", "tempfile"],
  // 시각화·ML 트랙(2026-08-04)
  ["plt", "matplotlib.pyplot"],
  ["matplotlib", "matplotlib"],
  ["mpl", "matplotlib"],
  ["font_manager", "matplotlib.font_manager"],
  ["sklearn", "sklearn"],
  ["math", "math"],
  ["hashlib", "hashlib"],
  ["re", "re"],
  ["io", "io"],
  ["time", "time"],
  ["collections", "collections"],
];

const DEFAULT_BARE: ReadonlyArray<[string, string]> = [
  ["DataLoader", "torch.utils.data.DataLoader"],
  ["Path", "pathlib.Path"],
  ["DictReader", "csv.DictReader"],
  ["DictWriter", "csv.DictWriter"],
  // 파이썬 내장 함수(builtins) — import 없이 항상 쓰이므로 여기서 직접 연결한다.
  // PyCode.tsx의 BUILTINS 색칠 분기가 먼저 걸리는 이름들은 lex()에서 이 맵을
  // 우선 조회하도록 손봤다(builtin 색상 대신 사전 클릭으로).
  ["print", "python.print"],
  ["len", "python.len"],
  ["range", "python.range"],
  ["zip", "python.zip"],
  ["open", "python.open"],
  ["int", "python.int"],
  ["float", "python.float"],
  ["str", "python.str"],
  ["list", "python.list"],
  ["dict", "python.dict"],
  ["set", "python.set"],
  ["tuple", "python.tuple"],
  ["enumerate", "python.enumerate"],
  ["map", "python.map"],
  ["round", "python.round"],
  ["next", "python.next"],
  ["iter", "python.iter"],
  ["super", "python.super"],
  // BUILTINS 색칠 대상은 아니지만 자주 쓰이는 내장 함수 — 기존 resolveBare
  // 경로로 바로 클릭 가능해진다(별도 lex.ts 변경 불요).
  ["sorted", "python.sorted"],
  ["sum", "python.sum"],
  ["min", "python.min"],
  ["max", "python.max"],
  ["abs", "python.abs"],
  ["isinstance", "python.isinstance"],
  ["type", "python.type"],
  ["all", "python.all"],
  ["any", "python.any"],
  ["bool", "python.bool"],
  ["repr", "python.repr"],
  ["filter", "python.filter"],
  ["format", "python.format"],
  ["reversed", "python.reversed"],
  // 문법 키워드(2026-08-04) — 비전공 학습자는 라이브러리보다 문법에서 먼저 막힌다.
  // PyCode의 KEYWORDS 분기가 이 맵을 조회해 색은 유지한 채 클릭 가능해진다.
  ["def", "python.def"],
  ["return", "python.return"],
  ["class", "python.class"],
  ["for", "python.for"],
  ["in", "python.in"],
  ["if", "python.if"],
  ["elif", "python.elif"],
  ["else", "python.else"],
  ["while", "python.while"],
  ["break", "python.break"],
  ["continue", "python.continue"],
  ["pass", "python.pass"],
  ["lambda", "python.lambda"],
  ["with", "python.with"],
  ["import", "python.import"],
  ["from", "python.from"],
  ["as", "python.as"],
  ["None", "python.None"],
  ["True", "python.True"],
  ["False", "python.False"],
  ["and", "python.and"],
  ["or", "python.or"],
  ["not", "python.not"],
  ["is", "python.is"],
  ["try", "python.try"],
  ["except", "python.except"],
  ["raise", "python.raise"],
  ["assert", "python.assert"],
  ["yield", "python.yield"],
  // 예외 클래스(2026-08-04) — except 절과 raise 문에서 가장 자주 만난다
  ["Exception", "python.Exception"],
  ["ValueError", "python.ValueError"],
  ["TypeError", "python.TypeError"],
  ["KeyError", "python.KeyError"],
  ["IndexError", "python.IndexError"],
  ["FileNotFoundError", "python.FileNotFoundError"],
  ["RuntimeError", "python.RuntimeError"],
  ["ZeroDivisionError", "python.ZeroDivisionError"],
  ["AttributeError", "python.AttributeError"],
  ["NotImplementedError", "python.NotImplementedError"],
  ["globals", "python.globals"],
  ["Counter", "collections.Counter"],
  ["defaultdict", "collections.defaultdict"],
  ["StringIO", "io.StringIO"],
  ["PurePosixPath", "pathlib.PurePosixPath"],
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
