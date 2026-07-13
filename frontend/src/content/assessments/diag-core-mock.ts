/**
 * 진단 mock 뱅크 "diag-core-v1" — F-DIAG-001 (mock 모드 전용).
 *
 * 문항 원문 = Diagnosis.dc.html QUESTIONS(8문항), 오답 해설 문안 =
 * DiagnosisResult.dc.html 리뷰 카드. 정답 = [1:B, 2:C, 3:C, 4:B, 5:D, 6:C, 7:B, 8:B].
 *
 * `DATA_SOURCE=mock`이면 lib/api.ts가 이 뱅크로 세션(리댁션 문항)을 만들고
 * 로컬 결정론 채점(scoreDiagnosis)으로 계약(api-spec §8.3)과 동일 shape의
 * DiagnosisResult를 생성한다 — API 전환 시 shape 무변경.
 * 리댁션 원칙: 세션 문항(toSessionItems)에는 correct·explanation_md가 절대 없다.
 */
import type {
  DiagnosisAnswer,
  DiagnosisAreaScore,
  DiagnosisItem,
  DiagnosisResult,
  DiagnosisReviewItem,
  DiagnosticItemType,
  Difficulty,
} from "@/lib/types";

export const MOCK_DIAG_BANK_SLUG = "diag-core-v1";

/** 6영역 고정 순서 + 한글 라벨 (api-spec §8.3 응답 예시와 동일 — mock의 "서버 제공" 값) */
const AREA_ORDER: { item_type: DiagnosticItemType; label: string }[] = [
  { item_type: "math_model_link", label: "수학-모델 연결" },
  { item_type: "code_reading", label: "코드 읽기" },
  { item_type: "data_eval_judgment", label: "데이터·평가 판단" },
  { item_type: "ai_code_verification", label: "AI 코드 검증" },
  { item_type: "next_prompt_choice", label: "다음 프롬프트 선택" },
  { item_type: "pipeline_judgment", label: "실무 파이프라인 판단" },
];

/**
 * 커리큘럼 순서 최선두 선정용 — curriculum.json(Track→Level→Lesson) 순서의 축약 랭크.
 * 학습 가능한 레슨만(콘텐츠가 시드된 math 레슨 — draft 스텁 ml 레슨은 서버 추천
 * 후보에서 제외되므로 여기에도 없다, api-spec §8.4).
 */
const LESSON_RANK: Record<string, number> = {
  "math.data-representation": 0,
  "math.linear-algebra-numerics": 1,
  "math.optimization": 3,
  "math.information-theory-loss": 5,
  "math.generalization-high-dim": 10,
};

const START_META: Record<string, { title: string; track: string; level: string }> = {
  "math.data-representation": { title: "데이터의 수학적 표현", track: "math", level: "L1" },
  "math.linear-algebra-numerics": { title: "선형대수 기초와 수치계산", track: "math", level: "L1" },
  "math.optimization": { title: "최적화", track: "math", level: "L1" },
  "math.information-theory-loss": { title: "정보이론과 손실함수", track: "math", level: "L1" },
  "math.generalization-high-dim": { title: "일반화와 고차원 데이터", track: "math", level: "L1" },
};

interface MockOption {
  id: string;
  body_md: string;
  /** 이 보기를 골랐을 때의 해설 — 정답이면 "왜 맞나", 오답이면 "왜 아닌지" */
  explanation_md: string;
}

interface MockDiagItem {
  id: string;
  item_key: string;
  item_type: DiagnosticItemType;
  difficulty: Difficulty;
  stem_md: string;
  stimulus: { code: string; language: string; intentional_error?: boolean } | null;
  options: MockOption[];
  correct_option_id: string;
  /** 종합 해설 */
  explanation_md: string;
  /** 뱅크 gap_tag 문안(실뱅크 diag-core-v1.json items[].gap_tag와 동일) — 오답 시 노출 */
  gap_tag: string;
  /**
   * 서버 추천 매핑(_resolve_lesson 결과와 동형) — binds_lesson 우선, 부재 시
   * concept_tags→key_concepts 폴백. 후보는 학습 가능한 레슨만(draft 스텁 ml 레슨
   * 제외 — ml 전용 태그 문항은 null, api-spec §8.4).
   */
  recommended_lesson: { lesson_id: string; title: string } | null;
}

export const MOCK_DIAG_ITEMS: MockDiagItem[] = [
  {
    id: "mock-diag-item-1",
    item_key: "diag-shape-matmul-001",
    item_type: "math_model_link",
    difficulty: "easy",
    stem_md:
      "문장 128개를 512차원 임베딩으로 표현한 행렬 X가 있습니다. 신경망 한 층 Y = X @ W를 지나면(W의 shape은 (512, 256)), Y의 shape은 무엇일까요?",
    stimulus: null,
    options: [
      {
        id: "a",
        body_md: "(512, 256)",
        explanation_md:
          "W의 shape을 그대로 답한 값입니다. 행렬곱의 결과는 앞 행렬의 행 수와 뒤 행렬의 열 수를 가져옵니다 — (128, 512) @ (512, 256)은 (128, 256)입니다.",
      },
      {
        id: "b",
        body_md: "(128, 256)",
        explanation_md:
          "맞습니다. (128, 512) @ (512, 256)에서 안쪽 512가 맞물려 사라지고, 바깥 (128, 256)이 남습니다 — 샘플 수는 유지되고 특징 차원만 바뀝니다.",
      },
      {
        id: "c",
        body_md: "(128, 512)",
        explanation_md:
          "입력 X의 shape 그대로입니다. 행렬곱을 지나면 열 차원이 W의 열 수(256)로 바뀝니다 — 층을 지나며 특징 차원이 변하는 것이 신경망의 기본 동작입니다.",
      },
      {
        id: "d",
        body_md: "(256, 128)",
        explanation_md:
          "결과를 전치한 값입니다. 행렬곱 (128, 512) @ (512, 256)의 결과는 (128, 256)이고, 축 순서(샘플, 특징)는 유지됩니다.",
      },
    ],
    correct_option_id: "b",
    explanation_md:
      "행렬곱 (m, k) @ (k, n)은 안쪽 k가 맞물려 사라지고 (m, n)이 남습니다. 신경망 한 층은 샘플 수(128)를 유지한 채 특징 차원(512→256)만 바꿉니다.",
    gap_tag: "행렬곱 shape",
    recommended_lesson: { lesson_id: "math.linear-algebra-numerics", title: "선형대수 기초와 수치계산" },
  },
  {
    id: "mock-diag-item-2",
    item_key: "diag-softmax-dim-001",
    item_type: "code_reading",
    difficulty: "medium",
    stem_md:
      "분류 모델의 출력 logits shape이 (32, 10)입니다 — 배치 32개, 클래스 10개. 아래 코드의 문제는 무엇일까요?",
    stimulus: { code: "probs = F.softmax(logits, dim=0)", language: "python" },
    options: [
      {
        id: "a",
        body_md: "에러가 난다 — softmax는 2차원 텐서에 쓸 수 없다",
        explanation_md:
          "softmax는 어떤 차원의 텐서에도 적용됩니다 — dim으로 정규화할 축을 고를 뿐입니다. 이 코드는 에러 없이 실행되면서 잘못된 확률을 냅니다.",
      },
      {
        id: "b",
        body_md: "문제 없다 — dim 값은 결과에 영향을 주지 않는다",
        explanation_md:
          "dim=0은 배치 축으로 정규화합니다. 각 샘플의 클래스 확률이 아니라 '샘플들 사이의 비율'이 계산돼, 에러 없이 잘못된 확률이 나옵니다.",
      },
      {
        id: "c",
        body_md:
          "배치 축(dim=0)으로 정규화되어, 각 샘플의 클래스 확률이 아니라 배치 간 비율이 계산된다",
        explanation_md:
          "맞습니다. 클래스 확률을 원하면 클래스 축(dim=1, 또는 dim=-1)으로 정규화해야 합니다 — dim=0은 32개 샘플 사이의 비율을 만듭니다.",
      },
      {
        id: "d",
        body_md: "logits에 음수가 있으면 확률이 음수로 나온다",
        explanation_md:
          "softmax는 지수 함수를 거치므로 입력이 음수여도 출력은 항상 0과 1 사이입니다. 문제는 부호가 아니라 정규화 축(dim)입니다.",
      },
    ],
    correct_option_id: "c",
    explanation_md:
      "softmax의 dim은 '무엇들끼리 합이 1이 되게 할지'를 정합니다. (32, 10)에서 각 샘플의 클래스 확률을 원하면 dim=1이어야 합니다 — dim=0은 에러 없이 잘못된 확률을 내는 조용한 버그입니다.",
    gap_tag: "softmax dim",
    recommended_lesson: { lesson_id: "math.information-theory-loss", title: "정보이론과 손실함수" },
  },
  {
    id: "mock-diag-item-3",
    item_key: "diag-leakage-scaler-001",
    item_type: "ai_code_verification",
    difficulty: "hard",
    stem_md: "GPT가 만든 전처리 코드입니다. 실행은 잘 됩니다 — 어디가 위험할까요?",
    stimulus: {
      code: "scaler = StandardScaler()\nX_scaled = scaler.fit_transform(X)          # 전체 데이터로 fit\nX_train, X_test = train_test_split(X_scaled)",
      language: "python",
    },
    options: [
      {
        id: "a",
        body_md: "StandardScaler 대신 MinMaxScaler를 써야 한다",
        explanation_md:
          "스케일러의 종류는 취향과 데이터 특성의 문제입니다. 위험은 종류가 아니라 순서 — 전체 데이터로 fit해서 테스트 통계가 새어 들어간 것(leakage)입니다.",
      },
      {
        id: "b",
        body_md: "split을 먼저 하면 train과 test의 스케일이 달라지므로 이 순서가 맞다",
        explanation_md:
          "전체 데이터로 fit하면 테스트의 평균·분산이 스케일러에 새어 들어갑니다. 평가 점수가 실제보다 좋게 나오는 조용한 버그입니다 — fit은 train에만, test는 transform만.",
      },
      {
        id: "c",
        body_md:
          "테스트 데이터의 통계가 스케일러에 새어 들어갔다(leakage) — fit은 train에만 해야 한다",
        explanation_md:
          "맞습니다. split을 먼저 하고 스케일러는 train에만 fit, test에는 transform만 적용해야 평가가 '처음 보는 데이터' 조건을 지킵니다.",
      },
      {
        id: "d",
        body_md: "문제 없다 — sklearn 공식 예제와 같은 순서다",
        explanation_md:
          "실행이 되는 것과 평가가 올바른 것은 다릅니다. 전체 데이터로 fit하면 테스트 통계가 새어 들어가(leakage) 점수가 부풀려집니다 — AI가 만든 코드에서 가장 흔한 조용한 버그입니다.",
      },
    ],
    correct_option_id: "c",
    explanation_md:
      "전처리의 fit은 train에만 해야 합니다. 전체 데이터로 fit하면 테스트의 평균·분산이 학습 과정에 새어 들어가(leakage) 평가 점수가 실제보다 좋게 나옵니다 — 에러가 없어서 더 위험합니다.",
    gap_tag: "data leakage",
    recommended_lesson: null, // ml 전용 태그 — ml 레슨은 draft 스텁이라 추천 후보 제외

  },
  {
    id: "mock-diag-item-4",
    item_key: "diag-next-prompt-overfit-001",
    item_type: "next_prompt_choice",
    difficulty: "medium",
    stem_md:
      "train accuracy 98%, validation accuracy 61%. GPT가 작성한 학습 코드는 정상 실행됩니다. 다음에 AI에게 던질 가장 좋은 요청은 무엇일까요?",
    stimulus: null,
    options: [
      {
        id: "a",
        body_md: "“정확도를 더 높이는 코드로 다시 짜줘”",
        explanation_md:
          "원인 진단 없이 목표만 반복하는 요청입니다. train/validation 격차가 신호인데, 이를 무시하면 AI는 과적합을 더 키우는 방향으로도 답할 수 있습니다.",
      },
      {
        id: "b",
        body_md:
          "“train/validation 격차를 기준으로 overfitting·leakage·split·regularization 관점의 점검 체크리스트와 수정 후보를 제시해줘”",
        explanation_md:
          "맞습니다. 관찰된 신호(격차)를 근거로 원인 후보를 좁히는 요청입니다 — AI를 도구로 부리려면 진단 기준을 사람이 제시해야 합니다.",
      },
      {
        id: "c",
        body_md: "“에폭을 2배로 늘린 코드를 줘”",
        explanation_md:
          "train 98%는 이미 충분히 학습됐다는 뜻입니다. 에폭을 늘리면 과적합이 더 심해질 가능성이 높습니다 — 격차의 원인을 먼저 진단해야 합니다.",
      },
      {
        id: "d",
        body_md: "“더 큰 모델로 바꿔줘”",
        explanation_md:
          "표현력 부족은 train 성능이 낮을 때의 처방입니다. train 98% / validation 61%는 과적합 신호이므로, 더 큰 모델은 격차를 오히려 키울 수 있습니다.",
      },
    ],
    correct_option_id: "b",
    explanation_md:
      "train과 validation의 큰 격차는 과적합(또는 leakage·잘못된 split)의 신호입니다. 좋은 다음 요청은 이 신호를 근거로 원인 후보를 점검하게 하는 것 — 목표 반복이 아니라 진단 기준 제시입니다.",
    gap_tag: "overfitting 진단",
    // 태그에 math.overfitting 포함 → key_concepts 폴백으로 학습 가능한 math 레슨 매칭
    recommended_lesson: { lesson_id: "math.generalization-high-dim", title: "일반화와 고차원 데이터" },
  },
  {
    id: "mock-diag-item-5",
    item_key: "diag-imbalanced-acc-001",
    item_type: "data_eval_judgment",
    difficulty: "medium",
    stem_md:
      "전체 거래의 0.5%만 사기인 데이터로 만든 탐지 모델이 accuracy 99.5%를 기록했습니다. 옳은 판단은 무엇일까요?",
    stimulus: null,
    options: [
      {
        id: "a",
        body_md: "99.5%면 충분히 높으니 배포한다",
        explanation_md:
          "사기가 0.5%뿐이면 전부 '정상'이라 답해도 accuracy는 99.5%입니다. 이 모델이 사기를 한 건이라도 잡는지는 혼동행렬과 precision·recall이 말해줍니다.",
      },
      {
        id: "b",
        body_md: "accuracy가 높으므로 recall도 높을 것이다",
        explanation_md:
          "불균형 데이터에서 accuracy와 recall은 따로 움직입니다. 전부 '정상'으로 답하는 모델은 accuracy 99.5%지만 사기 recall은 0%입니다.",
      },
      {
        id: "c",
        body_md: "데이터를 더 모으면 자연히 해결된다",
        explanation_md:
          "데이터를 더 모아도 0.5% 비율이 그대로면 같은 문제가 반복됩니다. 먼저 필요한 것은 지표를 바꿔 실체를 보는 일 — 혼동행렬과 precision·recall입니다.",
      },
      {
        id: "d",
        body_md:
          "전부 '정상'이라고만 답해도 나오는 수치다 — 혼동행렬과 precision·recall을 봐야 한다",
        explanation_md:
          "맞습니다. 불균형 데이터에서 accuracy는 다수 클래스만 맞혀도 높게 나옵니다 — 소수 클래스(사기)를 잡는 능력은 혼동행렬과 precision·recall로 확인해야 합니다.",
      },
    ],
    correct_option_id: "d",
    explanation_md:
      "클래스가 극단적으로 불균형하면 accuracy는 착시를 만듭니다. 전부 다수 클래스로 답해도 99.5%가 나오므로, 혼동행렬과 precision·recall로 소수 클래스 탐지력을 직접 확인해야 합니다.",
    gap_tag: "불균형 지표",
    recommended_lesson: null, // ml 전용 태그 — 추천 후보 제외

  },
  {
    id: "mock-diag-item-6",
    item_key: "diag-cosine-similarity-001",
    item_type: "math_model_link",
    difficulty: "easy",
    stem_md:
      "길이가 매우 다른 두 문서의 임베딩 유사도를 비교하려 합니다. 단순 내적 대신 무엇을 쓰는 것이 적절할까요?",
    stimulus: null,
    options: [
      {
        id: "a",
        body_md: "유클리드 거리 — 항상 내적보다 정확하다",
        explanation_md:
          "유클리드 거리도 벡터의 크기(길이)에 그대로 영향을 받습니다. 긴 문서의 임베딩은 norm이 커지는 경향이 있어, 크기를 지우지 않으면 같은 왜곡이 생깁니다.",
      },
      {
        id: "b",
        body_md: "내적 그대로 — 벡터 길이는 유사도에 영향이 없다",
        explanation_md:
          "내적은 두 벡터의 norm에 비례합니다. 길이가 다른 문서는 임베딩 크기부터 달라, 방향이 같아도 내적 값이 크게 벌어집니다 — 크기를 지워야 공정한 비교입니다.",
      },
      {
        id: "c",
        body_md: "cosine similarity — norm으로 나눠 크기를 지우고 방향만 비교한다",
        explanation_md:
          "맞습니다. cosine similarity는 내적을 두 벡터의 norm으로 나눠 크기 효과를 제거합니다 — 문서 길이와 무관하게 '의미의 방향'만 비교할 수 있습니다.",
      },
      {
        id: "d",
        body_md: "두 벡터의 평균을 구해 비교한다",
        explanation_md:
          "두 벡터의 평균은 '가운데 지점'을 만들 뿐 유사도를 정의하지 않습니다. 비교의 축은 방향 — 내적을 norm으로 나누는 cosine similarity가 그 도구입니다.",
      },
    ],
    correct_option_id: "c",
    explanation_md:
      "내적은 벡터 크기에 비례하므로 길이가 다른 문서 비교를 왜곡합니다. cosine similarity는 내적을 두 norm으로 나눠 크기를 지우고 방향(의미)만 비교합니다.",
    gap_tag: "cosine similarity",
    recommended_lesson: { lesson_id: "math.data-representation", title: "데이터의 수학적 표현" },
  },
  {
    id: "mock-diag-item-7",
    item_key: "diag-eval-mode-001",
    item_type: "ai_code_verification",
    difficulty: "hard",
    stem_md:
      "GPT가 작성한 평가 코드입니다. 실행은 되지만 평가 점수가 돌릴 때마다 조금씩 달라집니다. 원인은 무엇일까요?",
    stimulus: {
      code: "model.train()\nwith torch.no_grad():\n    preds = model(x_test)",
      language: "python",
    },
    options: [
      {
        id: "a",
        body_md: "no_grad 블록 안에서는 가중치가 초기화된다",
        explanation_md:
          "no_grad는 기울기 계산(그래프 기록)만 끕니다 — 가중치는 그대로입니다. 점수가 흔들리는 원인은 train 모드에서 켜져 있는 dropout의 무작위성입니다.",
      },
      {
        id: "b",
        body_md:
          "model.train() 상태라 dropout이 켜진 채 추론된다 — 평가는 model.eval()로 전환해야 한다",
        explanation_md:
          "맞습니다. train 모드의 dropout은 추론 중에도 뉴런을 무작위로 끄므로 돌릴 때마다 출력이 달라집니다 — 평가 전 model.eval() 전환이 규칙입니다.",
      },
      {
        id: "c",
        body_md: "x_test를 GPU로 보내지 않았다",
        explanation_md:
          "model.train() 상태에서는 dropout이 추론 중에도 뉴런을 무작위로 끕니다. 그래서 돌릴 때마다 점수가 달라집니다 — 평가 전 model.eval() 전환이 규칙입니다.",
      },
      {
        id: "d",
        body_md: "시드만 고정하면 train 모드여도 무방하다",
        explanation_md:
          "시드를 고정하면 '같은 잘못된 점수'가 재현될 뿐입니다. train 모드의 dropout은 여전히 켜져 있어 평가 자체가 왜곡됩니다 — model.eval()이 올바른 처방입니다.",
      },
    ],
    correct_option_id: "b",
    explanation_md:
      "dropout·batch norm 같은 층은 train/eval 모드에서 동작이 다릅니다. 평가 전에 model.eval()로 전환하지 않으면 dropout의 무작위성이 추론에 섞여 점수가 매번 달라집니다.",
    gap_tag: "model.eval()",
    recommended_lesson: null, // ml 전용 태그 — 추천 후보 제외

  },
  {
    id: "mock-diag-item-8",
    item_key: "diag-drift-first-001",
    item_type: "pipeline_judgment",
    difficulty: "medium",
    stem_md:
      "배포한 추천 모델의 클릭률이 3개월에 걸쳐 서서히 떨어지고 있습니다. 재학습을 돌리기 전에 먼저 할 일은 무엇일까요?",
    stimulus: null,
    options: [
      {
        id: "a",
        body_md: "즉시 전체 재학습을 돌린다",
        explanation_md:
          "원인을 모른 채 재학습하면 비용만 쓰고 같은 문제가 재발할 수 있습니다. 입력 분포가 변했는지(드리프트) 로그로 먼저 확인하는 것이 순서입니다.",
      },
      {
        id: "b",
        body_md: "입력 데이터 분포가 학습 시점과 달라졌는지(드리프트) 로그로 확인한다",
        explanation_md:
          "맞습니다. 서서히 떨어지는 성능은 데이터 드리프트의 전형적 신호입니다 — 원인을 확인해야 재학습 주기·피처 수정 같은 올바른 처방을 고를 수 있습니다.",
      },
      {
        id: "c",
        body_md: "더 큰 모델로 교체한다",
        explanation_md:
          "모델 용량은 배포 시점에 이미 검증된 값입니다. 시간이 지나며 성능이 떨어지는 것은 모델이 아니라 데이터가 변했다는 신호일 가능성이 높습니다 — 드리프트 확인이 먼저입니다.",
      },
      {
        id: "d",
        body_md: "추론 서버의 GPU를 증설한다",
        explanation_md:
          "GPU 증설은 지연·처리량 문제의 처방입니다. 클릭률 하락은 예측 품질의 문제 — 입력 분포 변화(드리프트)를 로그로 확인하는 것이 첫 조치입니다.",
      },
    ],
    correct_option_id: "b",
    explanation_md:
      "배포 후 성능이 서서히 떨어지면 먼저 의심할 것은 데이터 드리프트입니다. 재학습은 처방이지 진단이 아닙니다 — 입력 분포가 학습 시점과 달라졌는지 로그로 확인한 뒤 처방을 고릅니다.",
    gap_tag: "드리프트 모니터링",
    recommended_lesson: null, // ml 전용 태그·배포 과목 미저작 — 결과 페이지는 /curriculum 폴백
  },
];

/** 세션 시작 응답 문항(리댁션) — correct·explanation_md 절대 미포함 */
export function toSessionItems(): DiagnosisItem[] {
  return MOCK_DIAG_ITEMS.map((it) => ({
    id: it.id,
    item_key: it.item_key,
    item_type: it.item_type,
    difficulty: it.difficulty,
    stem_md: it.stem_md,
    stimulus: it.stimulus,
    options: it.options.map((o) => ({ id: o.id, body_md: o.body_md })),
  }));
}

/**
 * 로컬 결정론 채점 — api-spec §8.4와 동일 규칙.
 * readiness = round(100*정답/전체) 균등 가중, areas 6영역 고정,
 * recommended_start = 오답 추천 레슨(학습 가능한 레슨만 — draft 스텁 제외) 중
 * 커리큘럼 순서 최선두(후보 없으면 null).
 * 문항 누락/미존재 item_id/option_id는 Error("ANSWERS_INVALID") — 호출측(api.ts)에서 매핑.
 */
export function scoreDiagnosis(answers: DiagnosisAnswer[]): DiagnosisResult {
  const byItem = new Map(answers.map((a) => [a.item_id, a.option_id]));
  if (byItem.size !== MOCK_DIAG_ITEMS.length) throw new Error("ANSWERS_INVALID");

  const review: DiagnosisReviewItem[] = MOCK_DIAG_ITEMS.map((it) => {
    const chosenId = byItem.get(it.id);
    const chosen = it.options.find((o) => o.id === chosenId);
    if (!chosen) throw new Error("ANSWERS_INVALID");
    const correctOpt = it.options.find((o) => o.id === it.correct_option_id)!;
    const correct = chosen.id === it.correct_option_id;
    return {
      item_id: it.id,
      item_type: it.item_type,
      stem_md: it.stem_md,
      correct,
      chosen_option: {
        id: chosen.id,
        body_md: chosen.body_md,
        explanation_md: chosen.explanation_md,
      },
      correct_option: { id: correctOpt.id, body_md: correctOpt.body_md },
      explanation_md: it.explanation_md,
      gap_tag: correct ? null : it.gap_tag, // 뱅크 gap_tag 문안(정답이면 null)
      // 서버와 동일 — 정답 여부와 무관하게 추천 매핑 제공(학습 가능 레슨 필터 반영값)
      recommended_lesson: it.recommended_lesson,
    };
  });

  const correctCount = review.filter((r) => r.correct).length;

  const areas: DiagnosisAreaScore[] = AREA_ORDER.map(({ item_type, label }) => {
    const rows = review.filter((r) => r.item_type === item_type);
    const total = rows.length;
    const correct = rows.filter((r) => r.correct).length;
    return {
      item_type,
      label,
      correct,
      total,
      pct: total === 0 ? 0 : Math.round((100 * correct) / total),
    };
  });

  // 오답 binds_lesson 중 커리큘럼 순서 최선두
  let startId: string | null = null;
  for (const r of review) {
    if (r.correct || !r.recommended_lesson) continue;
    const id = r.recommended_lesson.lesson_id;
    if (startId === null || (LESSON_RANK[id] ?? 99) < (LESSON_RANK[startId] ?? 99)) {
      startId = id;
    }
  }
  const recommended_start =
    startId && START_META[startId]
      ? { lesson_id: startId, ...START_META[startId] }
      : null;

  return {
    readiness_pct: Math.round((100 * correctCount) / MOCK_DIAG_ITEMS.length),
    areas,
    review,
    recommended_start,
    claimed: false,
    completed_at: new Date().toISOString(),
  };
}
