/**
 * 공통 파라미터 사전 — 여러 함수에서 반복 등장하는 키워드 인자의 일반 의미.
 * 함수별 의미(엔트리의 parameters)가 있으면 팝오버에서 함께 표시된다.
 * 저작 규칙은 numpy.ts 상단 주석 참조.
 */

import type { ParameterEntry } from "../types";

export const PARAM_ENTRIES: ParameterEntry[] = [
  {
    key: "axis",
    displayName: "axis",
    summary: "연산을 어느 축(방향)을 따라 할지 정하는 번호입니다.",
    commonMeaning:
      "행렬에서 axis=0은 세로(행 방향으로 내려가며), axis=1은 가로(열 방향으로 가로지르며) 계산한다는 뜻입니다. 생략하면 전체를 한꺼번에 계산합니다.",
    examples: ["M.sum(axis=0)   # 열마다 합", "np.linalg.norm(items - q, axis=1)   # 행마다 거리"],
    caution: "axis는 '남기는 축'이 아니라 '접는(계산해 없애는) 축'입니다 — 헷갈리기 쉽습니다.",
  },
  {
    key: "ord",
    displayName: "ord",
    summary: "norm을 잴 때 어떤 자(방식)를 쓸지 고르는 값입니다.",
    commonMeaning:
      "order(차수)의 약자로, ord=2는 직선 거리(L2), ord=1은 절댓값 합(L1)입니다. numpy·scipy·PyTorch에서 거의 같은 관용으로 쓰입니다.",
    examples: ["np.linalg.norm(v, ord=2)   # L2", "np.linalg.norm(v, ord=1)   # L1"],
  },
  {
    key: "dim",
    displayName: "dim",
    summary: "파이토치에서 연산 방향(축)을 정하는 번호입니다.",
    commonMeaning:
      "NumPy의 axis와 같은 역할로, dim=0은 세로, dim=1은 가로 방향 계산을 뜻합니다. 파이토치 함수들이 axis 대신 dim이라는 이름을 씁니다.",
    examples: ["x.sum(dim=0)   # 세로로 합", "torch.softmax(x, dim=1)   # 행마다 확률화"],
    caution: "NumPy는 axis, 파이토치는 dim으로 이름만 다릅니다.",
  },
  {
    key: "dtype",
    displayName: "dtype",
    summary: "배열·텐서 원소의 자료형(정수·실수 등)을 정합니다.",
    commonMeaning:
      "data type(자료형)의 약자로, int32(정수)·float32(실수) 등을 지정합니다. 딥러닝에서는 보통 float32를 씁니다.",
    examples: ["np.array([1, 2], dtype=float)", "torch.tensor([1, 2], dtype=torch.float32)"],
    caution: "정수형끼리 나누면 소수점이 사라질 수 있어 float32를 자주 씁니다.",
  },
  {
    key: "shape",
    displayName: "shape",
    summary: "배열·텐서의 모양(각 축의 칸 수)을 정합니다.",
    commonMeaning:
      "만들 배열이 몇 행 몇 열인지 등을 튜플로 나타냅니다 — (3, 4)는 3행 4열입니다.",
    examples: ["np.zeros(shape=(2, 3))", "x.reshape(4, -1)"],
    caution: "한 축에 -1을 쓰면 나머지 칸 수를 보고 자동으로 계산해 줍니다.",
  },
  {
    key: "size",
    displayName: "size",
    summary: "만들 개수나 전체 원소 수를 뜻하는 값입니다.",
    commonMeaning:
      "함수에 따라 뜻이 조금 다릅니다 — 난수 함수에서는 '만들 개수', 배열에서는 '전체 원소 수'를 가리킵니다.",
    examples: ["np.random.rand(5)   # 난수 5개", "a.size   # 전체 원소 개수"],
    caution: "파이토치의 t.size()는 개수가 아니라 모양(shape)을 돌려줘 뜻이 다릅니다.",
  },
  {
    key: "keepdims",
    displayName: "keepdims",
    summary: "합·평균 뒤에도 원래 차원 수를 유지할지 정합니다.",
    commonMeaning:
      "True로 두면 계산해 없앤 축을 크기 1로 남겨 차원 수를 유지합니다 — 브로드캐스팅(모양 자동 맞춤)에 편리합니다.",
    examples: ["M.sum(axis=1, keepdims=True)   # (3, 1) 모양 유지"],
    caution: "기본값 False면 계산한 축이 사라져 차원이 하나 줄어듭니다.",
  },
  {
    key: "lr",
    displayName: "lr",
    summary: "학습에서 한 걸음에 얼마나 크게 이동할지 정하는 값입니다.",
    commonMeaning:
      "learning rate(학습률)의 약자로, 파라미터를 얼마씩 조정할지 정하는 보폭입니다. 너무 크면 발산, 너무 작으면 학습이 느립니다.",
    examples: ["optim.SGD(params, lr=0.01)", "optim.Adam(params, lr=1e-3)"],
    caution: "가장 중요한 조절값 중 하나로, 보통 0.1~0.0001 사이에서 고릅니다.",
  },
  {
    key: "requires_grad",
    displayName: "requires_grad",
    summary: "이 텐서의 기울기를 자동 계산·추적할지 정합니다.",
    commonMeaning:
      "True면 파이토치가 이 텐서에 대한 기울기를 역전파로 계산합니다. 학습시킬 파라미터는 True, 단순 데이터는 False로 둡니다.",
    examples: ["w = torch.tensor([1.], requires_grad=True)"],
    caution: "True여야 .backward() 이후 .grad에 기울기가 채워집니다.",
  },
  {
    key: "batch_size",
    displayName: "batch_size",
    summary: "한 번에 묶어서 처리할 데이터 개수입니다.",
    commonMeaning:
      "전체 데이터를 이 크기만큼 잘라 나눠서 학습합니다 — 크면 빠르지만 메모리를 많이, 작으면 그 반대입니다.",
    examples: ["DataLoader(ds, batch_size=64)", "model.fit(x, y, batch_size=32)"],
    caution: "보통 32·64·128처럼 2의 거듭제곱을 즐겨 씁니다(관습).",
  },
  {
    key: "shuffle",
    displayName: "shuffle",
    summary: "데이터를 꺼내기 전에 순서를 무작위로 섞을지 정합니다.",
    commonMeaning:
      "True면 매 에폭(전체 반복)마다 데이터 순서를 섞습니다. 학습용은 섞고, 평가용은 섞지 않는 게 보통입니다.",
    examples: ["DataLoader(train, shuffle=True)", "DataLoader(test, shuffle=False)"],
    caution: "평가·테스트에서는 순서를 섞을 이유가 없어 False로 둡니다.",
  },
  {
    key: "kernel_size",
    displayName: "kernel_size",
    summary: "합성곱에서 한 번에 훑는 필터(창)의 크기입니다.",
    commonMeaning:
      "이미지를 몇 칸씩 묶어 볼지 정합니다 — 3이면 3×3 영역을 한 번에 봅니다. 3이나 5를 흔히 씁니다.",
    examples: ["Conv2d(3, 16, kernel_size=3)", "layers.Conv2D(32, kernel_size=3)"],
    caution: "숫자 하나(3)를 주면 3×3처럼 정사각형 창으로 해석됩니다.",
  },
  {
    key: "stride",
    displayName: "stride",
    summary: "필터를 한 번에 몇 칸씩 옮겨 갈지 정하는 보폭입니다.",
    commonMeaning:
      "1이면 한 칸씩 촘촘히, 2면 두 칸씩 건너뛰며 훑습니다. 값이 크면 출력 이미지 크기가 그만큼 줄어듭니다.",
    examples: ["Conv2d(3, 16, 3, stride=2)   # 두 칸씩"],
    caution: "stride가 클수록 결과 이미지가 더 작아집니다.",
  },
  {
    key: "padding",
    displayName: "padding",
    summary: "합성곱 전에 이미지 가장자리에 여백을 덧대는 정도입니다.",
    commonMeaning:
      "가장자리에 0 등을 둘러 크기가 줄어드는 것을 막습니다 — 파이토치는 숫자로, 케라스는 'same'/'valid'로 지정합니다.",
    examples: ["Conv2d(3, 16, 3, padding=1)", "layers.Conv2D(32, 3, padding='same')"],
    caution: "padding='same'은 입력과 출력 크기를 같게 맞춰 줍니다.",
  },
  {
    key: "activation",
    displayName: "activation",
    summary: "층의 출력에 씌우는 활성화 함수(비선형 변환)입니다.",
    commonMeaning:
      "직선 계산에 곡선을 더해 복잡한 패턴을 배우게 합니다 — 은닉층은 'relu', 분류 마지막 층은 'softmax'를 흔히 씁니다.",
    examples: ["layers.Dense(64, activation='relu')", "layers.Dense(10, activation='softmax')"],
    caution: "케라스는 문자열('relu')로, 파이토치는 별도 함수(F.relu)로 적용합니다.",
  },
  /* ---------------- 재현성·성능 (2026-08-04) ---------------- */
  {
    key: "random_state",
    displayName: "random_state",
    summary: "무작위를 고정해 매번 같은 결과가 나오게 하는 씨앗 값입니다.",
    commonMeaning:
      "scikit-learn 전반에서 같은 뜻으로 쓰입니다. 데이터 분할·모델 초기화처럼 난수를 쓰는 곳에 정수를 주면, 몇 번을 실행해도 같은 결과가 나옵니다. 실험을 남에게 그대로 재현시키려면 거의 필수입니다.",
    examples: [
      "train_test_split(X, y, random_state=42)",
      "RandomForestClassifier(n_estimators=100, random_state=0)",
    ],
    caution: "값 자체(42든 0이든)에는 의미가 없습니다 — 고정했다는 사실만 중요합니다.",
  },
  {
    key: "n_jobs",
    displayName: "n_jobs",
    summary: "계산에 CPU 코어를 몇 개까지 쓸지 정합니다.",
    commonMeaning:
      "scikit-learn에서 병렬 처리 정도를 정합니다. -1은 '가능한 모든 코어'라는 뜻이고, 기본값 None은 하나만 씁니다. 나무 여러 그루나 교차검증처럼 서로 독립인 작업에서 효과가 큽니다.",
    examples: ["RandomForestClassifier(n_jobs=-1)", "cross_val_score(model, X, y, n_jobs=-1)"],
    caution: "코어를 다 쓰면 메모리도 그만큼 늘어납니다 — 큰 데이터에선 주의하세요.",
  },
  {
    key: "n_splits",
    displayName: "n_splits",
    summary: "교차검증에서 데이터를 몇 조각으로 나눌지입니다.",
    commonMeaning:
      "KFold 계열에서 공통으로 쓰입니다. 5면 다섯 번 학습·평가해 점수 다섯 개를 얻습니다. 크게 잡을수록 추정이 안정되지만 그만큼 오래 걸립니다.",
    examples: ["StratifiedKFold(n_splits=5)", "TimeSeriesSplit(n_splits=3)"],
    caution: "조각 수가 클래스 최소 개수보다 많으면 오류가 납니다.",
  },
  {
    key: "scoring",
    displayName: "scoring",
    summary: "성능을 무엇으로 재서 비교할지 정하는 이름입니다.",
    commonMeaning:
      "교차검증·그리드 탐색에서 공통으로 쓰입니다. 'accuracy'·'roc_auc'·'f1' 같은 문자열이나 make_scorer로 만든 함수를 줍니다. 무엇을 최적화할지가 여기서 결정됩니다.",
    examples: ["cross_val_score(model, X, y, scoring='roc_auc')"],
    caution: "오차처럼 작을수록 좋은 지표는 'neg_'가 붙습니다(neg_mean_squared_error).",
  },

  /* ---------------- 그림 그리기 ---------------- */
  {
    key: "label",
    displayName: "label",
    summary: "범례에 표시할 이름입니다.",
    commonMeaning:
      "matplotlib의 plot·scatter·bar 등에 공통으로 있습니다. 여기에 이름을 주고 ax.legend()를 불러야 범례가 나옵니다.",
    examples: ["ax.plot(x, y, label='train')", "ax.legend()"],
    caution: "label만 주고 legend()를 부르지 않으면 아무것도 표시되지 않습니다.",
  },
  {
    key: "color",
    displayName: "color",
    summary: "선·점·막대의 색을 정합니다.",
    commonMeaning:
      "'red' 같은 이름, '#2eaadc' 같은 코드, 값 배열 모두 받을 수 있습니다(산점도의 c=는 값에 따라 색을 바꾸는 용도).",
    examples: ["ax.plot(x, y, color='gray')", "ax.axhline(0.5, color='red')"],
    caution: "색만으로 구분하면 흑백 출력이나 색각 이상에서 읽히지 않습니다 — 모양·선 종류도 함께 바꾸세요.",
  },
  {
    key: "alpha",
    displayName: "alpha",
    summary: "투명도(0=완전 투명, 1=불투명)입니다.",
    commonMeaning:
      "matplotlib 대부분의 그리기 함수에 있습니다. 점이 많이 겹칠 때 낮추면 밀집한 곳이 진하게 보여 분포를 읽을 수 있습니다.",
    examples: ["ax.scatter(x, y, alpha=0.3)", "ax.grid(alpha=0.3)"],
    caution: "격자·보조선은 낮게, 주 데이터는 높게 두는 것이 읽기 좋습니다.",
  },
  {
    key: "marker",
    displayName: "marker",
    summary: "점을 어떤 모양으로 찍을지 정합니다.",
    commonMeaning: "'o'는 원, 's'는 사각형, '^'는 삼각형입니다. 선 그래프에 함께 주면 실제 데이터 지점이 드러납니다.",
    examples: ["ax.plot(x, y, marker='o')"],
    caution: "점이 아주 많으면 모양이 서로 겹쳐 오히려 지저분해집니다.",
  },
  {
    key: "linestyle",
    displayName: "linestyle",
    summary: "선의 종류(실선·점선 등)를 정합니다.",
    commonMeaning: "'-'는 실선, '--'는 파선, ':'은 점선입니다. 기준선은 파선으로 두면 데이터와 구분됩니다.",
    examples: ["ax.axhline(0.5, linestyle='--')"],
    caution: "색 대신 선 종류로 구분하면 흑백에서도 읽힙니다.",
  },
  {
    key: "linewidth",
    displayName: "linewidth",
    summary: "선의 두께입니다.",
    commonMeaning: "숫자가 클수록 굵어집니다(기본 약 1.5). 강조할 선만 굵게 두면 눈이 먼저 갑니다.",
    examples: ["ax.plot(x, y, linewidth=2)"],
    caution: "보조선까지 굵게 하면 강조 효과가 사라집니다.",
  },
  {
    key: "figsize",
    displayName: "figsize",
    summary: "그림 전체 크기를 (가로, 세로) 인치로 정합니다.",
    commonMeaning: "plt.subplots·plt.figure에 공통으로 있습니다. 화면 크기가 아니라 저장될 그림의 물리적 크기입니다.",
    examples: ["fig, ax = plt.subplots(figsize=(6, 4))"],
    caution: "글자 크기는 그대로라, 그림을 키우면 상대적으로 글자가 작아 보입니다.",
  },
  {
    key: "dpi",
    displayName: "dpi",
    summary: "인치당 점 개수 — 그림의 해상도입니다.",
    commonMeaning: "클수록 선명하지만 파일이 커집니다. 화면용은 100 안팎, 인쇄·발표용은 150~300을 씁니다.",
    examples: ["fig.savefig('out.png', dpi=150)"],
    caution: "figsize와 곱해져 최종 픽셀 크기가 정해집니다.",
  },
  {
    key: "fontsize",
    displayName: "fontsize",
    summary: "글자 크기입니다.",
    commonMeaning: "제목·축 이름·눈금 글자에 공통으로 줄 수 있습니다. 칸이 여러 개인 그림에서는 기본값이 커 보여 줄이는 경우가 많습니다.",
    examples: ["ax.set_title('분포', fontsize=10)"],
    caution: "그림을 축소해 넣을 자리라면 오히려 키워야 읽힙니다.",
  },
  {
    key: "ha",
    displayName: "ha",
    summary: "글자의 가로 정렬(horizontal alignment)입니다.",
    commonMeaning: "'center'·'left'·'right' 중 하나입니다. 기울인 축 라벨은 'right'로 두면 눈금과 잘 맞습니다.",
    examples: ["ax.text(1, 2, '0.83', ha='center')"],
    caution: "세로 정렬은 va입니다.",
  },
  {
    key: "va",
    displayName: "va",
    summary: "글자의 세로 정렬(vertical alignment)입니다.",
    commonMeaning: "'center'·'top'·'bottom' 중 하나로, 좌표를 글자의 어느 지점에 맞출지 정합니다.",
    examples: ["ax.text(x, y, s, va='center')"],
    caution: "가로 정렬은 ha입니다 — 둘을 함께 주는 경우가 많습니다.",
  },
  {
    key: "cmap",
    displayName: "cmap",
    summary: "값을 색으로 바꾸는 규칙(색 지도)입니다.",
    commonMeaning: "'gray'는 흑백, 'viridis'는 밝기 순서가 고른 기본 색 지도입니다. 값의 크고 작음을 색으로 보일 때 씁니다.",
    examples: ["ax.imshow(img, cmap='gray')"],
    caution: "무지개 계열은 밝기 순서가 고르지 않아 값 차이를 왜곡합니다.",
  },
  {
    key: "rotation",
    displayName: "rotation",
    summary: "글자를 몇 도 기울일지입니다.",
    commonMeaning: "축 라벨이 서로 겹칠 때 45도 정도 기울여 읽히게 만듭니다.",
    examples: ["ax.set_xticklabels(names, rotation=45, ha='right')"],
    caution: "기울이면 ha='right'를 함께 줘야 눈금과 어긋나지 않습니다.",
  },

  /* ---------------- 표 다루기 ---------------- */
  {
    key: "index",
    displayName: "index",
    summary: "행 이름(인덱스)을 함께 다룰지 정합니다.",
    commonMeaning:
      "pandas 출력·저장 함수에 공통으로 있습니다. to_csv·to_string에서 False로 두면 왼쪽 인덱스 열이 빠져 결과가 깔끔해집니다.",
    examples: ["print(df.to_string(index=False))", "df.to_csv(path, index=False)"],
    caution: "저장할 때 index=False를 빠뜨리면 다시 읽을 때 정체불명의 열이 하나 늘어납니다.",
  },
  {
    key: "columns",
    displayName: "columns",
    summary: "다룰 열 이름 목록입니다.",
    commonMeaning: "DataFrame을 만들 때는 열 이름을 정하고, drop·rename에서는 대상 열을 지정합니다.",
    examples: ["pd.DataFrame(rows, columns=cols)", "df.drop(columns=['tmp'])"],
    caution: "행을 지정하는 index와 짝을 이루는 인자입니다.",
  },
  {
    key: "inplace",
    displayName: "inplace",
    summary: "새 표를 돌려주는 대신 원본을 바로 고칠지 정합니다.",
    commonMeaning: "pandas 여러 메소드에 있습니다. True면 반환값이 없고 원본이 바뀝니다.",
    examples: ["df.dropna(inplace=True)"],
    caution: "권장 방식은 inplace 없이 결과를 다시 담는 쪽입니다 — 체이닝이 끊기고 실수도 잦습니다.",
  },
  {
    key: "how",
    displayName: "how",
    summary: "결합·삭제 방식을 고르는 값입니다.",
    commonMeaning:
      "merge에서는 'inner'·'left'·'outer' 같은 결합 방식을, dropna에서는 'any'·'all'처럼 삭제 기준을 뜻합니다.",
    examples: ["df.merge(other, on='id', how='left')", "df.dropna(how='all')"],
    caution: "merge의 기본은 'inner'라 한쪽에만 있는 행이 조용히 사라집니다.",
  },
  {
    key: "on",
    displayName: "on",
    summary: "표를 합칠 때 기준이 되는 열입니다.",
    commonMeaning: "merge에서 양쪽 표에 공통으로 있는 열 이름을 지정합니다.",
    examples: ["orders.merge(users, on='user_id')"],
    caution: "기준 열에 중복이 있으면 행 수가 곱하기로 늘어납니다.",
  },
  {
    key: "ascending",
    displayName: "ascending",
    summary: "정렬을 오름차순으로 할지 정합니다.",
    commonMeaning: "True면 작은 값부터, False면 큰 값부터입니다. 열마다 다르게 주려면 목록으로 넘깁니다.",
    examples: ["df.sort_values('price', ascending=False)"],
    caution: "기본은 오름차순이라 '상위 N개'를 보려면 False가 필요합니다.",
  },
  {
    key: "encoding",
    displayName: "encoding",
    summary: "글자를 바이트로 바꾸는 규칙입니다.",
    commonMeaning: "파일을 읽고 쓸 때 'utf-8'이 표준입니다. 한글이 깨지면 대개 이 값이 맞지 않아서입니다.",
    examples: ["path.open(encoding='utf-8')", "df.to_csv(path, encoding='utf-8')"],
    caution: "윈도우에서 만든 CSV는 'cp949'인 경우가 있습니다.",
  },
];
