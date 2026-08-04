/**
 * 코드 미니 사전 — 타입 정의.
 *
 * 챕터 무관 전역 사전: 같은 함수/메소드/속성/파라미터는 어느 레슨에서 클릭해도
 * 같은 항목을 보여준다(챕터별 맥락 해설 없음 — 필요 시 별도 레이어로 확장).
 * 백엔드 계약이 아니라 프론트 로컬 데이터라 lib/types.ts(콘텐츠 스키마 미러)와 분리.
 */

export type DictLibrary =
  | "numpy"
  | "pytorch"
  | "tensorflow"
  | "sklearn"
  | "scipy"
  | "python"
  | "pandas"
  | "sql"
  | "matplotlib";

export type DictKind =
  | "function"
  | "method"
  | "attribute"
  | "parameter"
  | "module"
  /** 라이브러리 루트 — "왜 import 하는가"를 설명하는 최상위 항목 */
  | "library"
  | "class"
  /** 파이썬 문법 키워드(for·def·lambda …) */
  | "keyword";

/** 함수별 파라미터 서술(엔트리 내부). */
export interface EntryParameter {
  /** 파라미터 이름 (예: "axis") */
  name: string;
  /** 이 함수에서의 의미 — 1문장 */
  meaning: string;
}

export interface ApiDictionaryEntry {
  /** canonical 전체 경로 — "numpy.array", "ndarray.reshape", "torch.nn.Linear" */
  key: string;
  /** 팝오버 헤더 표기 — 보통 짧은 관용 표기("np.array", ".reshape") */
  displayName: string;
  library: DictLibrary;
  kind: DictKind;
  /** 한 줄 설명(≤60자, ~습니다체) */
  summary: string;
  /** 기본 형태 — "np.array(object, dtype=None)" */
  signature?: string;
  /** 주요 파라미터와 의미 */
  parameters?: EntryParameter[];
  /** 반환값 서술 */
  returns?: string;
  /** 간단 예시(1~3줄, `# → 결과` 주석 포함) */
  example?: string;
  /** 주의할 점 — 흔한 실수 1가지 */
  caution?: string;
  /**
   * kind="library"·"module" 전용 — "이 라이브러리를 왜 불러오는가"(2~3문장).
   * 학습자가 import 줄을 클릭했을 때 첫 화면에 오는 답.
   */
  purpose?: string;
  /** 라이브러리/모듈 전용 — 대표 용도 목록(짧은 구 단위 3~5개) */
  typicalUses?: string[];
  /** 라이브러리/모듈 전용 — 관용 import 형태("import numpy as np") */
  importForms?: string[];
  officialDocsUrl?: string;
  /**
   * 대체 canonical 키 — 같은 항목을 다른 경로/이름으로도 조회 가능하게.
   * 예: ndarray.reshape의 aliases: ["Tensor.reshape"] (PyTorch 텐서 공통 서술).
   */
  aliases?: string[];
  /** 관련 항목 canonical 키(향후 팝오버 내 링크용) */
  related?: string[];
}

/** 공통 파라미터 사전 항목 — 함수별 서술이 없을 때의 일반 의미 폴백. */
export interface ParameterEntry {
  /** 파라미터 이름 — "axis" */
  key: string;
  displayName: string;
  /** 한 줄 설명 */
  summary: string;
  /** 여러 라이브러리에서의 일반적 의미 */
  commonMeaning: string;
  /** 짧은 사용 예시들 */
  examples?: string[];
  caution?: string;
}

/**
 * 라이브러리 항목에 붙는 "이 코드에서의 사용" 맥락 — 정적 사전에는 없고
 * 코드 셀을 렉싱할 때 수집된다. "왜 import 했는가"에 그 코드 고유의 답을 준다.
 */
export interface LibraryUsage {
  /** 코드에서 실제 쓴 별칭("np") — 별칭 없이 모듈명 그대로면 생략 */
  alias?: string;
  /** 이 코드에서 그 라이브러리로 호출·참조한 항목 표시명(등장 순·중복 제거) */
  used: string[];
}

/** lookup 결과 — 토큰이 클릭 가능해질 때 렌더러에 전달되는 정보. */
export type ResolvedToken =
  | { type: "entry"; entry: ApiDictionaryEntry; usage?: LibraryUsage }
  | {
      type: "param";
      param: ParameterEntry | null;
      /** 함수별 서술(있을 때) — 팝오버에서 "이 함수에서의 의미"로 병기 */
      inFunction?: { fnEntry: ApiDictionaryEntry; meaning: string };
    };
