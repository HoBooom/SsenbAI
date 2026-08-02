/**
 * 커리큘럼 데이터 (Claude Design "Curriculum.dc.html" 이식, 2026-07-11).
 * 흐름 맵(단계·과목) + 과목 상세(챕터·세부목차 + 수학 리치 메타데이터).
 * 수학 챕터는 실제 레슨 슬러그(slug)로 링크 매핑 — 학습 가능.
 */
import curriculumJson from "./curriculum.json";

export interface CChapter {
  title: string;
  hint?: string;
  subs?: string[];
  desc?: string;
  links?: string;
  concepts?: string[];
  tags?: string[];
  done?: number;
  studyingIdx?: number;
  /** 실제 레슨 슬러그 — /lessons/{trackId}.{slug} */
  slug?: string;
}
export interface CSubject {
  no: number;
  id: string;
  title: string;
  oneLiner: string;
  tag?: { label: string; tone: "info" | "hot" };
  chips: string[];
  status: "available" | "preview";
  progress?: number;
  progressDetail?: string;
  chapters: CChapter[];
  /** 실제 트랙 id — 저작된 콘텐츠가 있는 과목만(programming·math·ml) */
  trackId?: string;
}
export interface CStage {
  key: string;
  label: string;
  sub: string;
  required: boolean;
  columns: 1 | 2;
  note: string;
  subjects: CSubject[];
}

const T6 = ["AI필수", "NLP/LLM", "CV", "추천", "GNN", "RL"];
const c = (title: string, hint?: string, subs?: string[], extra?: Partial<CChapter>): CChapter =>
  Object.assign({ title, hint, subs: subs || [] }, extra || {});

// 프로그래밍·데이터 10챕터 → 실제 레슨 슬러그(순서 대응)
const PROG_SLUGS = [
  "ai-era-coding",
  "python-bridge",
  "dev-env-and-git",
  "error-to-verification",
  "numpy-tensor-sense",
  "pandas-explore",
  "pandas-features",
  "sql-for-ai",
  "data-validation-eda",
  "ai-data-pipeline",
];

// 수학 11챕터 → 실제 레슨 슬러그(순서 대응)
const MATH_SLUGS = [
  "data-representation",
  "linear-algebra-numerics",
  "functions-and-differentiation",
  "optimization",
  "probability-statistics",
  "information-theory-loss",
  "advanced-linalg-dimreduction",
  "transformer-math",
  "generative-ai-math",
  "rl-preference-optimization",
  "generalization-high-dim",
];

/* ── ml 트랙: curriculum.json(단일 진실원)에서 챕터 파생 ──────────────────────
 * 15장 커리큘럼을 이 파일에 손으로 옮겨 적으면 반드시 드리프트가 생긴다
 * (실제로 구 9장 목록이 남아 커리큘럼 페이지가 옛 목차를 보여 줬다).
 * 제목·세부목차·설명·개념·AI 연결은 전부 curriculum.json에서 읽고,
 * 화면용 부가 문구(hint)와 진도 표시(done·studyingIdx)만 오버레이로 얹는다. */
type RawSubTopic = { title: string; summary?: string; section_id?: string };
type RawLessonRef = {
  slug: string;
  title: string;
  description?: string;
  tags?: string[];
  key_concepts?: string[];
  ai_links?: string[];
  sub_topics?: RawSubTopic[];
};
type RawCurriculum = { tracks: { id: string; levels: { lessons: RawLessonRef[] }[] }[] };

function chaptersFromTrack(
  trackId: string,
  overlay: Record<string, Partial<CChapter>> = {},
): CChapter[] {
  const track = (curriculumJson as RawCurriculum).tracks.find((tr) => tr.id === trackId);
  if (!track) return [];
  return track.levels
    .flatMap((lv) => lv.lessons)
    .map((l) => ({
      title: l.title,
      subs: (l.sub_topics ?? []).map((s) => s.title),
      desc: l.description,
      links: (l.ai_links ?? []).join(" · "),
      concepts: l.key_concepts ?? [],
      tags: l.tags ?? [],
      slug: l.slug,
      ...(overlay[l.slug] ?? {}),
    }));
}

/** 머신러닝 15장 — 화면용 한 줄 힌트(콘텐츠는 curriculum.json이 원본). */
const ML_HINTS: Record<string, Partial<CChapter>> = {
  "problem-design": { hint: "알고리즘보다 먼저, 문제 계약" },
  "data-contract-eda": { hint: "한 행은 무엇인가" },
  "splits-baselines-leakage": { hint: "점수가 너무 좋을 때" },
  "feature-engineering-pipeline": { hint: "누수를 막는 순서" },
  "evaluation-tuning-uncertainty": { hint: "무엇을 최적화할 것인가" },
  "linear-regression": { hint: "실무의 영원한 베이스라인" },
  "logistic-regression": { hint: "점수를 확률로, 확률을 결정으로" },
  "decision-trees": { hint: "사람이 읽는 규칙" },
  "model-studio": { hint: "kNN·나이브베이즈·SVM" },
  "bagging-random-forest": { hint: "여러 그루의 투표" },
  "gradient-boosting-gbdt": { hint: "정형 데이터 실무의 심장" },
  "clustering": { hint: "정답 없이 구조 찾기" },
  "dimensionality-reduction": { hint: "고차원을 볼 수 있게" },
  "anomaly-detection": { hint: "드문 사건을 잡아내기" },
  "explainability-fairness-robustness": { hint: "설명·공정성·AI 시스템 통합" },
};

const ML_CHAPTERS: CChapter[] = chaptersFromTrack("ml", ML_HINTS);
const ML_SUB_COUNT = ML_CHAPTERS.reduce((n, ch) => n + (ch.subs?.length ?? 0), 0);

export const CURRICULUM: CStage[] = [
  {
    key: "foundation", label: "기초", sub: "FOUNDATION", required: true, columns: 2,
    note: "AI를 다루는 데 필요한 도구와 수학을 손에 익힙니다.",
    subjects: [
      {
        no: 1, id: "programming-data", title: "프로그래밍·데이터 for 인공지능",
        oneLiner: "AI와 함께 데이터를 다루는 법 — 요청하고, 읽고, 검증하는 손을 만듭니다.",
        tag: { label: "학습 가능", tone: "info" },
        chips: ["AI 협업", "파이썬", "환경·git", "numpy·pandas", "SQL", "검증·EDA"], status: "available",
        trackId: "programming", progress: 0, progressDetail: "0/60 목차",
        chapters: [
          c("AI 시대의 코딩 방식", "요청·검토·검증의 기준", ["AI 코딩 에이전트는 무엇을 잘하고, 무엇을 사람이 봐야 하나", "좋은 요청의 구조 — 목표, 현재 상태, 제약, 검증 기준", "코드 생성보다 중요한 것 — 읽기, 검토, 테스트, 되묻기", "AI가 자신 있게 틀리는 순간들 — 한계와 실패 사례 읽기", "권한과 보안 — 붙여넣으면 안 되는 정보", "실무 — '이 데이터 코드를 개선해줘' 요청을 좋은 프롬프트로 바꾸기"], { desc: "AI 코딩 에이전트에게 무엇을 맡기고 무엇을 사람이 확인해야 하는지, 일하는 방식의 기준을 세웁니다.", links: "AI 코딩 도구로 데이터 전처리 코드 작성 · 생성된 코드 리뷰와 승인 · LLM에 코드·로그를 붙여넣을 때의 정보 보호 · 반복 작업의 프롬프트 템플릿화", concepts: ["AI 코딩 에이전트", "요청 설계", "맥락(context)", "검증 기준", "코드 리뷰", "환각(hallucination)", "과신", "비밀값", "프롬프트 재작성"], tags: ["AI필수"] }),
          c("파이썬 브리지", "데이터에 필요한 파이썬만", ["변수와 타입 — 숫자, 문자열, 참거짓", "리스트와 딕셔너리 — 데이터를 담는 기본 구조", "반복문과 조건문 — 행을 하나씩 판단하기", "함수와 반환 — 같은 처리를 재사용하기", "컴프리헨션 — 읽을 수 있을 만큼만 익히기", "AI 연결 — AI가 만든 파이썬 코드의 흐름 설명시키고 검증하기"], { desc: "이후 모든 장의 코드를 읽어 낼 수 있을 만큼의 파이썬 기본기를 데이터 작업 맥락에서 익힙니다.", links: "학습 데이터셋 전처리 스크립트 읽기 · LLM API 응답(JSON) 파싱 · 실험 설정을 딕셔너리로 관리 · AI가 만든 파이썬 코드의 흐름 검증", concepts: ["변수", "타입(int, float, str, bool)", "리스트", "딕셔너리", "for 반복문", "if 조건문", "함수와 return", "리스트 컴프리헨션", "코드 흐름 읽기"], tags: ["AI필수"] }),
          c("개발 환경과 버전 관리", "환경·경로·git 안전망", ["가상환경과 패키지 — 왜 환경 오류가 생기는가", "경로와 파일 — 상대경로, 절대경로, 작업 폴더", "git 기초 — 스냅샷·되돌리기·diff, AI가 바꾼 코드의 안전망", "csv, json, parquet — 데이터 파일의 역할 차이", ".env와 비밀값 — API 키를 안전하게 다루기", "실무 — HTTP와 API 응답, 요청 결과의 모양에서 필요한 데이터 구조 읽기"], { desc: "가상환경, 경로, git, 데이터 파일과 비밀값까지 코드가 실제로 돌아가는 바깥 환경을 정리합니다.", links: "실험 환경 재현과 의존성 고정 · AI가 바꾼 코드의 되돌리기 안전망 · 대용량 학습 데이터의 저장 형식 선택 · LLM API 키 관리 · API 응답에서 필요한 필드 뽑기", concepts: ["가상환경(venv)", "패키지와 버전", "상대경로·절대경로", "작업 폴더", "git 커밋·되돌리기", "csv·json·parquet", ".env와 환경변수", "HTTP 요청과 응답", "JSON 응답 구조"], tags: ["AI필수"] }),
          c("에러에서 검증까지", "에러 읽기에서 검증까지", ["에러 메시지의 구조 — 위치, 원인, 호출 흐름", "전체 로그에서 필요한 부분만 골라내기", "'고쳐줘'가 아니라 재현 조건과 기대 동작 말하기", "diff 읽기 — AI가 바꾼 코드에서 확인할 것", "작은 테스트로 검증하기 — assert 한 줄부터", "실무 — 같은 에러가 반복될 때, 질문을 바꾸고 다음 요청의 핵심 정보 고르기"], { desc: "에러 메시지와 로그를 읽고, 재현 조건을 말하고, 작은 테스트로 AI 코드를 확인하는 순서를 익힙니다.", links: "AI가 만든 전처리 코드의 사전 검증 · 학습 스크립트 실패 로그 진단 · AI 수정 제안의 diff 리뷰 · 반복 실패 시 요청 정보 재구성", concepts: ["traceback", "예외 타입", "로그 읽기", "재현 조건", "기대 동작", "diff", "assert", "최소 재현 코드", "질문 다시 쓰기"], tags: ["AI필수"] }),
          c("numpy와 텐서 감각", "shape로 데이터 모양 읽기", ["배열과 dtype — 숫자의 그릇 고르기", "shape와 axis — 배치, 행, 열, 특성 읽기", "인덱싱과 슬라이싱 — 원하는 조각만 꺼내기", "브로드캐스팅 실전 — 규칙은 수학 2장, 여기서는 실수 패턴과 디버깅", "벡터화 — 반복문을 배열 연산으로 바꾸기", "실무 — shape 에러를 보고 수정 방향 판단하기"], { desc: "배열을 직접 만들고 자르고 합치며 모델에 들어가는 데이터 모양을 손으로 다루는 감각을 기릅니다.", links: "모델 입력 배치 만들기 · 이미지·임베딩 배열 전처리 · 학습 코드의 shape 에러 진단 · 반복문 대신 배열 연산으로 전처리 가속", concepts: ["ndarray", "dtype", "shape", "axis", "인덱싱·슬라이싱", "broadcasting", "벡터화", "reshape", "shape 에러"], tags: ["AI필수"] }),
          c("pandas I — 학습 가능한 표 만들기", "어떤 파일이든 DataFrame으로", ["Series와 DataFrame — 한 열과 한 표의 차이", "파일 로딩 — csv, excel, json, parquet", "head, info, describe — 데이터의 첫인상 읽기", "행과 열 고르기 — 필터링과 정렬", "값의 분포와 빈도 확인하기", "AI 연결: AI가 만든 데이터 요약 결과를 사람이 다시 확인하기"], { desc: "표 형태의 데이터를 pandas로 불러오고 첫인상을 읽어 학습에 쓸 수 있는 상태인지 판단합니다.", links: "학습 데이터셋 준비 · 모델 입력 표 만들기 · 데이터 품질 1차 점검 · AI가 만든 요약 코드 검증", concepts: ["Series", "DataFrame", "csv/parquet 로딩", "head/info/describe", "필터링", "정렬", "value_counts", "결측 신호", "요약 검증"], tags: ["AI필수"] }),
          c("pandas II — 정제와 피처 테이블", "정제가 성능의 절반", ["결측치 — 비어 있음의 의미 판단하기", "이상치 — 버릴 값과 남길 값 구분하기", "타입 변환 — 숫자, 범주, 시간 제대로 읽기", "groupby — 집단별 패턴 보기", "merge와 concat — 흩어진 테이블 합치기", "라벨 누수 — 모델이 미래를 훔쳐보는 실수 막기"], { desc: "지저분한 원천 데이터를 정제하고 합쳐서 모델이 학습할 수 있는 피처 테이블로 만듭니다.", links: "피처 테이블 구축 · 학습 데이터 정제 · 집계 피처 생성 · 누수 없는 데이터셋 설계", concepts: ["결측치", "이상치", "dtype 변환", "datetime", "groupby", "집계", "merge", "concat", "라벨 누수"], tags: ["AI필수"] }),
          c("SQL for AI — DB에서 학습 테이블 뽑기", "데이터는 DB에 산다", ["SELECT와 WHERE — 필요한 행과 열 가져오기", "JOIN — 유저, 아이템, 로그 테이블 잇기", "GROUP BY — DB에서 바로 요약하기", "CTE와 서브쿼리 — 복잡한 질의를 단계로 나누기", "시간 윈도우 — 특정 시점 이전 데이터만 쓰기", "실무: AI가 만든 SQL에서 누수와 JOIN 오류 찾기"], { desc: "데이터베이스에 흩어진 테이블을 질의로 이어 붙여 학습용 테이블을 직접 뽑아냅니다.", links: "학습 테이블 추출 · 로그 기반 피처 생성 · AI가 생성한 SQL 리뷰 · 시점 기준 데이터셋 구성", concepts: ["SELECT", "WHERE", "JOIN", "LEFT/INNER 차이", "GROUP BY", "집계 함수", "CTE", "서브쿼리", "시간 윈도우"], tags: ["AI필수"] }),
          c("데이터 검증과 EDA 리포트", "학습 전에 품질을 본다", ["schema 검증 — 컬럼, 타입, 범위 확인", "중복과 결측률 — 학습 전에 보는 품질 신호", "train, valid, test 분리 — 평가를 망치지 않는 순서", "분포와 관계 시각화 — matplotlib 최소 문법으로", "EDA 리포트 — 발견, 의심, 다음 행동 기록하기", "AI 연결: EDA 초안에서 근거가 약한 판단 찾기"], { desc: "학습에 들어가기 전 데이터의 품질을 검증하고, 발견한 것을 판단 가능한 리포트로 남깁니다.", links: "학습 전 데이터 품질 게이트 · 평가 신뢰도 확보 · 실험 리포트 작성 · AI가 쓴 EDA 초안 검증", concepts: ["schema 검증", "중복", "결측률", "train/valid/test 분리", "시간 기반 분리", "matplotlib 기본", "히스토그램", "산점도", "EDA 리포트"], tags: ["AI필수"] }),
          c("통합: AI-assisted 데이터 파이프라인", "수집→정제→검증→피처", ["문제 정의를 데이터 작업으로 바꾸기", "원천 데이터의 모양 파악하기", "정제 과정을 단계로 나누기", "검증 체크리스트 만들기", "피처 테이블이 갖춰야 할 조건 확인하기", "최종 실무: AI가 제안한 데이터 파이프라인을 리뷰하고 개선 방향 정하기"], { desc: "앞선 장의 도구를 하나로 엮어, AI와 함께 만든 데이터 파이프라인을 설계하고 리뷰합니다.", links: "ML 프로젝트 착수 단계 · 학습 데이터 파이프라인 구축 · AI 생성 코드 리뷰 · 팀 데이터 품질 기준 수립", concepts: ["문제 정의", "데이터 작업 분해", "원천 프로파일링", "정제 단계화", "검증 체크리스트", "피처 테이블 요건", "재현성", "파이프라인 리뷰"], tags: ["AI필수"] }),
        ].map((ch, i) => ({ ...ch, slug: PROG_SLUGS[i] })),
      },
      {
        no: 2, id: "math", title: "수학 for 인공지능",
        oneLiner: "GPU 없이 체화하는 AI 수학 — 데이터 표현부터 트랜스포머 수학까지.",
        tag: { label: "학습 가능", tone: "info" },
        chips: ["선형대수", "미분", "확률·통계", "최적화"], status: "available",
        trackId: "math", progress: 9, progressDetail: "6/66 완료",
        chapters: [
          c("데이터의 수학적 표현", "벡터·행렬·텐서로 담는 출발점", ["집합과 데이터 — 수학의 언어로 담기", "스칼라·벡터·행렬·텐서", "shape — 데이터 덩어리의 모양 읽기", "norm과 거리 — 크기와 멀고 가까움", "유사도(similarity) — 두 데이터는 얼마나 닮았나", "AI 연결: 모든 것이 벡터가 된다 — 임베딩의 세계"], { desc: "현실 데이터를 벡터, 행렬, 텐서로 바꾸어 모델 입력으로 다루는 출발점입니다.", links: "텍스트 임베딩 · 이미지/음성 데이터 · 추천 후보 표현 · 그래프 노드 특징 · 상태 표현", concepts: ["집합", "스칼라", "벡터", "행렬", "텐서", "norm", "거리", "similarity", "shape"], tags: T6, done: 6 }),
          c("선형대수 기초와 수치계산", "행렬곱·rank·수치 안정성", ["행렬곱과 전치 — 데이터를 한꺼번에 변환하기", "rank와 역행렬 — 변환을 되돌릴 수 있을까", "broadcasting — 모양이 다른 배열끼리 계산하는 규칙", "부동소수점과 수치 안정성 — 컴퓨터 계산의 함정", "condition number — 계산이 민감해지는 순간", "AI 연결: GPU 위의 텐서 연산 — 딥러닝은 행렬곱 기계"], { desc: "행렬 연산으로 데이터를 변환하고, 실제 계산에서 생기는 수치 문제를 함께 이해합니다.", links: "딥러닝 텐서 연산 · GPU 연산 · 모델 파라미터 계산 · log-sum-exp 안정화", concepts: ["행렬곱", "전치", "rank", "역행렬", "condition number", "broadcasting", "수치 안정성"], tags: T6, studyingIdx: 0 }),
          c("함수와 미분", "연쇄법칙에서 backprop까지", ["모델은 함수다 — 입력에서 출력까지", "미분 — 조금 밀었을 때 얼마나 변할까?", "합성함수와 연쇄법칙 (chain rule)", "편미분과 gradient — 어느 방향으로 움직일까", "Jacobian과 Hessian — 미분을 행렬로 확장하기", "gradient check — 내 미분이 맞는지 검산하기", "AI 연결: backpropagation — 연쇄법칙이 신경망을 가르친다"], { desc: "모델을 함수로 보고, 오차를 줄이기 위한 변화율과 기울기 계산을 배웁니다.", links: "backpropagation · activation · loss · parameter update · gradient check", concepts: ["합성함수", "편미분", "gradient", "Jacobian", "Hessian", "matrix calculus"], tags: T6 }),
          c("최적화", "경사하강법부터 AdamW까지", ["경사하강법 — 기울기를 따라 산 내려가기", "SGD와 mini-batch — 전부 보지 않고도 배우는 법", "Momentum과 Adam/AdamW — 더 빠르고 안정적인 걸음", "learning rate schedule과 gradient clipping", "regularization — 과하게 외우지 않게 브레이크 걸기", "AI 연결: LLM fine-tuning부터 diffusion까지 — 옵티마이저의 실전"], { desc: "손실을 줄이는 방향으로 파라미터를 갱신하며 모델이 학습되는 원리를 다룹니다.", links: "신경망 학습 · LLM fine-tuning · diffusion 학습 · GNN 학습 · policy optimization", concepts: ["SGD", "mini-batch", "Momentum", "Adam/AdamW", "lr schedule", "gradient clipping", "regularization"], tags: T6 }),
          c("확률과 통계", "불확실함을 함수로", ["확률변수와 분포 — 불확실함을 함수로 그리기", "기대값과 분산 — 분포를 요약하는 두 숫자", "조건부확률과 Bayes 정리", "MLE와 MAP — 데이터에 가장 잘 맞는 답 고르기", "sampling — 분포에서 표본 뽑기", "AI 연결: 분류 확률부터 생성 모델까지"], { desc: "불확실한 데이터와 예측 결과를 확률로 표현하고 추론하는 기본 틀을 익힙니다.", links: "분류 · 예측 · 베이지안 추론 · 생성 모델 · 정책의 행동 확률", concepts: ["조건부확률", "Bayes", "확률변수", "분포", "기대값", "분산", "MLE/MAP", "sampling"], tags: T6 }),
          c("정보이론과 손실함수", "entropy에서 RLHF까지", ["entropy — 놀라움을 숫자로 재기", "cross-entropy — 예측과 정답 사이의 벌점", "KL divergence와 mutual information", "softmax와 log-sum-exp — 점수를 확률로 바꾸는 안전한 방법", "calibration — 자신감이 정확한 모델", "AI 연결: 분류 손실에서 distillation·RLHF까지"], { desc: "예측의 불확실성과 오류를 정보량으로 측정해 학습 목표로 연결합니다.", links: "분류 손실 · language modeling loss · distillation · RLHF · diffusion objective", concepts: ["entropy", "cross-entropy", "KL divergence", "mutual information", "calibration", "softmax", "log-sum-exp"], tags: ["AI필수", "NLP/LLM", "CV", "RL"] }),
          c("고급 선형대수와 차원축소", "고유값·SVD·PCA", ["vector space와 basis — 공간을 이루는 축들", "고유값과 고유벡터 (eigenvalue / eigenvector)", "SVD (특이값 분해) — 어떤 행렬이든 세 조각으로", "PCA — 데이터에서 가장 중요한 방향 찾기", "low-rank approximation — 큰 행렬을 작게 요약하기", "AI 연결: 추천시스템·모델 압축·LoRA·그래프 스펙트럼"], { desc: "고차원 데이터를 중요한 축과 낮은 차원의 구조로 요약하는 방법을 배웁니다.", links: "LSA · 추천시스템 · 모델 압축 · feature space 해석 · graph spectral method", concepts: ["vector space", "basis", "eigenvalue/eigenvector", "SVD", "PCA", "low-rank approximation"], tags: ["AI필수", "NLP/LLM", "CV", "추천", "GNN"] }),
          c("트랜스포머 수학", "RNN 병목에서 여러 도메인의 attention 골격까지", ["어텐션의 탄생 — RNN 병목에서 Q·K·V와 위치 정보까지", "multi-head attention — 여러 관점으로 동시에 보기", "마스킹과 자기회귀 — 미래를 가리고 다음 토큰 예측하기", "residual과 layer norm — 깊게 쌓아도 무너지지 않게", "트랜스포머 블록 전체 흐름 — attention·FFN·인코더·디코더", "AI 연결: LLM·ViT·추천·그래프 — 하나의 골격, 여러 분야"], { desc: "RNN의 병목에서 attention의 Q·K·V와 위치 정보를 세우고, mask·residual·FFN을 Transformer block으로 조립한 뒤 LLM·ViT·추천·그래프의 입력 단위와 허용 후보를 비교합니다.", links: "LLM · vision transformer · multimodal AI · sequential recommendation · graph attention", concepts: ["RNN 병목", "Q/K/V", "scaled dot-product attention", "multi-head", "causal mask", "autoregression", "residual", "layer norm", "FFN"], tags: ["NLP/LLM", "CV", "추천", "GNN"] }),
          c("생성형 AI 수학", "VAE·diffusion의 수학", ["분포를 배운다는 것 — 생성 모델의 목표와 latent variable", "VAE와 ELBO — 압축했다 되살리며 분포 배우기", "GAN 개요 — 위조범과 감별사의 게임", "diffusion과 noise schedule — 노이즈를 걷어내며 그리기", "score matching과 SDE/ODE 직관", "AI 연결: 텍스트·이미지·영상·음성 생성의 공통 수학"], { desc: "데이터의 분포를 학습하고 새로운 샘플을 만들어내는 생성 모델의 수학을 봅니다.", links: "텍스트/이미지/영상/음성 생성 · diffusion model · latent representation", concepts: ["latent variable", "VAE", "GAN 개요", "ELBO", "diffusion", "noise schedule", "score matching", "SDE/ODE 직관"], tags: ["NLP/LLM", "CV"] }),
          c("강화학습과 선호 최적화", "MDP에서 DPO까지", ["MDP — 상태·행동·보상으로 세상 모델링하기", "value function과 Bellman equation", "policy gradient — 정책을 직접 미분하기", "Actor-Critic과 PPO", "reward model과 RLHF/DPO — 사람의 선호로 배우기", "AI 연결: 게임 AI에서 LLM alignment까지"], { desc: "상태에서 행동을 선택하고 보상 또는 선호 신호를 통해 정책을 개선하는 수학을 익힙니다.", links: "에이전트 · 로봇 · 게임 AI · LLM alignment · preference optimization", concepts: ["MDP", "value function", "Bellman equation", "policy gradient", "Actor-Critic", "PPO", "reward model", "RLHF/DPO"], tags: ["RL", "NLP/LLM"] }),
          c("일반화와 고차원 데이터", "overfitting과 scaling law", ["overfitting — 외우기와 이해하기의 차이", "bias-variance tradeoff — 단순함과 복잡함 사이", "regularization과 normalization — 일반화를 돕는 장치들", "고차원의 저주와 집중 현상 (curse of dimensionality)", "scaling law 직관 — 데이터와 모델 크기, 성능의 관계", "AI 연결: 평가와 배포 판단 — 언제 모델을 믿을 수 있나"], { desc: "훈련 데이터 밖에서도 잘 작동하는 모델을 만들기 위한 일반화와 과적합 문제를 다룹니다.", links: "모델 평가 · 과적합 방지 · 데이터/모델 크기 선택 · 안정적인 배포 판단", concepts: ["bias-variance", "overfitting", "regularization", "normalization", "concentration", "curse of dimensionality", "scaling law 직관"], tags: T6 }),
        ].map((ch, i) => ({ ...ch, slug: MATH_SLUGS[i] })),
      },
    ],
  },
  {
    key: "core", label: "코어", sub: "CORE", required: true, columns: 2,
    note: "정형 데이터의 머신러닝과 신경망의 기본기를 세웁니다.",
    subjects: [
      {
        no: 3, id: "machine-learning", title: "머신러닝",
        oneLiner: "정형 데이터 실무의 표준 — 문제 설계·데이터 계약에서 부스팅·비지도·책임 있는 운영까지.",
        tag: { label: "학습 가능", tone: "info" },
        chips: ["문제 설계", "데이터 계약", "평가·검증", "선형·트리", "부스팅", "군집·차원축소", "설명가능성"],
        status: "available",
        trackId: "ml", progress: 0, progressDetail: `0/${ML_SUB_COUNT} 목차`,
        chapters: ML_CHAPTERS,
      },
      {
        no: 4, id: "deep-learning", title: "딥러닝",
        oneLiner: "퍼셉트론에서 트랜스포머까지 — 현대 AI의 공용 엔진을 조립합니다.",
        chips: ["MLP", "PyTorch", "CNN·ResNet", "Transformer", "임베딩"], status: "preview",
        chapters: [
          c("퍼셉트론에서 신경망으로 (계보)", "선형의 벽과 층의 발견", ["퍼셉트론 — 뉴런을 수학으로", "XOR 문제 — 직선 하나로 안 되는 것", "층을 쌓다 — 비선형과 표현력", "한계와 계승 — 그래서 MLP로"]),
          c("MLP", "순전파와 역전파를 손으로", ["순전파 — 입력이 출력이 되기까지", "손실 함수 — 얼마나 틀렸나", "역전파 — 틀린 만큼 거꾸로", "활성화 함수 — 꺾어야 배운다", "numpy로 MLP 조립", "실무: 모든 모델의 마지막 층"]),
          c("PyTorch 학습 루프", "학습 코드의 표준 구조", ["텐서와 autograd", "nn.Module — 모델을 부품으로", "Dataset과 DataLoader", "학습 루프 조립 — 순전파→손실→역전파→갱신", "실무: AI가 쓴 학습 코드 검증"]),
          c("학습 안정화", "초기화·배치정규화·드롭아웃", ["가중치 초기화 — 시작점이 운명", "배치 정규화 — 분포를 고르게", "드롭아웃 — 일부러 빼먹으며 배우기", "learning rate와 스케줄", "AI 연결: 과적합 진단 시나리오"]),
          c("CNN과 ResNet", "공간을 읽는 눈, 잔차 연결", ["합성곱 — 필터가 훑으며 특징 찾기", "풀링과 수용영역", "shape 추적 — 층마다 모양 계산", "깊이의 벽 — 그냥 쌓으면 나빠진다", "잔차 연결(ResNet)", "실무: 전이학습 · 백본 선택"]),
          c("RNN·LSTM — 순서의 문제 (계보)", "상태 전달의 발명과 병목", ["순서가 있는 데이터", "상태 전달 — 이전 기억을 다음으로", "LSTM 게이트 — 잊을 것과 남길 것", "한계와 계승 — 그래서 어텐션으로"]),
          c("Transformer", "어텐션 — 현대 AI의 공용 엔진", ["어텐션의 직관 — 어디를 볼지 배우기", "Q·K·V — 질의, 열쇠, 값", "scaled dot-product attention", "multi-head — 여러 관점으로", "positional encoding — 순서 주입", "residual과 layer norm", "실무: GPT 디코더 · 확장 지도(ViT·SASRec)"]),
          c("토크나이저·임베딩", "의미를 공간으로", ["토큰화와 BPE", "임베딩 공간 — 의미가 거리로", "사전학습→파인튜닝", "스케일링 법칙", "실무: RAG·추천·시맨틱 캐시"]),
          c("통합: 미니 언어모델", "토크나이저→임베딩→블록→헤드→샘플링"),
        ],
      },
    ],
  },
  {
    key: "llm-core", label: "LLM·에이전트 코어", sub: "LLM · AGENT CORE", required: true, columns: 1,
    note: "완성된 LLM을 시스템으로 부리는 기술 — 이 커리큘럼의 척추.",
    subjects: [
      {
        no: 5, id: "llm-agent", title: "LLM·에이전트 엔지니어링",
        oneLiner: "프롬프트 → 컨텍스트 → 하네스 → 루프. LLM을 시스템으로 만드는 척추.",
        tag: { label: "trend", tone: "hot" },
        chips: ["컨텍스트 엔지니어링", "RAG", "하네스 설계", "루프 엔지니어링", "LoRA·QLoRA"], status: "preview",
        chapters: [
          c("임베딩과 사전학습의 진화 (계보)", "word2vec에서 챗봇까지", ["word2vec — 단어를 벡터로", "BERT — 양방향 문맥, 생성 불가", "GPT 계열 — 다음 토큰 예측", "인스트럭션 튜닝과 RLHF", "생존 지도: BERT는 리랭커·분류로"]),
          c("LLM 다루기", "샘플링·컨텍스트·구조화 출력", ["모델 계열과 선택 기준", "샘플링 파라미터 — temperature·top-p", "컨텍스트 윈도우", "구조화 출력 — JSON으로 받기", "실무: 비용·로깅 내장 호출 · 모델 티어링"]),
          c("컨텍스트 엔지니어링", "무엇을 보여줄 것인가", ["프롬프트 구조 — 지시·컨텍스트·형식", "few-shot과 CoT", "컨텍스트 소스 — 검색·메모리·도구 출력", "컨텍스트 예산 — 요약·컴팩션", "방어적 설계 — 인젝션 대비", "실무: 버전 관리 · 컨텍스트 조립기"]),
          c("도구 연결 프로토콜", "tool calling·MCP·권한", ["tool calling — 모델이 도구를 고르게", "function schema — 지킬 계약서", "MCP — 현재의 표준 사례", "권한과 보안 모델", "AI 연결: 자연어 → 정형 API 게이트웨이"]),
          c("RAG", "모델 밖 지식을 붙이는 표준", ["왜 RAG인가 — 환각·최신성", "청킹과 인덱싱", "임베딩 검색과 벡터DB", "하이브리드 검색 — BM25+벡터", "리랭킹 — BERT 계보의 부활", "실무: 사내 Q&A · 시맨틱 캐시 · 검색 평가"]),
          c("하네스 설계", "도구·권한·가드레일·상태", ["하네스란 — 모델과 세계의 안전한 접점", "도구 설계 — 쥐여줄 손 고르기", "메모리와 상태", "가드레일 — 실행 전 확인·후 검증", "권한 경계 — 도구별 분리", "실무: 고객지원 에이전트 · 휴먼 체크포인트"]),
          c("루프 엔지니어링", "reason-act에서 검증 루프까지", ["reason-act 루프", "ReAct와 계획", "검증 루프 — 스스로 확인·수정", "멀티에이전트 — 역할을 나눈 루프", "평가 인 더 루프", "실무: 리서치 에이전트 · 실패 모드 설계"]),
          c("오픈 웨이트 LLM·자체 호스팅", "내 모델을 내 서버에서", ["오픈 웨이트 생태계·라이선스", "로컬 추론", "AI 연결: API vs 자체 호스팅 의사결정"]),
          c("LoRA·QLoRA 커스터마이징", "얇게 덧대어 고치기", ["의사결정: 프롬프트 vs RAG vs 파인튜닝", "LoRA — 저랭크 어댑터의 원리", "QLoRA와 양자화", "학습 데이터셋 구축", "실무: 도메인 파인튜닝 파이프라인"]),
          c("LLM 평가", "생성물 품질을 재는 법", ["골든셋 — 평가의 출발점", "LLM-as-judge와 그 한계", "페어와이즈와 Elo", "RAG·에이전트 평가", "AI 연결: 산출물에 평가 파이프라인 부착"]),
          c("통합: 도메인 Q&A 에이전트 서비스", "컨텍스트+하네스+루프+평가를 서비스로"),
        ],
      },
    ],
  },
  {
    key: "branch", label: "전공 브랜치", sub: "BRANCH", required: false, columns: 1,
    note: "관심 분야를 골라 심화합니다 — 순서는 자유.",
    subjects: [
      {
        no: 6, id: "cv-multimodal", title: "컴퓨터비전·멀티모달",
        oneLiner: "이미지를 읽고, 오려내고, 언어와 잇습니다.",
        chips: ["전이학습", "YOLO", "ViT", "SAM", "CLIP", "VLM·VLA"], status: "preview",
        chapters: [
          c("비전 데이터와 증강", "모델보다 데이터가 먼저", ["이미지의 표현 — 픽셀·채널·해상도", "전처리와 정규화", "데이터 증강 — 하나를 열처럼", "AI 연결: 데이터셋 구축 전략"]),
          c("수작업 특징에서 CNN으로 (계보)", "특징을 학습하는 전환", ["SIFT·HOG — 사람이 만든 특징", "한계 — 도메인마다 다시 설계", "계승 — 특징을 학습하는 CNN으로"]),
          c("분류와 전이학습", "사전학습 백본 위에서", ["백본의 계보 — AlexNet→ResNet→ViT", "전이학습 전략 — 얼리고·녹이고·다듬기", "파인튜닝 실전 — 작은 데이터로 큰 성능", "실무: 제조 불량 검사 · 의료·문서 분류"]),
          c("객체 탐지: R-CNN에서 YOLO로", "무엇이 어디에, 실시간으로", ["R-CNN 계열 (계보) — 정확하지만 느림", "IoU와 NMS", "YOLO — 한 번 보고 전부 찾기", "앵커와 그리드", "실무: CCTV 탐지 · 엣지 배포"]),
          c("SAM과 분할", "픽셀 단위로 오려내기", ["분할의 종류 — 시맨틱·인스턴스", "SAM — 프롬프트로 오려내는 파운데이션", "실무: SAM 기반 라벨링 자동화"]),
          c("ViT", "이미지를 토큰으로", ["패치 임베딩 — 이미지를 단어처럼", "CNN vs ViT — 귀납 편향과 데이터 크기", "실무: 백본 결정 구조"]),
          c("CLIP과 멀티모달 임베딩", "이미지와 텍스트가 한 공간에", ["대조학습 — 짝을 가깝게", "제로샷 분류 — 학습 없이 새 클래스", "실무: 이미지 검색 · 제로샷 태깅"]),
          c("VLM·VLA", "보고, 말하고, 움직이다", ["멀티모달 LLM — 이미지가 컨텍스트로", "VLM 활용 — 이미지 Q&A·문서 이해", "VLA — 비전-언어-행동", "실무: 로봇 제어 스택에서 VLA의 위치"]),
          c("통합: 매장 영상 분석 서비스", "탐지+분할+검색+리포트"),
        ],
      },
      {
        no: 7, id: "generative", title: "생성형 모델링",
        oneLiner: "분류가 아니라 창조 — 분포를 배워 새로 뽑습니다.",
        chips: ["VAE", "DDPM", "Latent Diffusion", "ControlNet", "Flow Matching"], status: "preview",
        chapters: [
          c("생성이라는 문제", "경계 긋기 vs 세계 그리기", ["판별과 생성", "latent variable — 보이지 않는 손잡이", "AI 연결: 생성 모델 계보 한눈에"]),
          c("AE에서 VAE로", "잠재공간에 확률을 입히다", ["AE (계보) — 압축은 되지만 생성은 안 됨", "VAE — 잠재공간을 확률로", "잠재공간 보간", "실무: Latent Diffusion의 압축기로 현역"]),
          c("GAN (계보)", "적대가 만든 선명함", ["생성자와 판별자 — 위조범과 감별사", "모드 붕괴와 학습 불안정", "계승 — 안정적인 확산모델로"]),
          c("DDPM", "노이즈를 걷어내며 그리기", ["forward — 이미지를 노이즈로", "reverse — 노이즈에서 이미지로", "샘플링 스텝 — 품질과 속도", "실무: 이미지·오디오·분자 설계"]),
          c("Latent Diffusion", "텍스트에서 이미지로", ["왜 latent에서 — 압축 공간에서 확산", "텍스트 인코더 — 프롬프트가 조건으로", "파이프라인 — 인코더→UNet→VAE", "실무: 생성 서비스 · 파라미터 튜닝"]),
          c("ControlNet과 제어 생성", "정확히 이렇게", ["조건 주입 — 스케치·포즈·깊이", "실무: 스케치→시안 생성"]),
          c("Flow Matching과 최신 동향", "더 적은 스텝, 곧은 경로", ["확산 vs 플로우", "영상 생성 — 시간 축이 추가되면", "AI 연결: 영상 생성 서비스의 구조·비용"]),
          c("생성물 평가와 안전", "내보내도 되는가", ["생성물 평가 — FID·CLIP score·인간 평가", "안전 필터 — 입력·출력 이중 차단", "저작권과 워터마킹", "실무: 이중 필터 생성 서비스"]),
          c("통합: 생성 서비스 전체 흐름", "제어→생성→평가·안전"),
        ],
      },
      {
        no: 8, id: "reinforcement", title: "강화학습",
        oneLiner: "정답 대신 보상으로 배우는 세계 — RLHF까지.",
        chips: ["MDP", "DQN", "PPO", "RLHF", "DPO"], status: "preview",
        chapters: [
          c("MDP와 보상", "행동하고, 받고, 배우고", ["에이전트와 환경", "MDP — 상태·행동·보상", "가치함수와 벨만 방정식", "탐험과 활용", "AI 연결: 그리드월드 손계산"]),
          c("가치 학습: Q-테이블에서 DQN으로", "가치를 표로, 표가 터지면 신경망", ["Q-learning (계보)", "상태 공간 폭발", "DQN — Q함수를 신경망으로", "경험 재생과 타깃 네트워크", "실무: 시뮬레이션 최적화"]),
          c("REINFORCE (계보)", "정책을 직접 미분하다", ["policy gradient", "분산 폭발 — 왜 그대로는 못 쓰나", "계승 — baseline·critic으로"]),
          c("Actor-Critic과 PPO", "실무 RL의 기본기", ["actor-critic — 정책과 가치의 분업", "신뢰영역 — 한 번에 너무 많이 바꾸지 않기", "PPO — 클리핑으로 안전하게", "실무: 로보틱스·제어 · RLHF의 엔진"]),
          c("RLHF", "사람의 선호가 모델을 길들이다", ["선호 데이터 — 더 나은 답", "보상 모델 — 선호를 점수로", "PPO 정렬", "실무: 챗봇 정렬 파이프라인 · 보상 해킹"]),
          c("DPO", "보상 모델 없이 선호를 직접", ["RLHF의 단순화", "DPO 손실 — 선호 쌍에서 바로", "실무: 선호 데이터셋 구축"]),
          c("통합: LLM 후학습 파이프라인", "선호 수집→정렬→평가"),
        ],
      },
      {
        no: 9, id: "recsys-gnn", title: "추천·GNN",
        oneLiner: "클릭과 관계에서 취향을 배웁니다.",
        chips: ["행렬분해", "Two-Tower", "시퀀스 추천", "GNN"], status: "preview",
        chapters: [
          c("추천이라는 문제", "상호작용 데이터의 문법", ["명시적과 암묵적 피드백", "희소성 — 대부분의 칸은 비어있다", "콜드 스타트", "AI 연결: 추천 평가의 함정"]),
          c("이웃 기반 CF (계보)", "나와 비슷한 사람이 산 것", ["유저 기반과 아이템 기반", "한계 — 유저가 늘면 계산 폭발", "계승 — 잠재 요인(MF)으로"]),
          c("행렬분해(MF)", "빈칸을 두 행렬로", ["잠재 요인 — 취향을 숨은 축으로", "행렬분해 학습", "임베딩 내적 — 궁합 점수", "실무: 죽지 않는 베이스라인"]),
          c("NCF — 딥러닝 추천 1세대 (계보)", "내적의 일반화", ["MLP로 상호작용 학습", "한계와 계승 — Two-Tower로"]),
          c("Two-Tower", "수억 개 중에서 수백 개로", ["유저 타워와 아이템 타워", "근사 최근접 검색(ANN)", "실무: 커머스 후보 생성 · 임베딩 검색 삼형제"]),
          c("시퀀스 추천", "방금 본 것이 다음을 말한다", ["세션과 시퀀스", "SASRec — 어텐션으로 다음 아이템", "실무: 세션 기반 실시간 추천"]),
          c("GNN", "관계 그 자체를 배우기", ["그래프 표현 — 노드·엣지·이웃", "메시지 패싱", "GraphSAGE·LightGCN", "실무: 그래프 추천 · 이상 거래 탐지"]),
          c("통합: 실서비스 추천 시스템", "후보 생성→랭킹→재랭킹→피드백"),
        ],
      },
    ],
  },
  {
    key: "production", label: "수렴", sub: "PRODUCTION", required: true, columns: 1,
    note: "만든 모델을 살아있는 서비스로 배포·운영합니다.",
    subjects: [
      {
        no: 10, id: "mlops", title: "배포·운영 (MLOps / LLMOps)",
        oneLiner: "잘 만든 모델과 잘 돌아가는 서비스 사이의 거리를 좁힙니다.",
        chips: ["FastAPI 서빙", "Docker", "실험 관리", "추론 최적화", "관측·모니터링", "가드레일"], status: "preview",
        chapters: [
          c("서빙이라는 문제", "지연·처리량·비용", ["수동 배포에서 컨테이너로 (계보)", "배치와 실시간", "지연·처리량·비용 — 서빙의 세 지표", "AI 연결: 내 브랜치 결과물을 서비스로"]),
          c("Git·CLI와 협업 기본기", "코드가 팀과 서버로", ["CLI 감각", "Git — add→commit→push", "브랜치와 PR", "테스트와 디버깅 감각", "AI 연결: AI가 쓴 코드 리뷰 PR"]),
          c("FastAPI 모델 서빙", "모델을 API로 감싸기", ["추론 API의 구조", "직렬화 — 모델을 파일로", "비동기 처리", "실무: 배치 vs 실시간 의사결정"]),
          c("Docker와 환경 재현", "내 컴퓨터에선 됐는데를 없애기", ["컨테이너 — 환경째로 포장", "이미지 레이어", "실무: 학습≠서빙 문제 해결"]),
          c("실험·모델 계보 관리", "재현성이 절반", ["실험 추적 — MLflow·W&B", "모델 레지스트리", "데이터·모델 버전관리", "워크플로 오케스트레이션", "feature store", "실무: 감사 가능한 ML 조직"]),
          c("추론 최적화", "양자화·ONNX·vLLM", ["양자화 — 정밀도를 팔아 속도를", "ONNX — 프레임워크를 벗어나", "TensorRT — GPU에 딱 맞게", "vLLM — 연속 배칭·KV 캐시", "실무: LLM 서빙 · 엣지 배포 · 벤치마크"]),
          c("관측과 모니터링", "서비스는 조용히 나빠진다", ["로깅과 tracing", "드리프트 — 세상이 변하면 모델은 늙는다", "운영 중 평가", "실무: 로깅→드리프트 알림→재학습 루프"]),
          c("가드레일과 안전", "해서는 안 되는 일을 구조로 막기", ["입출력 필터", "PII 보호", "프롬프트 인젝션 방어", "AI 연결: 필터를 아키텍처 어디에"]),
          c("운영 자동화", "CI/CD·재학습·A/B", ["CI/CD — 코드가 스스로 배포", "재학습 파이프라인", "A/B 테스트"]),
          c("통합: 풀 사이클 (졸업)", "학습→실험추적→서빙→관측→개선"),
        ],
      },
    ],
  },
];

export const ALL_SUBJECTS: CSubject[] = CURRICULUM.flatMap((s) => s.subjects);
