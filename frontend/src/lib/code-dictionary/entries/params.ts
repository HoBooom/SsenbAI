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
];
