/**
 * ML 트랙 정적 미리보기 데이터 — 시안 "SectionML.dc.html"의 TOC/SECS 이식.
 * 챕터 5(XGBoost·LightGBM) 중 5.3·5.4만 공개하는 검수 전 미리보기.
 *
 * 시안과의 의도적 차이(전략 v1.1 — 이중 깊이 폐지, 2026-07-12):
 * 개념 블록의 easy/master 이중 텍스트를 단일 `body` 서술로 통합했다.
 * easy 텍스트를 기본으로 하고 master에만 있던 실무 필수 정보(Ω(f) 구성,
 * GOSS/EFB, num_leaves ≈ 2^d 등)를 자연스럽게 이어 붙였다(~습니다체).
 * 수식 카드도 상시 노출(기존 master 전용 조건 제거).
 */

export type MLSectionId = "5-3" | "5-4";

export interface MLTocSub {
  title: string;
  /** 미리보기로 열람 가능한 목차만 id 보유(클릭 가능) */
  id?: MLSectionId;
}
export interface MLTocChapter {
  title: string;
  subs?: MLTocSub[];
}

export interface MLConceptBlock {
  h: string;
  /** 단일 본문(easy/master 통합 저작) */
  body: string;
  /** "함께 보기" 콜아웃 */
  note?: string;
}

export interface MLFormula {
  main: string;
  sub: string;
  rows: { name: string; desc: string }[];
}

export interface MLParamRow {
  name: string;
  desc: string;
}

export type MLCell =
  | { kind: "md"; paras: string[] }
  | { kind: "code"; n: number; cap: string; code: string; out?: string };

export interface MLQuizChip {
  label: string;
  ok?: boolean;
  why: string;
}
export interface MLQuiz {
  intro: string;
  before: string;
  after: string;
  chips: MLQuizChip[];
}

export interface MLPreviewSection {
  crumb: string;
  pos: string;
  title: string;
  oneLiner: string;
  /** 프레임워크 칩(sklearn/XGBoost/LightGBM) 중 활성 인덱스 */
  fwActive: number;
  blocks: MLConceptBlock[];
  formula: MLFormula | null;
  params: MLParamRow[];
  summary: string;
  cells: MLCell[];
  quiz: MLQuiz;
}

/** 좌측 코스 패널 챕터 트리 — 챕터 5만 펼침 가능(subs 보유) */
export const ML_PREVIEW_TOC: MLTocChapter[] = [
  { title: "1. 학습이라는 문제" },
  { title: "2. 선형·로지스틱 회귀" },
  { title: "3. 단일 모델의 시대 (계보)" },
  { title: "4. 랜덤포레스트" },
  {
    title: "5. XGBoost·LightGBM",
    subs: [
      { title: "부스팅 — 앞 모델의 오차를 보정" },
      { title: "그래디언트 부스팅" },
      { title: "XGBoost의 정규화 — 과적합 제어", id: "5-3" },
      { title: "LightGBM — 더 빠르게, 더 크게", id: "5-4" },
      { title: "조기 종료와 튜닝" },
      { title: "실무: 이탈 예측·신용 스코어링·수요 예측" },
    ],
  },
  { title: "6. 비지도: k-means·PCA·UMAP" },
  { title: "7. 평가와 검증" },
  { title: "8. sklearn 파이프라인·특성공학" },
  { title: "9. 통합: 정형 ML 엔드투엔드" },
];

/** TOC에서 subs를 가진(펼침 가능한) 챕터 인덱스 — 챕터 5 */
export const ML_PREVIEW_OPEN_CHAPTER = 4;

export const ML_PREVIEW_ORDER: MLSectionId[] = ["5-3", "5-4"];

/** 미리보기 범위 밖 이전/다음 목차(준비 중) 라벨 */
export const ML_PREVIEW_PREV_FALLBACK = "5.2 그래디언트 부스팅";
export const ML_PREVIEW_NEXT_FALLBACK = "5.5 조기 종료와 튜닝";

export const ML_PREVIEW_SECTIONS: Record<MLSectionId, MLPreviewSection> = {
  "5-3": {
    crumb: "목차 3",
    pos: "목차 3 / 6",
    fwActive: 1,
    title: "XGBoost의 정규화 — 과적합 제어",
    oneLiner:
      "부스팅이 훈련 데이터를 암기하지 않도록, 목적함수에 벌점을 넣어 브레이크를 겁니다. 목표 — 규제 전후의 train/valid 격차를 코드로 직접 확인하기.",
    blocks: [
      {
        h: "1. 부스팅은 과적합으로 달려간다",
        body: "부스팅은 앞 모델이 틀린 부분을 다음 나무가 계속 보정하는 방식입니다. 그래서 놔두면 훈련 데이터의 노이즈까지 외워버립니다 — 족보를 통째로 암기한 학생처럼, 새 문제(검증 데이터)에서 무너집니다. 라운드가 늘수록 훈련 오차는 계속 줄지만 일반화 오차는 U자 곡선을 그리며 다시 나빠지기 때문에, XGBoost는 학습을 늦추는 장치(규제·서브샘플링·조기 종료)를 목적함수 수준에서 내장했습니다.",
      },
      {
        h: "2. 목적함수에 벌점을 더한다",
        body: "XGBoost는 '얼마나 틀렸나(손실)'에 '나무가 얼마나 복잡한가(벌점)'를 더해 최소화합니다. 벌점 항은 Ω(f) = γT + ½λ‖w‖² 로 구성됩니다 — T는 리프 개수로 γ가 분기 자체에 과금하고, w는 리프 출력값으로 λ가 L2로 눌러 예측을 보수적으로 유지합니다. 분기 이득이 벌점 γ보다 작으면 그 분기는 채택되지 않으므로, 이득이 벌점보다 클 때만 가지를 치는 사전 가지치기가 됩니다.",
        note: "우측 셀 2에서 규제를 껐다 켜며 train/valid AUC 격차가 좁혀지는 것을 확인해 보세요.",
      },
      {
        h: "3. 무엇을 조이면 되나",
        body: "실전에서는 나무를 얕게(max_depth), 잎에 최소 데이터를(min_child_weight), 데이터·피처를 일부만 뽑아(subsample·colsample) 학습을 느리고 신중하게 만듭니다. 규제는 세 층위로 정리됩니다 — ① 구조 규제: max_depth·gamma·min_child_weight, ② 가중치 규제: reg_lambda(L2)·reg_alpha(L1), ③ 확률적 규제: subsample·colsample_bytree. 실무 기본기는 learning_rate를 낮추고 n_estimators를 늘린 뒤 조기 종료를 거는 조합입니다.",
      },
    ],
    formula: {
      main: "Obj = Σᵢ l(yᵢ, ŷᵢ) + Σₖ [ γT + ½λ‖w‖² ]",
      sub: "쉽게 말하면 — 틀린 만큼 + 복잡한 만큼, 둘 다 벌점",
      rows: [
        { name: "l(yᵢ, ŷᵢ)", desc: "손실 — 예측이 얼마나 틀렸나" },
        { name: "γT", desc: "리프 개수 벌점 — 분기 자체에 과금 (사전 가지치기)" },
        { name: "½λ‖w‖²", desc: "리프 출력값의 L2 — 예측을 보수적으로" },
      ],
    },
    params: [
      { name: "max_depth", desc: "나무 깊이 제한 — 가장 직관적인 브레이크 (3~6부터)" },
      { name: "gamma", desc: "분기 최소 이득 — 이득이 이보다 작으면 가지를 안 침" },
      { name: "min_child_weight", desc: "잎이 가져야 할 최소 데이터 양 — 노이즈 잎 방지" },
      { name: "reg_lambda / reg_alpha", desc: "리프 가중치의 L2 / L1 규제" },
      { name: "subsample · colsample_bytree", desc: "행·열 일부만 샘플링 — 나무마다 다른 시야" },
      { name: "learning_rate", desc: "한 걸음 크기 — 낮출수록 신중, 나무 수는 늘려야" },
    ],
    summary:
      "XGBoost의 규제는 후처리가 아니라 목적함수에 내장된 브레이크다 — γ는 분기에, λ는 잎 값에 과금해 '외우는 학습'을 막는다.",
    cells: [
      {
        kind: "md",
        paras: [
          "이 노트북에서는 고객 이탈 데이터(합성, 8,000행)를 만들어 규제 없는 XGBoost와 규제를 건 XGBoost의 train/valid 격차를 비교합니다.",
          "셀은 위에서 아래로 실행한다고 가정합니다. 다 읽었다면 아래 문제 풀기로 이해를 확인하세요.",
        ],
      },
      {
        kind: "code",
        n: 1,
        cap: "이탈 데이터를 만들고 train/valid로 나눕니다.",
        code: "import xgboost as xgb\nfrom sklearn.datasets import make_classification\nfrom sklearn.model_selection import train_test_split\n\nX, y = make_classification(n_samples=8000, n_features=20,\n                           n_informative=6, weights=[0.8],\n                           flip_y=0.06, random_state=42)\nX_tr, X_va, y_tr, y_va = train_test_split(\n    X, y, test_size=0.25, stratify=y, random_state=42)\nX_tr.shape, X_va.shape",
        out: "((6000, 20), (2000, 20))",
      },
      {
        kind: "code",
        n: 2,
        cap: "규제를 끈 모델 vs 켠 모델 — train/valid AUC 격차 비교.",
        code: "from sklearn.metrics import roc_auc_score\n\ndef auc_gap(model):\n    model.fit(X_tr, y_tr)\n    tr = roc_auc_score(y_tr, model.predict_proba(X_tr)[:, 1])\n    va = roc_auc_score(y_va, model.predict_proba(X_va)[:, 1])\n    return round(tr, 3), round(va, 3), round(tr - va, 3)\n\nloose = xgb.XGBClassifier(max_depth=10, n_estimators=400,\n                          learning_rate=0.3)\ntight = xgb.XGBClassifier(max_depth=4, n_estimators=400,\n                          learning_rate=0.1, gamma=1.0,\n                          reg_lambda=5.0, subsample=0.8,\n                          colsample_bytree=0.8)\nprint('규제 OFF  train/valid/gap:', auc_gap(loose))\nprint('규제 ON   train/valid/gap:', auc_gap(tight))",
        out: "규제 OFF  train/valid/gap: (1.0, 0.871, 0.129)\n규제 ON   train/valid/gap: (0.941, 0.902, 0.039)",
      },
      {
        kind: "code",
        n: 3,
        cap: "gamma를 키우면 분기가 줄어듭니다 — 나무가 실제로 단순해지는지 확인.",
        code: "for g in [0, 1, 5, 10]:\n    m = xgb.XGBClassifier(max_depth=6, gamma=g,\n                          n_estimators=100).fit(X_tr, y_tr)\n    leaves = sum(t.count('leaf') for t in\n                 m.get_booster().get_dump())\n    va = roc_auc_score(y_va, m.predict_proba(X_va)[:, 1])\n    print(f'gamma={g:>2}  잎 개수={leaves:>5}  valid AUC={va:.3f}')",
        out: "gamma= 0  잎 개수= 6104  valid AUC=0.883\ngamma= 1  잎 개수= 2311  valid AUC=0.897\ngamma= 5  잎 개수=  704  valid AUC=0.901\ngamma=10  잎 개수=  312  valid AUC=0.894",
      },
    ],
    quiz: {
      intro:
        "고객 이탈 모델이 train AUC 0.99 / valid AUC 0.85로 과적합입니다. 리프 출력값을 L2로 눌러 예측을 보수적으로 만들려면 빈칸에 무엇이 들어가야 할까요?",
      before: "xgb.XGBClassifier(max_depth=4, ",
      after: "=5.0, subsample=0.8)",
      chips: [
        {
          label: "reg_lambda",
          ok: true,
          why: "reg_lambda가 리프 가중치의 L2 규제(수식의 λ)입니다. train/valid 격차를 좁히는 방향의 손잡이입니다.",
        },
        {
          label: "gamma",
          why: "gamma는 분기 이득에 과금하는 구조 규제입니다 — 리프 '출력값'을 누르는 것은 λ(reg_lambda)입니다.",
        },
        {
          label: "n_estimators",
          why: "나무 개수는 규제가 아니라 용량을 키우는 쪽입니다 — 지금 상황에서는 과적합을 더 키울 수 있습니다.",
        },
      ],
    },
  },
  "5-4": {
    crumb: "목차 4",
    pos: "목차 4 / 6",
    fwActive: 2,
    title: "LightGBM — 더 빠르게, 더 크게",
    oneLiner:
      "같은 부스팅을 수백만 행에서도 돌게 만든 설계 — 히스토그램 분기와 leaf-wise 성장을 이해하고 num_leaves를 조율합니다.",
    blocks: [
      {
        h: "1. 히스토그램 — 연속값을 구간으로",
        body: "분기 지점을 찾을 때 모든 값을 일일이 훑는 대신, 값을 255개 구간(bin)으로 묶어 구간 단위로만 살핍니다. 피처를 사전에 max_bin개 히스토그램으로 이산화해 분기 탐색 비용을 데이터 개수 단위에서 구간 개수 단위로 줄이는 것입니다. 여기에 부모 히스토그램에서 형제 노드를 빼서 얻는 histogram subtraction까지 더해져, 정확도는 거의 그대로 두고 속도와 메모리를 크게 절약합니다.",
      },
      {
        h: "2. leaf-wise — 이득이 큰 잎부터",
        body: "XGBoost가 층을 맞춰 고르게 자라는 나무라면(level-wise), LightGBM은 지금 가장 이득이 큰 가지 하나를 골라 끝까지 키웁니다(leaf-wise). 같은 잎 개수로 더 많이 배워 수렴이 빠르지만, 트리가 비대칭으로 깊게 파고드는 만큼 과적합 위험도 커지므로 num_leaves·max_depth·min_data_in_leaf로 반드시 제어합니다. 여기에 GOSS(기울기가 큰 샘플 위주 샘플링)와 EFB(상호 배타적인 희소 피처 묶기)가 대용량 최적화를 완성합니다.",
        note: "우측 셀 1에서 같은 데이터로 XGBoost와 학습 시간을 직접 비교합니다.",
      },
      {
        h: "3. num_leaves가 핵심 손잡이",
        body: "잎 개수(num_leaves)가 모델의 용량입니다. 크면 똑똑해지지만 외우기 시작합니다 — level-wise 깊이 d와 등가인 용량이 num_leaves ≈ 2^d이므로, num_leaves는 2^max_depth보다 작게 잡는 것이 안전선입니다. 보통 31에서 시작해 검증 점수를 보며 조금씩 올리고, 데이터가 작을수록 min_data_in_leaf(기본 20)를 크게 잡아 잎마다 충분한 통계를 확보해 주세요.",
      },
    ],
    formula: null,
    params: [
      { name: "num_leaves", desc: "모델 용량의 핵심 — 31부터, 2^max_depth 미만으로" },
      { name: "min_data_in_leaf", desc: "잎당 최소 샘플 — leaf-wise 과적합의 1차 브레이크" },
      { name: "max_depth", desc: "leaf-wise 폭주를 막는 안전벨트" },
      { name: "feature_fraction · bagging_fraction", desc: "열·행 샘플링 — XGBoost의 colsample·subsample 대응" },
      { name: "learning_rate + n_estimators", desc: "낮추고 늘리기 — 조기 종료와 세트로" },
    ],
    summary:
      "LightGBM = 히스토그램(빠르게) + leaf-wise(똑똑하게). 속도의 대가는 과적합 성향 — num_leaves와 min_data_in_leaf로 반드시 고삐를 잡는다.",
    cells: [
      {
        kind: "md",
        paras: [
          "같은 이탈 데이터(8,000행)를 두 라이브러리로 학습해 속도와 성능을 비교하고, num_leaves가 과적합을 어떻게 움직이는지 확인합니다.",
        ],
      },
      {
        kind: "code",
        n: 1,
        cap: "같은 데이터, 같은 나무 수 — 학습 시간과 valid AUC 비교.",
        code: "import time, lightgbm as lgb, xgboost as xgb\nfrom sklearn.metrics import roc_auc_score\n\ndef bench(model, name):\n    t0 = time.time()\n    model.fit(X_tr, y_tr)\n    va = roc_auc_score(y_va, model.predict_proba(X_va)[:, 1])\n    print(f'{name:<9} {time.time()-t0:5.2f}s  valid AUC={va:.3f}')\n\nbench(xgb.XGBClassifier(n_estimators=300, max_depth=6), 'XGBoost')\nbench(lgb.LGBMClassifier(n_estimators=300, num_leaves=31), 'LightGBM')",
        out: "XGBoost    3.41s  valid AUC=0.897\nLightGBM   0.62s  valid AUC=0.899",
      },
      {
        kind: "code",
        n: 2,
        cap: "num_leaves 스윕 — 용량이 커지며 train은 오르고 valid는 꺾입니다.",
        code: "for nl in [15, 31, 63, 255]:\n    m = lgb.LGBMClassifier(n_estimators=300, num_leaves=nl,\n                           min_data_in_leaf=20).fit(X_tr, y_tr)\n    tr = roc_auc_score(y_tr, m.predict_proba(X_tr)[:, 1])\n    va = roc_auc_score(y_va, m.predict_proba(X_va)[:, 1])\n    print(f'num_leaves={nl:>3}  train={tr:.3f}  valid={va:.3f}')",
        out: "num_leaves= 15  train=0.934  valid=0.896\nnum_leaves= 31  train=0.951  valid=0.899\nnum_leaves= 63  train=0.972  valid=0.897\nnum_leaves=255  train=0.998  valid=0.884",
      },
    ],
    quiz: {
      intro:
        "행 50만 개 데이터에서 valid AUC가 train보다 크게 낮습니다(leaf-wise 과적합 의심). 잎 하나가 너무 적은 샘플로 만들어지지 않도록 막는 파라미터는 무엇일까요?",
      before: "lgb.LGBMClassifier(num_leaves=63, ",
      after: "=200)",
      chips: [
        {
          label: "min_data_in_leaf",
          ok: true,
          why: "잎당 최소 샘플 수를 강제해 노이즈 잎을 막습니다 — leaf-wise 과적합의 1차 브레이크입니다.",
        },
        {
          label: "max_bin",
          why: "max_bin은 히스토그램 구간 수 — 속도·정밀도의 손잡이지, 잎당 샘플 수를 제어하지 않습니다.",
        },
        {
          label: "n_jobs",
          why: "n_jobs는 병렬 스레드 수 — 학습 결과가 아니라 속도에만 영향합니다.",
        },
      ],
    },
  },
};
