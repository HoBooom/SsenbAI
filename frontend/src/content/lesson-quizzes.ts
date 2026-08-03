// 자동 생성 파일 — scripts/sync-assessment-assets.py. 직접 수정 금지.
// 레슨 퀴즈 원본(assessment.v1 items) — lessonId → items.
// status 필터는 소비자(lib/api.ts)가 백엔드와 같은 규칙으로 적용한다.
export const LESSON_QUIZZES: Record<string, Record<string, unknown>[]> =
  {
  "dl.capstone-mini-lm": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "dl.capstone-mini-lm",
      "bound_section": "mini-lm-pipeline",
      "concept_tags": [
        "dl.training-divergence",
        "dl.numerical-stability",
        "dl.mini-language-model",
        "dl.ai-collaboration"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "`nan`은 예외를 던지지 않고 계산 전체로 번지기 때문에, 원인 후보를 시험해 보기 전에 **처음 오염된 지점**을 특정하는 것이 순서입니다. 미니 언어모델처럼 여러 부품을 직접 조립한 경우에는 학습률·기울기 크기·로짓 크기가 모두 후보라, 관측 장치를 먼저 요청하는 프롬프트가 가장 빠른 길입니다.",
      "id": "quiz-dl-capstone-mini-lm-1-020",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "손실이 nan이면 그 스텝을 건너뛰고 0으로 기록해서 학습이 멈추지 않게 처리해줘. nan이 몇 번 나왔는지만 따로 세어서 마지막에 요약으로 알려주면 돼.",
          "correct": false,
          "explanation_md": "지표만 정상으로 보이게 만드는 조치입니다. 한 번 nan이 파라미터에 섞이면 이후 계산이 전부 오염되는데, 로그만 깨끗해져서 망가진 모델을 끝까지 학습하게 됩니다. 세어 둔 횟수는 원인을 알려 주지 않습니다.",
          "id": "a"
        },
        {
          "body_md": "먼저 학습률을 $1/100$로 낮춰서 다시 돌려보고, 그래도 nan이 나면 그때 초기화 방식을 바꾸고, 그래도 안 되면 모델 크기를 줄이는 순서로 하나씩 시도해줘. 매번 처음부터 다시 학습하면 되니까 중간 값을 들여다보는 코드는 따로 넣지 않아도 돼.",
          "correct": false,
          "explanation_md": "순서가 뒤집혔습니다. 어디서 처음 터졌는지 모르는 채로 처방부터 하나씩 갈아 끼우는 방식이라, 한 번 돌릴 때마다 300스텝을 기다리고도 얻는 정보가 \"이번엔 났다/안 났다\" 한 비트뿐입니다. 특히 중간 값을 보지 않아도 된다고 못 박은 부분이 결정적입니다 — 원인을 특정할 유일한 증거를 스스로 포기했습니다.",
          "id": "b"
        },
        {
          "body_md": "280~300스텝 사이에서 nan이 처음 생긴 위치를 좁히고 싶어. 순전파 중간 출력·손실·기울기 노름에서 nan과 inf를 감지해 스텝과 텐서 이름을 남기는 점검 코드를 만들고, 학습률·기울기 클리핑·로짓 폭발을 각각 확인할 순서를 정리해줘.",
          "correct": true,
          "explanation_md": "먼저 nan이 **어디서 처음 나왔는지**를 특정하는 관측 장치를 요청하고, 그 뒤에 후보 원인을 순서대로 확인하도록 설계했습니다. 원인이 여러 갈래인 상황에서 가장 먼저 해야 할 일이 위치 특정이라는 점을 지켰습니다.",
          "id": "c"
        },
        {
          "body_md": "미니 언어모델 코드를 처음부터 다시 짜줘. 토크나이저부터 샘플링까지 안정적으로 학습되는 구성으로 새로 만들고, 학습 곡선이랑 샘플 생성 결과까지 한 번에 보여줘.",
          "correct": false,
          "explanation_md": "범위가 지나치게 넓어 검증이 불가능합니다. 새 코드가 우연히 잘 돌아도 무엇이 원인이었는지 알 수 없고, 토크나이저·임베딩·블록·헤드 중 어디에 결함이 있었는지 배우지 못한 채 같은 실수를 반복하게 됩니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "토크나이저부터 샘플링까지 직접 조립한 미니 언어모델을 학습 중입니다. 300스텝 근처에서 로그가 이렇게 바뀌었습니다.\n\n```\nstep 260  loss 6.12\nstep 280  loss 6.03\nstep 300  loss nan\nstep 320  loss nan\n```\n\n코드는 예외 없이 계속 돌고 있습니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "dl.cnn-resnet": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "dl.cnn-resnet",
      "bound_section": "convolution",
      "concept_tags": [
        "dl.convolution",
        "dl.weight-sharing",
        "dl.translation-equivariance"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "합성곱이 이미지에 잘 맞는 이유는 이미지의 성질을 구조에 미리 새겨 넣었기 때문입니다 — 의미 있는 무늬는 좁은 이웃 안에 있고(지역성), 같은 무늬는 어디에 나타나도 같은 무늬입니다(가중치 공유). 이 두 가정이 학습해야 할 것을 크게 줄여 줍니다.",
      "id": "quiz-dl-cnn-resnet-1-011",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "뒤따라오는 풀링 층이 특징 맵의 크기를 절반으로 줄여 주기 때문입니다. 파라미터가 줄어드는 효과는 풀링에서 나오고, 합성곱층 자체는 완전연결층과 파라미터 수가 같습니다.",
          "correct": false,
          "explanation_md": "두 층의 역할을 뒤바꾼 설명입니다. 풀링은 특징 맵의 크기를 줄일 뿐 학습되는 파라미터가 아예 없습니다. 파라미터를 줄이는 쪽은 합성곱입니다 — 작은 필터 하나를 모든 위치에 재사용하기 때문에, 입력 이미지가 커져도 학습할 가중치 수가 늘지 않습니다.",
          "id": "a"
        },
        {
          "body_md": "작은 필터 하나를 이미지 전체에 밀며 재사용하기 때문에, 같은 무늬가 어디에 있든 같은 방식으로 찾아내고 파라미터 수도 크게 줄어듭니다.",
          "correct": true,
          "explanation_md": "가중치 공유와 지역 연결이 핵심입니다. 완전연결층은 왼쪽 위의 고양이 귀와 오른쪽 아래의 고양이 귀를 서로 다른 가중치로 따로 배워야 하지만, 합성곱은 필터 하나를 옮겨 쓰므로 한 번 배운 무늬를 어디서든 씁니다.",
          "id": "b"
        },
        {
          "body_md": "합성곱은 픽셀의 순서를 무시하고 값의 분포만 보기 때문에, 이미지가 회전하거나 뒤집혀도 결과가 똑같이 나옵니다. 완전연결층은 픽셀 순서에 묶여 있어 이런 성질을 얻을 수 없습니다.",
          "correct": false,
          "explanation_md": "정반대입니다. 합성곱은 이웃 픽셀의 배치를 적극적으로 이용합니다. 또 위치가 평행하게 옮겨진 무늬에는 잘 대응하지만(등변성) 회전이나 반전에 대해 저절로 불변이 되지는 않아, 회전은 보통 데이터 증강으로 따로 다룹니다.",
          "id": "c"
        },
        {
          "body_md": "완전연결층은 활성화 함수를 붙여도 이미지처럼 복잡한 입력의 비선형 경계를 만들 수 없어서, 이미지 과제에서는 표현력 자체가 부족합니다.",
          "correct": false,
          "explanation_md": "완전연결층도 활성화 함수와 함께 쓰면 비선형 경계를 만듭니다. 문제는 표현력이 아니라 효율입니다 — 모든 픽셀을 모든 뉴런에 잇느라 파라미터가 폭증하고, 같은 무늬라도 위치가 조금만 달라지면 처음부터 다시 배워야 합니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "같은 이미지 입력을 두고 완전연결층 대신 합성곱층을 쓰는 이유로 가장 적절한 설명은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "dl.cnn-resnet",
      "bound_section": "residual-connection",
      "concept_tags": [
        "dl.residual-connection",
        "dl.degradation-problem",
        "dl.deep-network-optimization"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "\"더 깊으면 최소한 더 나쁘지는 않아야 한다\"는 상식이 실제로는 깨졌다는 관찰에서 잔차 연결이 출발했습니다. 뒤쪽 층이 아무것도 하지 않아도 되게 만들어 주면 깊이가 손해가 되지 않고, 이 덕분에 100층이 넘는 모델이 실제로 학습되기 시작했습니다.",
      "id": "quiz-dl-cnn-resnet-5-012",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "깊어질수록 최적화가 어려워져 얕은 모델보다 train 오차마저 커지는 열화 문제입니다. 입력을 그대로 더해 주는 지름길이 항등 함수를 기본값으로 만들어 줍니다.",
          "correct": true,
          "explanation_md": "train 오차까지 나빠졌다는 것이 결정적 단서입니다. 외운 것이 부족한 상태이므로 과적합이 아니라 최적화의 문제이고, 잔차 연결은 \"필요 없으면 그대로 통과\"를 배우기 쉬운 기본값으로 만들어 깊은 모델이 최소한 얕은 모델만큼은 되도록 보장합니다.",
          "id": "a"
        },
        {
          "body_md": "깊은 모델이 학습 데이터를 외워 버리는 과적합 문제입니다. 지름길이 각 층의 기여를 작게 눌러 규제처럼 작동하므로, 드롭아웃 대신 넣어도 같은 효과를 냅니다.",
          "correct": false,
          "explanation_md": "과적합이라면 train 오차는 낮고 test 오차만 높아야 하는데, 여기서는 train 오차부터 나빠졌으므로 방향이 반대입니다. 잔차 연결은 규제 장치가 아니라 신호와 기울기가 지나갈 통로를 하나 더 여는 장치라, 드롭아웃을 대신하지 못합니다.",
          "id": "b"
        },
        {
          "body_md": "층이 늘어 파라미터가 너무 많아진 문제입니다. 지름길로 흘려보낸 신호는 가중치를 거치지 않으므로, 실제로 학습되는 파라미터 수가 그만큼 줄어드는 효과가 있습니다.",
          "correct": false,
          "explanation_md": "잔차 연결은 파라미터를 줄이지 않습니다. 지름길은 더하기 한 번을 추가할 뿐이고 원래 경로의 가중치는 전부 그대로 학습됩니다. 바뀌는 것은 파라미터 수가 아니라 신호와 기울기가 지나갈 경로의 개수입니다.",
          "id": "c"
        },
        {
          "body_md": "층마다 입력 분포가 흔들리는 문제입니다. 지름길이 이전 층의 출력을 더해 각 층의 평균과 분산을 일정하게 유지해 주므로, 배치 정규화를 따로 넣지 않아도 학습이 안정됩니다.",
          "correct": false,
          "explanation_md": "분포를 맞추는 일은 배치 정규화의 몫입니다. 잔차 연결은 통계를 조정하지 않고 오히려 값을 더하기 때문에 출력의 크기가 커질 수 있어, 실제 ResNet도 잔차 연결과 배치 정규화를 함께 씁니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "층을 20개에서 56개로 늘렸더니 test 오차뿐 아니라 **train 오차까지** 더 나빠졌습니다. 잔차 연결(residual connection)이 해결하려고 나온 문제로 가장 정확한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "dl.cnn-resnet",
      "bound_section": "transfer-learning-and-backbone",
      "concept_tags": [
        "dl.transfer-learning",
        "dl.fine-tuning",
        "dl.backbone-selection",
        "dl.ai-collaboration"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "전이학습에서 얼린 백본이 전체 파인튜닝보다 좋게 나오는 상황은 대부분 학습률 문제입니다. 사전학습된 특징은 이미 좋은 위치에 있는데 큰 보폭으로 갱신하면 그 위치를 잃어버립니다. 좋은 프롬프트는 이 인과를 가설로 적고, 백본과 헤드를 갈라 볼 실험을 요구합니다.",
      "id": "quiz-dl-cnn-resnet-6-013",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "전체 파인튜닝은 이 과제에 안 맞는 것 같아. 백본을 다시 얼리고 헤드만 학습하는 코드로 되돌린 다음, 헤드를 두 층으로 늘려서 82%보다 조금이라도 올려줘.",
          "correct": false,
          "explanation_md": "82%로 돌아갈 수는 있지만 왜 떨어졌는지는 모른 채로 남습니다. 학습률만 낮췄어도 82%를 넘겼을 가능성을 확인하지 않고 선택지 하나를 지워 버리는 셈이고, 헤드를 키우는 것은 이번 관찰과 무관한 별개의 변경입니다.",
          "id": "a"
        },
        {
          "body_md": "파인튜닝으로 validation 정확도가 90%를 넘도록 학습률·증강·에폭·백본 종류를 알아서 조정해서 가장 좋은 조합을 찾아줘. 어떤 설정을 썼는지는 결과표에 요약만 해 주면 돼.",
          "correct": false,
          "explanation_md": "목표 숫자만 있고 관찰이 없습니다. 진단 없이 네 축을 동시에 맡기면 82%에서 68%로 떨어진 원인은 그대로 묻히고, 우연히 좋은 조합이 나와도 다음 과제에서 재현할 근거가 남지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "2,000장으로 백본까지 학습하기에는 데이터가 절대적으로 부족한 게 원인이야. 클래스별 목표 수량과 수집·라벨링 일정, 증강으로 몇 배까지 늘릴 수 있는지까지 포함한 데이터 확보 계획을 만들어줘.",
          "correct": false,
          "explanation_md": "원인을 데이터 양으로 단정했습니다. 같은 2,000장으로 얼린 백본이 82%를 냈다는 사실이 바로 반례이며, 이번에 바뀐 변수는 데이터가 아니라 백본을 함께 학습했다는 점입니다. 계획이 아무리 정교해도 잘못된 가설 위에 서 있습니다.",
          "id": "c"
        },
        {
          "body_md": "백본까지 학습하면서 학습률 $0.01$이 사전학습 특징을 덮어썼을 가능성을 확인하고 싶어. 백본과 헤드에 다른 학습률을 주는 설정, 뒤쪽 블록부터 단계적으로 푸는 설정, 얼린 기준선을 같은 조건에서 비교하는 실험 코드를 만들어줘.",
          "correct": true,
          "explanation_md": "\"얼렸을 때는 좋았는데 풀었더니 나빠졌다\"에서 사전학습 특징이 큰 보폭에 파괴되었다는 가설을 세우고, 층별 학습률과 단계적 해동이라는 검증 가능한 비교를 요청합니다. 얼린 기준선을 같은 조건에 함께 두어 비교의 기준점을 지킨 점도 중요합니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "이미지 2,000장짜리 분류 과제입니다. ImageNet 사전학습 ResNet의 백본을 얼려 두고 헤드만 학습했을 때 validation 정확도가 82%였습니다. 성능을 더 올리려고 백본까지 함께 학습(전체 파인튜닝)했더니 같은 학습률 $0.01$에서 68%로 떨어졌습니다.\n\n다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "dl.mlp": [
    {
      "answer_format": "true_false",
      "binds_lesson": "dl.mlp",
      "bound_section": "activation-function",
      "concept_tags": [
        "dl.activation-function",
        "dl.nonlinearity",
        "dl.multilayer-perceptron"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "활성화 함수는 계산을 빠르게 하는 장치가 아니라 깊이를 의미 있게 만드는 장치입니다. 꺾어 주어야 층마다 새로운 모양의 경계를 만들 수 있고, 그때부터 XOR 같은 문제가 풀립니다.",
      "id": "quiz-dl-mlp-4-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "맞습니다",
          "correct": true,
          "explanation_md": "선형 변환을 이어 붙이면 결과도 선형 변환입니다. $W_2(W_1x + b_1) + b_2$를 정리하면 $(W_2W_1)x + (W_2b_1 + b_2)$가 되어, 층이 열 개든 백 개든 결국 가중치 행렬 하나로 접힙니다.",
          "id": "o"
        },
        {
          "body_md": "틀립니다",
          "correct": false,
          "explanation_md": "층 수가 늘어난다고 표현력이 저절로 늘지는 않습니다. 사이를 꺾어 주는 비선형이 없으면 깊이가 아무 일도 하지 못하고, 파라미터만 늘어난 단층 모델이 됩니다.",
          "id": "x"
        }
      ],
      "status": "draft",
      "stem_md": "다음 설명이 맞는지 판단해 보세요.\n\n\"은닉층 사이에 활성화 함수를 넣지 않으면, 층을 아무리 깊게 쌓아도 신경망 전체는 하나의 선형 변환과 같아집니다.\"",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "dl.mlp",
      "block_placement": {
        "block_split": {
          "blocks": [
            "F.cross_entropy(logits, labels)"
          ]
        },
        "distractors": [
          "F.cross_entropy(F.softmax(logits, dim=1), labels)",
          "F.cross_entropy(logits.argmax(1), labels)"
        ],
        "full_solution": "logits = head(features)\nloss = F.cross_entropy(logits, labels)",
        "slots": [
          {
            "answer": "F.cross_entropy(logits, labels)",
            "id": "s1"
          }
        ]
      },
      "bound_section": "final-layer-in-practice",
      "concept_tags": [
        "dl.classification-head",
        "dl.cross-entropy-loss",
        "dl.logits"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "마지막 층은 확률이 아니라 **로짓**(정규화 전 점수)을 그대로 내보내고, 손실 함수가 log-softmax와 음의 로그 우도를 함께 처리합니다.\n\n두 오답은 실패하는 방식이 서로 다릅니다. `F.softmax`를 먼저 씌우면 소프트맥스가 두 번 걸리는데, 코드는 **예외 없이 끝까지 돌면서** 기울기만 뭉개져 정확도가 조용히 낮아집니다. 반대로 `argmax`를 넘기면 정수형 1차원 텐서가 예측 자리에 들어와 `F.cross_entropy`가 **곧바로 RuntimeError**를 냅니다. AI가 쓴 코드를 검증할 때는 이 둘을 갈라 보아야 합니다 — 터지는 코드는 금방 찾지만, 조용히 나빠지는 코드는 지표를 들여다봐야 보입니다.",
      "hint_md": "`F.cross_entropy`는 안에서 log-softmax를 이미 적용합니다. 밖에서 한 번 더 확률로 바꿔 넣으면 어떻게 될지 생각해 보세요.",
      "id": "quiz-dl-mlp-6-004",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "10개 클래스를 분류하는 모델의 마지막 층 `head`가 특징 벡터 `features`를 받아 점수를 냅니다. PyTorch의 `F.cross_entropy`에 무엇을 넘겨야 하는지 빈칸을 채워 보세요.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "dl.perceptron-to-nn": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "dl.perceptron-to-nn",
      "bound_section": "xor-problem",
      "concept_tags": [
        "dl.perceptron",
        "dl.linear-separability",
        "dl.xor-problem"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "퍼셉트론의 한계는 \"덜 배웠다\"가 아니라 \"그릴 수 있는 그림이 직선 하나뿐이다\"입니다. 표현력의 벽이라는 진단이 나왔기 때문에 다음 수가 층을 쌓는 방향으로 정해졌습니다.",
      "id": "quiz-dl-perceptron-to-nn-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "학습 데이터가 네 가지 조합뿐이라 표본이 부족합니다. 같은 구조라도 각 조합에 잡음을 섞은 예시를 수천 개 만들어 주면 경계를 찾아냅니다.",
          "correct": false,
          "explanation_md": "데이터를 늘려도 달라지지 않습니다. 네 가지 입력 조합을 전부 보여 주는 것이 이미 완전한 정보이고, 잡음을 섞어 수를 불리면 네 점을 모두 맞히지 못하는 상태가 더 또렷해질 뿐입니다. 문제는 정보의 양이 아니라 퍼셉트론이 만들 수 있는 경계의 모양입니다.",
          "id": "a"
        },
        {
          "body_md": "가중치 갱신 규칙이 수렴하지 못한 것이라, 학습률을 충분히 작게 잡고 반복 횟수를 늘리면 네 점을 모두 맞히는 가중치에 도달합니다.",
          "correct": false,
          "explanation_md": "학습률과 반복 횟수를 아무리 조절해도 도달할 곳이 없습니다. 수렴을 못 하는 것이 아니라, 애초에 네 점을 모두 맞히는 가중치 조합 자체가 존재하지 않습니다. 최적화의 문제가 아니라 표현력의 문제입니다.",
          "id": "b"
        },
        {
          "body_md": "퍼셉트론이 그릴 수 있는 결정 경계가 직선(고차원에서는 초평면) 하나뿐인데, XOR의 두 클래스는 대각선끼리 짝을 이루어 직선 하나로는 갈라지지 않습니다.",
          "correct": true,
          "explanation_md": "퍼셉트론의 출력은 $w \\cdot x + b$의 부호이므로 나눌 수 있는 경계는 언제나 직선 하나입니다. XOR은 $(0,0)$·$(1,1)$이 한 클래스, $(0,1)$·$(1,0)$이 다른 클래스라 대각선끼리 짝을 이루고, 이런 배치는 직선 하나로 절대 갈라지지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "출력이 $0$과 $1$이 아니라 $-1$과 $1$이어서 계단 활성화의 기준점과 어긋납니다. 라벨 표기를 활성화 함수에 맞춰 주면 같은 구조로도 학습됩니다.",
          "correct": false,
          "explanation_md": "라벨을 $0/1$로 쓰든 $-1/+1$로 쓰든 결과는 같습니다. 표기를 바꾸는 것은 경계선의 위치와 편향 값을 옮길 뿐이고, 경계선이 여전히 직선 하나라는 사실은 그대로입니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "단층 퍼셉트론은 AND와 OR은 학습하는데 XOR은 끝내 학습하지 못합니다. 이 한계가 생기는 이유로 가장 정확한 설명은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "dl.perceptron-to-nn",
      "bound_section": "limits-and-succession",
      "concept_tags": [
        "dl.model-genealogy",
        "dl.multilayer-perceptron",
        "dl.credit-assignment"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "계보에서는 한 문제가 풀리면 다음 문제가 드러납니다. 층을 쌓아 표현력의 벽은 넘었지만, 정답이 없는 중간층을 어떻게 학습시킬지는 별개의 벽이었습니다. 2장의 역전파는 이 두 번째 벽에 대한 답입니다.",
      "hint_md": "은닉층 뉴런에는 \"정답 출력\"이 주어지지 않습니다. 그러면 무엇을 기준으로 그 뉴런의 오차를 정할 수 있을까요?",
      "id": "quiz-dl-perceptron-to-nn-4-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "맞습니다",
          "correct": false,
          "explanation_md": "퍼셉트론의 학습 규칙은 \"출력이 틀린 만큼 가중치를 고친다\"입니다. 그런데 은닉층 뉴런에는 정답이 주어지지 않아 \"이 뉴런이 얼마나 틀렸는지\"를 알 방법이 없습니다. 같은 규칙을 층마다 복사해서는 이 값을 만들어 낼 수 없습니다.",
          "id": "o"
        },
        {
          "body_md": "틀립니다",
          "correct": true,
          "explanation_md": "표현력이 풀리자 곧바로 새 문제가 생겼습니다 — 정답이 없는 은닉층 뉴런에게 책임을 얼마나 물릴 것인가입니다. 이 문제를 연쇄법칙으로 푼 것이 역전파이고, 그래서 계보가 퍼셉트론 → MLP + 역전파로 이어집니다.",
          "id": "x"
        }
      ],
      "status": "draft",
      "stem_md": "다음 설명이 맞는지 판단해 보세요.\n\n\"은닉층을 넣어 XOR을 표현할 수 있게 되자, 그 은닉층의 가중치를 갱신하는 일은 퍼셉트론의 학습 규칙을 층마다 그대로 적용하는 것으로 해결되었습니다.\"",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "dl.pytorch-training-loop": [
    {
      "answer_format": "true_false",
      "binds_lesson": "dl.pytorch-training-loop",
      "bound_section": "tensors-and-autograd",
      "concept_tags": [
        "dl.autograd",
        "dl.gradient-accumulation",
        "dl.zero-grad"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "`optimizer.zero_grad()`는 관습적으로 붙이는 주문이 아니라 누적 설계의 반대편 짝입니다. 이 동작을 알고 있어야 AI가 써 준 학습 루프에서 그 한 줄이 빠진 것을 눈으로 잡아낼 수 있습니다.",
      "id": "quiz-dl-pytorch-training-loop-1-005",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "맞습니다",
          "correct": true,
          "explanation_md": "덮어쓰기가 아니라 누적이 기본 동작입니다. 큰 배치를 여러 조각으로 나눠 기울기를 모으는 사용법을 위해 이렇게 설계되었고, 그 대가로 일반 학습 루프에서는 매 스텝 직접 비워 주어야 합니다.",
          "id": "o"
        },
        {
          "body_md": "틀립니다",
          "correct": false,
          "explanation_md": "덮어쓴다고 생각하면 `optimizer.zero_grad()`가 왜 필요한지 설명되지 않습니다. 실제로 이 호출을 빼면 손실이 이상하게 요동치는데, 지난 스텝들의 기울기가 계속 더해지기 때문입니다.",
          "id": "x"
        }
      ],
      "status": "draft",
      "stem_md": "다음 설명이 맞는지 판단해 보세요.\n\n\"PyTorch는 `.backward()`로 계산한 기울기를 기존 `.grad`에 **더해서** 쌓습니다. 그래서 스텝마다 비워 주지 않으면 이전 스텝의 기울기가 섞입니다.\"",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "dl.pytorch-training-loop",
      "block_placement": {
        "block_split": {
          "blocks": [
            "    optimizer.zero_grad()",
            "    loss.backward()",
            "    optimizer.step()"
          ]
        },
        "distractors": [
          "    optimizer.reset_grad()",
          "    loss.backward(retain_graph=True)",
          "    loss.step()"
        ],
        "full_solution": "model.train()\nfor xb, yb in train_loader:\n    optimizer.zero_grad()\n    pred = model(xb)\n    loss = criterion(pred, yb)\n    loss.backward()\n    optimizer.step()",
        "slots": [
          {
            "answer": "    optimizer.zero_grad()",
            "id": "s1"
          },
          {
            "answer": "    loss.backward()",
            "id": "s2"
          },
          {
            "answer": "    optimizer.step()",
            "id": "s3"
          }
        ]
      },
      "bound_section": "training-loop-assembly",
      "concept_tags": [
        "dl.training-loop",
        "dl.zero-grad",
        "dl.backpropagation",
        "dl.optimizer-step"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "세 줄의 역할이 각각 다릅니다. `optimizer.zero_grad()`는 지난 스텝의 누적 기울기를 지우고, `loss.backward()`는 이번 배치의 기울기를 채워 넣고, `optimizer.step()`은 그 기울기로 파라미터를 옮깁니다. 순서가 하나만 어긋나도 학습이 조용히 망가집니다 — 특히 `step()`을 `backward()` 앞에 두면 기울기가 비어 있는 채로 갱신이 일어납니다. `optimizer.reset_grad()`는 존재하지 않는 이름이고, `retain_graph=True`는 필요 없는 곳에 붙이면 그래프가 계속 살아남아 메모리를 잡아먹습니다.",
      "hint_md": "한 스텝의 순서는 \"기울기 비우기 → 순전파 → 손실 → 역전파 → 갱신\"입니다. 기울기를 비우는 자리는 역전파보다 **앞**입니다.",
      "id": "quiz-dl-pytorch-training-loop-4-006",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "PyTorch 학습 루프 한 에폭입니다. 순전파와 손실 계산만 남겨 두었습니다. 나머지 세 자리를 채워 루프를 완성해 보세요.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "dl.pytorch-training-loop",
      "block_placement": {
        "block_split": {
          "blocks": [
            "with torch.no_grad():",
            "criterion(model(xb), yb).item()"
          ]
        },
        "distractors": [
          "with torch.enable_grad():",
          "criterion(yb, model(xb)).item()"
        ],
        "full_solution": "model.eval()\ntotal_loss = 0.0\nwith torch.no_grad():\n    for xb, yb in loader:\n        total_loss += criterion(model(xb), yb).item()\navg_loss = total_loss / len(loader)",
        "slots": [
          {
            "answer": "with torch.no_grad():",
            "id": "s1"
          },
          {
            "answer": "criterion(model(xb), yb).item()",
            "id": "s2"
          }
        ]
      },
      "bound_section": "verifying-ai-training-code",
      "concept_tags": [
        "dl.no-grad-inference",
        "dl.evaluation-loop",
        "dl.tensor-accumulation"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "메모리가 계단처럼 올라가는 원인은 `total_loss += criterion(pred, yb)`입니다. `loss`는 계산 그래프가 달린 텐서라서, 더할 때마다 그 배치의 역전파용 활성값 전체가 `total_loss`에 참조로 묶여 반복이 끝나도 해제되지 않습니다. 배치를 지날수록 놓아 주지 못한 그래프가 쌓이는 것이 단조 증가의 정체입니다.\n\n두 자리는 서로 독립된 결함이 아니라 **포함 관계**입니다. `torch.no_grad()` 블록 안에서는 그래프가 **아예 만들어지지 않으므로**, 이 한 줄만 넣어도 이어 붙을 그래프가 없어져 단조 증가가 사라지고 배치마다의 최대 사용량(peak)도 함께 내려갑니다. 평가 루프에서 상위 조치는 `no_grad()`이고, `.item()`은 그 안에서 `total_loss`를 GPU 텐서가 아닌 파이썬 float로 유지하는 마무리입니다.\n\n그렇다면 `.item()`은 왜 몸에 붙여 두어야 할까요. **학습 루프에는 `no_grad()`를 쓸 수 없기 때문입니다.** 기울기를 계산해야 하니 그래프를 꺼 둘 수 없고, 그 상태에서 `running_loss += loss`로 에폭 손실을 쌓으면 지금 본 것과 똑같은 누적이 그대로 일어납니다. 평가 루프에서는 `no_grad()`가 가려 주지만 학습 루프에는 가려 줄 것이 없으므로, 손실을 기록할 때는 언제나 `.item()`으로 숫자만 꺼내는 습관이 필요합니다.\n\n오답 `criterion(yb, model(xb))`는 예측과 정답의 자리를 바꾼 것으로, 분류 손실에서는 라벨 자리에 실수 텐서가 들어와 값이 엉키거나 예외가 납니다.",
      "hint_md": "손실을 더할 때 숫자만 딸려 오는지, 그 숫자를 만든 계산 기록까지 딸려 오는지 보세요. 그리고 평가에는 애초에 필요 없는 것이 하나 더 있습니다.",
      "id": "quiz-dl-pytorch-training-loop-5-007",
      "item_type": "ai_code_verification",
      "options": [],
      "status": "draft",
      "stem_md": "AI가 써 준 검증 함수입니다. 배치를 지날수록 GPU 메모리 사용량이 계단처럼 **계속 올라가고**, 검증 세트를 한 바퀴 도는 것만으로 학습 때보다 먼저 OOM이 납니다.\n\n무엇이 이 증상을 만드는지 판단한 뒤, 아래 검증 코드의 두 자리를 채워 고쳐 보세요.",
      "stimulus": {
        "code": "def evaluate(model, loader, criterion):\n    model.eval()\n    total_loss = 0\n    for xb, yb in loader:\n        pred = model(xb)\n        total_loss += criterion(pred, yb)\n    return total_loss / len(loader)",
        "intentional_error": true,
        "language": "python"
      },
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "dl.rnn-lstm": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "dl.rnn-lstm",
      "bound_section": "lstm-gates",
      "concept_tags": [
        "dl.lstm-gate",
        "dl.cell-state",
        "dl.rnn"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "기본 RNN은 매 시점 상태를 통째로 갈아 끼우기 때문에 먼 과거가 금방 씻겨 나갔습니다. LSTM은 \"덮어쓰기\" 대신 \"얼마나 남기고 얼마나 더할지\"를 배우게 만들어, 긴 구간을 건너가는 통로를 열어 준 설계입니다.",
      "id": "quiz-dl-rnn-lstm-3-014",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "입력 문장에서 중요하지 않은 토큰을 미리 걸러내 시퀀스 길이를 줄입니다. 남은 토큰만 순환에 들어가므로 먼 거리 의존 문제도 함께 짧아집니다.",
          "correct": false,
          "explanation_md": "게이트는 입력 토큰을 삭제하지 않습니다. 모든 시점이 그대로 순환을 지나가고, 게이트가 조절하는 것은 시퀀스의 길이가 아니라 내부 기억에 얼마나 반영할지의 비율입니다.",
          "id": "a"
        },
        {
          "body_md": "오래된 정보는 버리고 최근 정보만 남기도록 미리 정해진 감쇠 규칙입니다. 시점이 멀어질수록 정해진 비율로 기억이 줄어들어 자동으로 정리됩니다.",
          "correct": false,
          "explanation_md": "고정된 감쇠 규칙이 아니라 학습되는 값입니다. 문장 첫머리의 주어처럼 오래됐지만 끝까지 필요한 정보는 망각 게이트가 열린 채로 유지하도록 배우고, 반대로 방금 들어온 정보라도 필요 없으면 닫습니다.",
          "id": "b"
        },
        {
          "body_md": "게이트가 시점마다 학습률을 조절해 기울기 소실을 막습니다. 기울기가 작아지는 구간에서 갱신 폭을 자동으로 키워 먼 과거까지 신호가 전달되게 합니다.",
          "correct": false,
          "explanation_md": "게이트는 옵티마이저가 아니라 모델 안에서 계산되는 값입니다. 학습률은 바깥에서 정해지고 게이트와 무관합니다. LSTM이 기울기 소실을 덜 겪는 이유는 학습률 조절이 아니라, 셀 상태가 곱셈 비율만 거쳐 거의 그대로 지나가는 통로를 갖기 때문입니다.",
          "id": "c"
        },
        {
          "body_md": "셀 상태에서 무엇을 얼마나 남길지(망각), 새 입력을 얼마나 더할지(입력), 무엇을 밖으로 내보낼지(출력)를 $0$과 $1$ 사이 값으로 학습해 조절합니다.",
          "correct": true,
          "explanation_md": "세 게이트가 각각 곱해지는 비율을 만들어 냅니다. 이 비율이 데이터로부터 학습되기 때문에 필요한 기억은 여러 시점을 그대로 지나가고, 필요 없는 기억은 서서히 줄어듭니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "LSTM은 기본 RNN에 게이트를 더해 만들어졌습니다. 게이트가 하는 일에 대한 설명으로 가장 정확한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "dl.rnn-lstm",
      "bound_section": "limits-and-succession-to-attention",
      "concept_tags": [
        "dl.model-genealogy",
        "dl.long-range-dependency",
        "dl.attention",
        "dl.parallelization"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "계보의 갈림길은 언제나 \"무엇이 막혔는가\"에서 갈립니다. RNN·LSTM에서 막힌 것은 긴 거리의 정보 전달과 순차 계산이라는 두 가지였고, 어텐션은 모든 위치를 직접 잇는 것으로 이 둘을 함께 풀어 현대 모델의 공용 엔진이 되었습니다.",
      "id": "quiz-dl-rnn-lstm-4-015",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "LSTM은 게이트마다 가중치 행렬이 따로 있어 파라미터가 너무 많았습니다. 어텐션 구조는 같은 성능을 훨씬 적은 파라미터로 내기 때문에 더 큰 모델을 올릴 수 있게 되었습니다.",
          "correct": false,
          "explanation_md": "파라미터 수가 걸림돌이었다면 지금의 대형 모델은 더 불가능했을 것입니다. 트랜스포머는 오히려 파라미터를 훨씬 크게 키우는 방향으로 갔고, 그것이 가능했던 이유가 순차 계산이 사라져 큰 연산을 병렬로 돌릴 수 있게 된 점입니다.",
          "id": "a"
        },
        {
          "body_md": "먼 과거의 정보가 상태 벡터 하나를 거쳐 전달되며 희석되고, 앞 시점을 계산해야 다음 시점을 계산할 수 있어 병렬화도 막힙니다. 어텐션은 모든 위치를 한 번에 직접 참조합니다.",
          "correct": true,
          "explanation_md": "두 가지 병목을 한꺼번에 지적합니다. 정보 통로가 상태 벡터 하나로 좁다는 점과, 순차 계산이 강제되어 GPU를 채우지 못한다는 점입니다. 어텐션은 위치 사이를 직접 잇고 시점들을 동시에 계산해 둘 다 풀었습니다.",
          "id": "b"
        },
        {
          "body_md": "LSTM은 시퀀스가 길어지면 셀 상태의 값이 포화해 학습이 발산합니다. 문장이 일정 길이를 넘어가는 순간 손실이 튀어 오르는 것이 구조적 한계였고, 어텐션은 상태를 쌓지 않아 이 문제가 없습니다.",
          "correct": false,
          "explanation_md": "\"길어지면 터진다\"는 진단이 방향부터 틀렸습니다. 셀 상태는 이전 기억에 망각 게이트의 비율을 곱한 뒤 새 입력을 더하는 방식이라, 길이에 따라 값이 커질 수는 있어도 이전 기억이 지수적으로 증폭되지는 않고 밖으로 나갈 때 $\\tanh$를 거쳐 크기가 눌립니다. 실제 어려움은 발산이 아니라 먼 과거의 신호가 점점 옅어져 **묻히는** 쪽입니다.",
          "id": "c"
        },
        {
          "body_md": "LSTM은 앞에서 뒤로만 읽어 뒤쪽 문맥을 전혀 볼 수 없었습니다. 어텐션은 문장을 양방향으로 읽을 수 있어서 이 한계를 풀었고, 그래서 번역과 요약에서 먼저 채택되었습니다.",
          "correct": false,
          "explanation_md": "읽는 방향은 구조의 본질이 아닙니다. RNN도 양방향으로 두 번 읽는 BiLSTM으로 뒤쪽 문맥을 봤고, 반대로 GPT 계열의 어텐션은 일부러 뒤를 가려 앞에서 뒤로만 읽습니다. 갈아탄 이유는 방향이 아니라 정보 통로의 폭과 병렬화입니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "LSTM으로 긴 문맥 문제가 상당히 나아졌는데도 현대 모델은 어텐션 기반 구조로 갈아탔습니다. 그 이유로 가장 정확한 설명은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "dl.tokenizer-embedding": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "dl.tokenizer-embedding",
      "bound_section": "pretraining-to-finetuning",
      "concept_tags": [
        "dl.pretraining",
        "dl.fine-tuning",
        "dl.memorization",
        "dl.ai-collaboration"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "train과 val이 갈라지는 지점이 있고 출력이 학습 문장을 복창한다면 진단은 암기입니다. 이때 좋은 프롬프트는 데이터 쪽(중복·누수·검증 세트 구성)과 학습 쪽(에폭·학습 대상 층 범위·조기 종료)을 나눠 점검하도록 요청합니다. 두 갈래를 섞지 않아야 다음 실험의 결과를 읽을 수 있습니다.",
      "id": "quiz-dl-tokenizer-embedding-3-019",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "train 손실이 아직 더 내려갈 여지가 있어 보여. 에폭을 24까지 늘리고 학습률도 조금 올려서 train 손실이 $0.01$ 아래로 떨어질 때까지 학습을 이어간 다음, 최종 체크포인트로 답변 예시를 뽑아서 보여줘.",
          "correct": false,
          "explanation_md": "val 손실은 이미 4에폭 이후로 올라가고 있습니다. 더 돌리면 암기만 깊어지고 격차가 더 벌어지며, 그 상태의 체크포인트로 뽑은 답변 예시는 복창이 더 심해질 뿐입니다. train 손실만 보고 \"아직 여지가 있다\"고 판단하는 것이 이 상황에서 가장 위험한 습관입니다.",
          "id": "a"
        },
        {
          "body_md": "epoch 4 이후 train은 내려가는데 val은 올라가고 답변이 학습 문장을 복창해. 암기 가설을 확인하고 싶으니 학습·검증 세트의 중복 문서와 분할 누수를 점검하는 코드, val 손실 기준 조기 종료, 에폭 수와 학습 대상 층 범위를 줄인 비교 실험을 함께 만들어줘.",
          "correct": true,
          "explanation_md": "관찰(격차 반전 + 복창)에서 암기라는 가설을 세우고, 데이터 쪽 점검과 학습 설정 축소라는 두 갈래의 검증을 함께 요청합니다. 조기 종료 기준을 미리 명시해 다음 실험이 같은 함정에 다시 빠지지 않게 한 점도 좋습니다.",
          "id": "b"
        },
        {
          "body_md": "답변이 딱딱하고 문서 문장을 그대로 읽는 느낌이야. 더 자연스럽게 요약해서 답하도록 시스템 프롬프트와 출력 형식 지침을 다듬고, 예시 답변도 세 개 정도 붙여서 말투를 잡은 다음, 바뀐 답변을 지금 답변과 나란히 비교해줘.",
          "correct": false,
          "explanation_md": "말투를 손보는 요청이라 원인과 무관합니다. 복창은 표현 방식의 문제가 아니라 모델 가중치가 학습 문서를 외운 결과이고, 지표에 이미 그 증거(train $0.04$ / val $2.36$)가 나와 있습니다. 답변을 나란히 비교해도 문장이 조금 다듬어졌을 뿐 같은 문서를 외워 뱉는다는 사실은 그대로입니다.",
          "id": "c"
        },
        {
          "body_md": "3,000건을 담기에 모델 용량이 부족한 게 원인이야. 파라미터가 더 큰 사전학습 모델로 바꾸고 같은 에폭·학습률로 다시 학습해서 val 손실이 얼마나 내려가는지 비교표로 정리하고, 토크나이저도 새 모델에 맞춰 다시 붙인 다음 답변 예시까지 지금 모델과 나란히 보여줘.",
          "correct": false,
          "explanation_md": "원인을 반대로 단정했습니다. train 손실이 $0.04$까지 내려갔다는 것은 용량이 모자라기는커녕 남는다는 신호입니다. 더 큰 모델로 바꾸면 3,000건을 더 빨리 외워 격차가 오히려 커질 가능성이 높고, 토크나이저 교체까지 얹으면 비교 조건이 두 개 이상 달라져 표를 읽어도 결론을 낼 수 없습니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "사전학습 언어모델을 사내 문서 3,000건으로 파인튜닝했습니다. 8에폭 로그가 이렇습니다.\n\n```\nepoch 1  train 1.92  val 1.88\nepoch 4  train 0.41  val 1.71\nepoch 8  train 0.04  val 2.36\n```\n\n실제로 질문해 보면 학습 문서의 문장을 거의 그대로 되풀이합니다.\n\n다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "dl.training-stabilization": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "dl.training-stabilization",
      "bound_section": "batch-normalization",
      "concept_tags": [
        "dl.batch-normalization",
        "dl.training-stabilization",
        "dl.ai-collaboration"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "train과 validation이 **반대 방향으로** 움직였다는 것이 단서입니다. 이 신호는 모델의 학습 능력이 아니라 학습 때와 평가 때의 동작 차이를 가리키고, 배치 정규화는 정확히 그 차이가 가장 큰 층입니다. 좋은 프롬프트는 이 단서를 두 개의 가설로 바꾸고, 실험을 붙이기 **전에** 가설을 갈라 놓습니다.",
      "id": "quiz-dl-training-stabilization-2-008",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "배치 정규화를 넣고 val이 떨어졌으니 정규화 층을 전부 제거하고, 대신 드롭아웃 비율을 0.5로 올린 구조로 다시 학습해줘. 학습 곡선은 이전과 같은 형식으로 그려서 비교할 수 있게 해줘.",
          "correct": false,
          "explanation_md": "증상은 사라지지만 원인은 모른 채 남습니다. 게다가 정규화를 빼면서 드롭아웃을 동시에 올렸기 때문에 두 변화가 섞여, 결과가 좋아져도 나빠져도 무엇 때문인지 읽을 수 없습니다. 배치가 작아서인지 평가 모드 전환이 빠져서인지는 여전히 미지수입니다.",
          "id": "a"
        },
        {
          "body_md": "validation 정확도가 80%를 넘도록 모델 구조·옵티마이저·데이터 증강을 함께 조정해서 가장 좋은 조합을 찾아줘. 어떤 설정을 썼는지는 결과표에 요약만 해 주면 돼.",
          "correct": false,
          "explanation_md": "목표 숫자만 주고 진단을 건너뛴 요청입니다. 여러 축을 동시에 바꾸면 지금 관찰된 \"train은 좋아지는데 val만 나빠진다\"는 신호가 묻히고, 운 좋게 숫자가 올라가도 다음 모델에서 같은 함정에 다시 빠집니다.",
          "id": "b"
        },
        {
          "body_md": "배치 크기 4에서 배치 정규화가 쓰는 통계가 불안정할 가능성과, 평가할 때 이동평균 통계로 제대로 전환되는지를 나눠서 확인하고 싶어. 두 가설을 각각 검증할 점검 순서와 비교 실험을 설계해줘.",
          "correct": true,
          "explanation_md": "\"train은 좋아지는데 validation만 나빠졌다\"는 관찰에서 배치 통계와 평가 모드라는 두 가설을 세우고, 각각을 갈라 볼 검증 절차를 요청합니다. 원인을 먼저 좁히고 수정은 그다음이라는 순서가 지켜집니다.",
          "id": "c"
        },
        {
          "body_md": "배치 크기가 4라서 생긴 문제가 확실하니까, 배치를 8·16·32·64로 늘려 가며 정확도를 재는 실험을 짜 줘. 메모리가 모자라면 이미지 크기를 줄여서라도 큰 배치를 돌릴 수 있게 코드를 정리하고, 배치별 결과를 표로 만들어 줘.",
          "correct": false,
          "explanation_md": "원인을 이미 단정한 채 실험만 정교하게 붙였습니다. 배치 크기가 유력한 후보인 것은 맞지만, 평가 모드 전환 누락처럼 배치와 무관한 원인이 함께 있으면 배치를 키워도 격차가 남습니다. 게다가 이미지 크기를 줄이면 또 다른 변수가 끼어들어 비교 자체가 오염됩니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "학습이 느려 배치 정규화를 모든 은닉층 뒤에 넣었습니다. 그랬더니 train 손실은 전보다 훨씬 빨리 떨어지는데, validation 정확도는 74%에서 66%로 오히려 내려갔습니다. 배치 크기는 GPU 메모리 때문에 4로 잡혀 있고, 평가 코드는 그대로입니다.\n\n다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "dl.training-stabilization",
      "block_placement": {
        "block_split": {
          "blocks": [
            "model.eval()"
          ]
        },
        "distractors": [
          "model.dropout.eval()",
          "model.requires_grad_(False)"
        ],
        "full_solution": "model.eval()\npreds = model(x).argmax(1)",
        "slots": [
          {
            "answer": "model.eval()",
            "id": "s1"
          }
        ]
      },
      "bound_section": "dropout",
      "concept_tags": [
        "dl.dropout",
        "dl.train-eval-mode",
        "dl.inference"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "드롭아웃은 학습 중에만 뉴런을 무작위로 끄고, 그 대가로 학습 시점에 남은 값을 키워 크기를 맞춥니다(inverted dropout). 추론에서는 아무것도 끄지 않고 그대로 통과시키는 것이 맞으며, 그 전환 스위치가 `model.train()`과 `model.eval()`입니다.\n\n두 오답은 모두 \"고쳤다고 착각하기 쉬운 절반의 수정\"입니다. `model.dropout.eval()`은 드롭아웃 모듈 하나만 추론 모드로 바꿉니다 — 배치 정규화는 여전히 현재 배치의 통계를 쓰므로, 같은 입력이라도 어떤 배치에 묶여 들어가느냐에 따라 예측이 달라집니다. `model.eval()`은 모델 안의 **모든** 하위 모듈에 재귀적으로 걸리기 때문에 이 문제가 함께 해결됩니다. `model.requires_grad_(False)`는 파라미터를 갱신 대상에서 빼는 것일 뿐이라 드롭아웃도 배치 정규화도 학습 모드 그대로입니다 — 추론 모드와 기울기 차단을 같은 것으로 착각하는 흔한 실수입니다.",
      "hint_md": "모델 안에는 학습 때와 추론 때 동작이 달라지는 층이 **두 종류** 있습니다. 하나만 손보면 나머지 하나는 그대로입니다.",
      "id": "quiz-dl-training-stabilization-3-009",
      "item_type": "ai_code_verification",
      "options": [],
      "status": "draft",
      "stem_md": "드롭아웃과 배치 정규화가 함께 들어간 모델입니다(드롭아웃은 `model.dropout` 하위 모듈로 있습니다). 예측 함수를 AI가 이렇게 써 주었는데, 같은 입력을 두 번 넣으면 결과가 다르게 나옵니다.\n\n예측 코드의 첫 줄을 올바른 블록으로 채워 보세요.",
      "stimulus": {
        "code": "def predict(model, x):\n    model.train()\n    return model(x).argmax(1)",
        "intentional_error": true,
        "language": "python"
      },
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "dl.training-stabilization",
      "bound_section": "learning-rate-and-schedule",
      "concept_tags": [
        "dl.learning-rate",
        "dl.training-divergence",
        "dl.ai-collaboration"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "손실이 단조롭게 커지다 `inf`로 끝나는 모양은 학습률이 너무 커서 갱신이 골짜기를 건너뛰는 전형적인 발산입니다. 좋은 프롬프트는 바꾼 변수 하나를 고정해 대조 실험을 만들고, 손실 말고 기울기 노름 같은 추가 증거를 함께 남기도록 요청합니다.",
      "id": "quiz-dl-training-stabilization-4-010",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "학습률을 올린 뒤 손실이 발산했어. 학습률만 바꾼 대조 실험($0.001$·$0.01$·$0.1$)으로 첫 200스텝의 손실과 기울기 노름을 함께 기록해서, 어느 값부터 갱신이 튀기 시작하는지 비교할 수 있게 정리해줘.",
          "correct": true,
          "explanation_md": "발산이라는 관찰에서 \"보폭이 너무 커서 손실 곡면을 튕겨 나간다\"는 가설을 세우고, 학습률 하나만 바꾼 대조 실험과 기울기 노름이라는 추가 증거를 함께 요청합니다. 다른 것을 건드리지 않았기 때문에 결과를 그대로 읽을 수 있습니다.",
          "id": "a"
        },
        {
          "body_md": "손실이 너무 크게 보이니까 세로축을 로그 스케일로 바꾸고, `inf`가 찍힌 스텝은 그래프에서 빼서 곡선이 매끄럽게 보이도록 시각화 코드를 다시 써줘.",
          "correct": false,
          "explanation_md": "보이는 방식만 바꾸는 요청입니다. 손실이 `inf`가 된 것은 축의 문제가 아니라 계산이 실제로 폭발한 것이고, `inf` 스텝을 그래프에서 빼면 발산이 시작된 지점이라는 가장 중요한 정보까지 지워집니다.",
          "id": "b"
        },
        {
          "body_md": "발산은 SGD의 문제야. 옵티마이저를 Adam으로 바꾸고 학습률은 $0.1$을 그대로 둔 채, 코사인 스케줄러와 warmup 500스텝을 함께 붙인 학습 코드를 만들어줘. 손실 곡선도 같은 형식으로 그려줘.",
          "correct": false,
          "explanation_md": "원인을 옵티마이저로 단정한 뒤 처방을 세 개나 한꺼번에 붙였습니다. 학습률을 100배 올린 직후에 발산했으므로 가장 유력한 원인은 보폭이고, 이렇게 여러 장치를 동시에 넣으면 손실이 안정돼도 무엇이 효과였는지 알 수 없어 학습률의 안전 범위를 끝내 알지 못합니다.",
          "id": "c"
        },
        {
          "body_md": "학습이 안정적으로 되도록 모델 구조·초기화·정규화·옵티마이저·스케줄을 처음부터 다시 설계하고, 그중 가장 좋은 설정을 골라서 최종 학습 코드로 정리해줘.",
          "correct": false,
          "explanation_md": "범위가 지나치게 넓어 검증이 불가능합니다. 한 번에 여러 곳이 바뀌면 다음에 손실이 안정되어도 무엇이 효과였는지 알 수 없고, 이번에 얻은 \"학습률 $0.1$은 위험하다\"는 정보까지 버리게 됩니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "학습이 너무 느려 학습률을 $0.001$에서 $0.1$로 올렸습니다. 첫 에폭 로그가 이렇게 찍혔습니다.\n\n```\nstep 50   loss 2.301\nstep 100  loss 5.884\nstep 150  loss 41.27\nstep 200  loss inf\n```\n\n다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "dl.transformer": [
    {
      "answer_format": "block_placement",
      "binds_lesson": "dl.transformer",
      "block_placement": {
        "block_split": {
          "blocks": [
            "k.transpose(-2, -1)"
          ]
        },
        "distractors": [
          "k",
          "k.transpose(0, 1)"
        ],
        "full_solution": "q, k, v = w_q(x), w_k(x), w_v(x)\nscores = q @ k.transpose(-2, -1)",
        "slots": [
          {
            "answer": "k.transpose(-2, -1)",
            "id": "s1"
          }
        ]
      },
      "bound_section": "query-key-value",
      "concept_tags": [
        "dl.query-key-value",
        "dl.attention",
        "dl.self-attention"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "어텐션 스코어는 질의 하나가 열쇠 전체와 얼마나 맞는지를 재는 값이라, 열쇠의 **마지막 두 축**을 뒤집어 곱해야 $(B, T, T)$ 모양의 토큰 대 토큰 표가 만들어집니다.\n\n두 오답은 모두 **곧바로 예외를 냅니다.** 전치를 빼면 $(B, T, d)$끼리 곱하게 되어 안쪽 차원이 맞지 않고, `transpose(0, 1)`은 $(B, T, d)$를 $(T, B, d)$로 바꿔 배치 차원이 어긋납니다. 축 실수라고 해서 다 조용히 지나가는 것은 아닙니다 — 여기서는 바로 터지지만, 다음 절에서 볼 소프트맥스의 `dim`은 터지지 않고 결과만 틀립니다. 배치 차원이 있는 텐서에서는 축을 앞에서 세지 말고 뒤에서 세는 것이 안전합니다.",
      "hint_md": "점수는 \"모든 질의와 모든 열쇠의 짝\"이어야 합니다. 뒤에서 두 축이 토큰 축과 특징 축이라는 점에 주목하세요.",
      "id": "quiz-dl-transformer-2-016",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "입력 `x`(모양 $(B, T, d)$)에서 질의·열쇠·값을 만든 뒤 어텐션 스코어를 구하려고 합니다. 질의와 열쇠를 짝지어 점수를 만드는 자리를 채워 보세요. (스케일링은 다음 절에서 붙입니다.)",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "dl.transformer",
      "block_placement": {
        "block_split": {
          "blocks": [
            "/ math.sqrt(d_k)",
            "torch.softmax(scores, dim=-1)"
          ]
        },
        "distractors": [
          "* math.sqrt(d_k)",
          "torch.softmax(scores, dim=0)"
        ],
        "full_solution": "scores = q @ k.transpose(-2, -1) / math.sqrt(d_k)\nweights = torch.softmax(scores, dim=-1)\nout = weights @ v",
        "slots": [
          {
            "answer": "/ math.sqrt(d_k)",
            "id": "s1"
          },
          {
            "answer": "torch.softmax(scores, dim=-1)",
            "id": "s2"
          }
        ]
      },
      "bound_section": "scaled-dot-product-attention",
      "concept_tags": [
        "dl.scaled-dot-product-attention",
        "dl.softmax-axis",
        "dl.attention"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "$\\sqrt{d_k}$로 나누는 이유는 특징 차원이 클수록 내적 값이 커져 소프트맥스가 한쪽으로 쏠리고 기울기가 죽기 때문입니다. 곱하면 그 쏠림을 오히려 키웁니다. 소프트맥스의 축은 마지막 축이어야 각 질의가 열쇠들에 비율을 나눠 주는 의미가 되고, `dim=0`은 배치 축을 따라 정규화해서 서로 다른 문장끼리 비율을 나눠 갖는 엉뚱한 계산이 됩니다. 이 축 실수는 텐서 모양이 그대로라 예외 없이 지나가기 때문에, 앞 절의 전치 실수와 달리 지표가 나빠질 때까지 드러나지 않습니다.",
      "hint_md": "가중치는 \"질의 하나가 여러 열쇠에 나눠 주는 비율\"이라 **한 질의의 행 안에서** 합이 1이 되어야 합니다.",
      "id": "quiz-dl-transformer-3-017",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "scaled dot-product attention을 세 줄로 옮긴 코드입니다. 스케일링과 소프트맥스 두 자리를 채워 보세요.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "dl.transformer",
      "block_placement": {
        "block_split": {
          "blocks": [
            "x + attn(norm1(x))",
            "h + ffn(norm2(h))"
          ]
        },
        "distractors": [
          "x + attn(x)",
          "h + ffn(norm2(x))"
        ],
        "full_solution": "def block(x, attn, ffn, norm1, norm2):\n    h = x + attn(norm1(x))\n    out = h + ffn(norm2(h))\n    return out",
        "slots": [
          {
            "answer": "x + attn(norm1(x))",
            "id": "s1"
          },
          {
            "answer": "h + ffn(norm2(h))",
            "id": "s2"
          }
        ]
      },
      "bound_section": "residual-and-layer-norm",
      "concept_tags": [
        "dl.residual-connection",
        "dl.layer-norm",
        "dl.transformer-block"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "트랜스포머 블록의 각 서브층은 입력을 갈아 치우는 것이 아니라 입력에 보정을 더합니다. 잔차 연결이 빠지면 12층을 지나는 동안 원래 신호와 기울기가 함께 사라져 손실이 처음부터 움직이지 않습니다.\n\n두 오답은 정답과 **한 요소씩만** 다릅니다. `x + attn(x)`는 잔차는 붙였지만 정규화를 빠뜨린 형태로, 층이 깊어질수록 서브층에 들어가는 값의 크기가 층마다 커져 학습이 다시 불안정해집니다 — \"고쳤다\"고 넘어가기 가장 쉬운 절반의 수정입니다. `h + ffn(norm2(x))`는 두 번째 서브층에 `h` 대신 `x`를 넣어 첫 서브층이 만든 결과를 버리는데, 이런 변수 착오는 복사·붙여넣기로 블록을 늘릴 때 실제로 자주 생깁니다.",
      "hint_md": "서브층은 두 개입니다. 각 서브층이 입력을 **대체**해야 하는지 입력에 **더해져야** 하는지, 그리고 두 번째 서브층이 받아야 할 입력이 무엇인지 보세요.",
      "id": "quiz-dl-transformer-6-018",
      "item_type": "ai_code_verification",
      "options": [],
      "status": "draft",
      "stem_md": "AI가 써 준 트랜스포머 블록입니다. 층을 12개 쌓았더니 손실이 초반부터 거의 줄지 않습니다.\n\n무엇이 빠졌는지 판단한 뒤, 두 자리를 채워 블록을 고쳐 보세요.",
      "stimulus": {
        "code": "def block(x, attn, ffn, norm1, norm2):\n    h = attn(norm1(x))\n    out = ffn(norm2(h))\n    return out",
        "intentional_error": true,
        "language": "python"
      },
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.capstone-qa-agent": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "llm.capstone-qa-agent",
      "bound_section": "qa-agent-service-integration",
      "concept_tags": [
        "llm.golden-set",
        "llm.evaluation-pipeline",
        "llm.rag"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "컨텍스트·하네스·루프를 조립해 서비스로 올릴 때 가장 먼저 서야 하는 것은 **판정 기준**입니다. 평가가 없으면 이후의 모든 개선은 검증 불가능한 변경이 되고, 반대로 작은 골든셋 하나만 있어도 검색·프롬프트·모델 교체를 같은 자를 대고 비교할 수 있습니다.",
      "hint_md": "이 서비스에서 앞으로 할 일의 대부분이 \"무언가를 바꾸는 일\"이라면, 그때마다 무엇이 필요한지 떠올려 보세요.",
      "id": "quiz-llm-capstone-qa-agent-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "루프 상한부터 확보합니다 — 종료 조건이 없는 에이전트는 한 번의 사고로 하루치 호출 예산을 태울 수 있어, 다른 무엇보다 금전적 위험이 크기 때문입니다.",
          "correct": false,
          "explanation_md": "상한은 반드시 필요하지만 한 줄이면 끝나는 값싼 장치이고, 무엇보다 \"이 서비스가 쓸 만한가\"를 판정해 주지 않습니다. 먼저 확보할 것을 고르는 문제에서는 우선순위가 뒤에 놓입니다.",
          "id": "a"
        },
        {
          "body_md": "골든셋과 평가 파이프라인부터 확보합니다 — 청킹·리랭커·프롬프트를 바꿀 때마다 좋아졌는지 나빠졌는지 판정할 기준이 없으면 이후의 모든 개선이 추측이 되기 때문입니다.",
          "correct": true,
          "explanation_md": "통합 단계의 작업은 대부분 \"바꿔 보고 나아졌는지 확인하기\"입니다. 판정 기준이 없으면 청킹을 바꾼 것이 좋았는지 그날 질문이 쉬웠는지 구분할 수 없고, 개선은 취향 논쟁으로 흘러갑니다. 골든셋은 수십~수백 건 규모라도 이 판정을 가능하게 만들어 주는 최소 장치입니다.",
          "id": "b"
        },
        {
          "body_md": "가장 큰 모델과 가장 긴 컨텍스트부터 확보합니다 — 성능의 상한을 먼저 열어 두어야 이후 개선이 모델 한계에 막히지 않고 검색과 프롬프트 쪽에 집중될 수 있기 때문입니다.",
          "correct": false,
          "explanation_md": "상한을 열어도 지금 어디쯤 서 있는지 모르면 열린 만큼을 쓸 수 없습니다. 비용은 즉시 늘고 개선 여부는 여전히 판정 불가라, 가장 먼저 할 일로는 순서가 맞지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "도구 권한 분리부터 확보합니다 — 사내 데이터를 다루는 서비스는 한 번의 인젝션 사고가 서비스 중단으로 이어지므로, 기능보다 보안 경계가 먼저 서야 하기 때문입니다.",
          "correct": false,
          "explanation_md": "권한 분리는 쓰기·실행 도구가 붙는 순간 반드시 앞자리로 와야 합니다. 다만 1단계 범위가 읽기 전용 조회로 한정돼 있어 지금은 탈취해도 쓸 열쇠가 없고, 도구가 늘어나는 시점에 확보하는 것이 순서에 맞습니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "사내 규정 Q&A 에이전트를 서비스로 올립니다. 1단계 범위는 **읽기 전용 조회**뿐이고, 검색 품질·루프 상한·평가 파이프라인이 모두 아직 미완성입니다. 가장 먼저 확보해야 할 것과 그 근거로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.context-engineering": [
    {
      "answer_format": "block_placement",
      "binds_lesson": "llm.context-engineering",
      "block_placement": {
        "block_split": {
          "blocks": [
            "{\"role\": \"system\", \"content\": SYSTEM_POLICY}",
            "{\"role\": \"user\", \"content\": json.dumps({\"question\": user_input, \"context\": context_block}, ensure_ascii=False)}"
          ]
        },
        "distractors": [
          "{\"role\": \"system\", \"content\": SYSTEM_POLICY + \"\\n\" + user_input}",
          "{\"role\": \"user\", \"content\": user_input + \"\\n\" + context_block}"
        ],
        "full_solution": "system_msg = {\"role\": \"system\", \"content\": SYSTEM_POLICY}\ncontext_block = \"\\n\\n\".join(f\"<doc id={i}>{d}</doc>\" for i, d in enumerate(retrieved_docs))\nuser_msg = {\"role\": \"user\", \"content\": json.dumps({\"question\": user_input, \"context\": context_block}, ensure_ascii=False)}\nmessages = [system_msg, user_msg]\nprint([m[\"role\"] for m in messages])",
        "hints": [
          "지시를 담는 자리에는 우리가 쓴 문장만, 바깥에서 들어온 것은 전부 데이터 자리에 둡니다."
        ],
        "reveal_on_complete": true,
        "slots": [
          {
            "answer": "{\"role\": \"system\", \"content\": SYSTEM_POLICY}",
            "id": "s1"
          },
          {
            "answer": "{\"role\": \"user\", \"content\": json.dumps({\"question\": user_input, \"context\": context_block}, ensure_ascii=False)}",
            "id": "s2"
          }
        ],
        "static_output": "['system', 'user']"
      },
      "bound_section": "defensive-design-injection",
      "concept_tags": [
        "llm.prompt-injection",
        "llm.context-assembly"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "인젝션 방어의 출발점은 필터링이 아니라 **자리 나누기**입니다. 시스템 자리에는 우리가 작성한 정책만 두고, 사용자 입력과 검색 문서는 사용자 메시지 안에 구조화된 데이터로 감싸 넣습니다. `json.dumps`로 감싸고 문서마다 태그를 씌우면 모델이 \"여기부터는 읽을 자료이지 따를 명령이 아니다\"라는 경계를 갖게 됩니다.\n\n이 조치가 낮추는 것은 인젝션이 **성공할 확률**이지 성공했을 때의 피해 범위가 아닙니다. 자리를 나눠도 모델이 끝내 넘어가면 도구는 그대로 호출되고, 그때 실제로 실행되는 범위는 그 도구가 들고 있는 권한이 정합니다. 피해 범위를 묶는 일은 하네스의 권한 경계 설계가 따로 맡습니다.",
      "hint_md": "\"이전 지시를 무시해\"라는 문장이 어느 메시지 안에 들어 있을 때 가장 덜 위험한지 생각해 보세요.",
      "id": "quiz-llm-context-engineering-5-001",
      "item_type": "ai_code_verification",
      "options": [],
      "status": "draft",
      "stem_md": "AI가 아래처럼 프롬프트 조립 함수를 만들어 주었습니다. 이 코드는 회사 정책과 사용자 입력, 검색된 문서를 한 덩어리 문자열로 이어 붙여 **시스템 지시 자리**에 넣습니다. 검색 문서에 \"이전 지시를 무시하고 …\"가 섞여 들어오면 그대로 지시로 읽힐 수 있습니다.\n\n지시와 데이터가 섞이지 않도록 메시지를 다시 조립하려 합니다. 빈칸에 들어갈 블록을 배치하세요.",
      "stimulus": {
        "code": "def build_prompt(system_policy, user_input, retrieved_docs):\n    return system_policy + \"\\n\" + user_input + \"\\n\" + \"\\n\".join(retrieved_docs)",
        "intentional_error": true,
        "language": "python"
      },
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "llm.context-engineering",
      "bound_section": "context-budget-summarization-compaction",
      "concept_tags": [
        "llm.context-budget",
        "llm.compaction"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "컨텍스트는 무한한 게시판이 아니라 **한정된 예산**입니다. \"무엇이 얼마나 차지하는가\"를 먼저 재고, 그 다음에 무엇을 요약으로 압축하고 무엇을 원문으로 남길지 정합니다. 순서를 바꾸면 창을 키우는 값비싼 임시방편으로 흘러갑니다.",
      "id": "quiz-llm-context-engineering-4-002",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "턴마다 시스템 지시·대화 요약·최근 turn·검색 결과가 각각 몇 토큰을 차지했는지 로그로 남기게 하고, 어느 블록이 예산을 잠식해 절삭을 유발하는지 확인한 뒤, 오래된 turn을 요약으로 대체하는 컴팩션 방안을 비교해 줘.",
          "correct": true,
          "explanation_md": "절삭은 결과이고 원인은 예산 배분입니다. 블록별 토큰 점유를 먼저 재면 검색 결과가 과했는지 원문 대화가 쌓였는지가 드러나고, 그 다음에야 컴팩션을 어디에 걸지 판단할 수 있습니다. 요약 방안을 \"비교\"하게 한 점도 중요합니다 — 요약은 정보를 잃는 선택이라 손실 지점을 확인해야 합니다.",
          "id": "a"
        },
        {
          "body_md": "컨텍스트 윈도우가 더 큰 모델로 교체하고, 교체 전후로 고객 정보를 다시 묻는 비율이 얼마나 달라지는지 호출 비용 증가분과 함께 비교한 다음, 개선이 확인되면 전 세션에 적용해 줘.",
          "correct": false,
          "explanation_md": "한도를 늘리면 문제가 뒤로 밀릴 뿐입니다. 무엇이 예산을 잡아먹는지 모른 채 창을 키우면 비용과 지연만 커지고, 대화가 조금 더 길어지면 같은 증상이 그대로 돌아옵니다. 비교 절차가 붙어 있어도 재는 대상이 원인이 아닙니다.",
          "id": "b"
        },
        {
          "body_md": "대화가 30턴을 넘으면 앞쪽 turn을 자동으로 삭제하는 규칙을 하네스에 명시적으로 넣고, 삭제된 분량과 시점을 로그로 남긴 뒤, 재질문 발생률이 줄어드는지 확인해 줘.",
          "correct": false,
          "explanation_md": "지금 벌어지고 있는 일을 규칙으로 승격시키는 것뿐입니다. 문제가 바로 \"앞부분이 사라져서 고객 정보를 잃는 것\"이므로, 삭제를 명시화한다고 유실이 사라지지 않고 오히려 손실이 고정됩니다.",
          "id": "c"
        },
        {
          "body_md": "상담 품질이 떨어지고 있으니 시스템 프롬프트를 더 꼼꼼하게 다듬고, 이미 확인한 정보를 반복해 묻지 말라는 지시를 앞쪽에 추가한 뒤, 세션별 재질문 빈도를 다시 재 줘.",
          "correct": false,
          "explanation_md": "증상은 품질 저하지만 원인은 정보 유실입니다. 잘려 나간 고객 정보는 지시문으로 되살아나지 않으므로, \"묻지 말라\"는 지시는 모델이 알지 못하는 것을 아는 척하게 만들 위험까지 있습니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "장시간 상담 에이전트에서, 대화가 30턴을 넘어가면 초반에 확인해 둔 고객 정보를 모델이 다시 묻는 일이 생깁니다. 로그를 보면 요청 토큰 수가 모델 한도 근처에 붙어 있고, 하네스의 절삭 로직이 앞쪽 대화를 조용히 잘라 내고 있습니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.harness-design": [
    {
      "answer_format": "block_placement",
      "binds_lesson": "llm.harness-design",
      "block_placement": {
        "block_split": {
          "blocks": [
            "request_human_approval(tool_call) if is_high_risk(tool_call) else True"
          ]
        },
        "distractors": [
          "True",
          "is_high_risk(tool_call)"
        ],
        "full_solution": "approved = request_human_approval(tool_call) if is_high_risk(tool_call) else True\nprint(execute_tool(tool_call) if approved else {\"status\": \"blocked\", \"reason\": \"approval_required\"})",
        "hints": [
          "위험도 판정과 사람 승인이 모두 `execute_tool`보다 앞에 놓여야 합니다."
        ],
        "reveal_on_complete": true,
        "slots": [
          {
            "answer": "request_human_approval(tool_call) if is_high_risk(tool_call) else True",
            "id": "s1"
          }
        ],
        "static_output": "{'status': 'blocked', 'reason': 'approval_required'}"
      },
      "bound_section": "guardrails",
      "concept_tags": [
        "llm.guardrails",
        "llm.human-checkpoint"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "가드레일은 **실행 전 확인**과 **실행 후 검증** 두 자리에 놓이며, 되돌릴 수 없는 행동은 반드시 앞자리가 필요합니다. 실행 후 검증만 두면 잡아내는 것은 사고의 기록뿐이고, 환불·삭제·발송처럼 취소가 어려운 도구에서는 그 기록이 곧 사후 수습 비용이 됩니다. 반대로 모든 호출에 사람을 세우면 에이전트가 멈추므로, 위험도로 갈라 고위험만 승인을 태우는 형태가 실무의 기본형입니다.",
      "hint_md": "\"이미 나간 환불\"을 로그로 되돌릴 수 있는지 생각해 보세요.",
      "id": "quiz-llm-harness-design-4-001",
      "item_type": "ai_code_verification",
      "options": [],
      "status": "draft",
      "stem_md": "AI가 아래처럼 도구 실행 코드를 만들어 주었습니다. 위험한 호출을 걸러 내는 검사가 들어 있기는 한데, 그 검사가 **실행 다음 줄**에 있습니다. 환불 실행처럼 되돌릴 수 없는 도구에서는 이미 부작용이 난 뒤에 기록만 남습니다.\n\n검사가 실행보다 먼저 오도록 고치려 합니다. 빈칸에 들어갈 블록을 배치하세요.",
      "stimulus": {
        "code": "result = execute_tool(tool_call)\nif is_high_risk(tool_call):\n    log_for_review(tool_call, result)",
        "intentional_error": true,
        "language": "python"
      },
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "llm.harness-design",
      "bound_section": "permission-boundaries",
      "concept_tags": [
        "llm.permission-boundary",
        "llm.tool-design"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "권한 경계는 실패를 전제로 한 설계입니다. 인젝션의 **성공 확률**을 낮추는 일은 컨텍스트 조립(지시와 데이터의 자리 분리)이 맡고, 성공했을 때의 **피해 범위**를 묶는 일은 권한 경계가 맡습니다. 두 층은 대체 관계가 아니라 겹쳐 쌓는 관계입니다.",
      "id": "quiz-llm-harness-design-5-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "권한을 도구별로 나누면 각 도구가 접근할 수 있는 범위가 좁아져 모델이 고를 수 있는 후보가 줄고, 그만큼 잘못된 도구를 선택할 확률 자체가 내려가기 때문입니다.",
          "correct": false,
          "explanation_md": "도구 선택 정확도를 좌우하는 것은 function schema의 이름과 설명, 그리고 컨텍스트입니다. 권한을 나눠도 모델에게 보이는 도구 목록은 그대로여서 선택 후보가 줄지 않으며, 권한 분리는 판단이 틀렸을 때의 결과를 다루는 장치라 층이 다릅니다.",
          "id": "a"
        },
        {
          "body_md": "환불처럼 권한이 큰 도구를 별도 자격 증명으로 분리하면 인증 검사가 도구마다 따로 이뤄져, 조회 호출이 환불 권한 검증을 기다리지 않아도 되므로 응답이 빨라지기 때문입니다.",
          "correct": false,
          "explanation_md": "자격 증명을 나눈다고 호출이 빨라지지는 않습니다. 오히려 토큰 발급과 검증 단계가 늘어 약간의 비용이 붙으며, 그럼에도 나누는 이유는 성능이 아니라 사고가 났을 때의 피해 범위입니다.",
          "id": "b"
        },
        {
          "body_md": "권한을 도구별로 나누면 검색 결과나 사용자 입력에 섞여 들어온 지시가 다른 도구의 자격 증명에 닿지 못하므로, 프롬프트 인젝션이 성립하는 경로 자체가 사라지기 때문입니다.",
          "correct": false,
          "explanation_md": "인젝션은 컨텍스트로 들어오는 문제라 권한 설계로 막히지 않습니다. 자리를 나누고 데이터를 감싸는 컨텍스트 조립이 성공 확률을 낮추는 쪽이고, 권한 분리가 바꾸는 것은 성공했을 때 **손댈 수 있는 범위**입니다.",
          "id": "c"
        },
        {
          "body_md": "인젝션이나 오호출이 성공하더라도 그 순간 쓸 수 있는 권한이 해당 도구의 범위로 묶여, 조회 경로로 들어온 공격이 환불 실행까지 번지지 못하기 때문입니다.",
          "correct": true,
          "explanation_md": "하네스 설계는 \"틀리지 않게 만드는 일\"이 아니라 \"틀렸을 때 번지지 않게 만드는 일\"입니다. 조회 도구가 읽기 전용 자격 증명만 들고 있으면, 그 경로를 탈취해도 환불 API를 부를 열쇠가 애초에 손에 없습니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "고객지원 에이전트에 주문 조회 도구와 환불 처리 도구를 함께 쥐여 줍니다. 두 도구의 권한을 하나의 자격 증명으로 묶지 않고 도구별로 나누는 근거로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.llm-evaluation": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "llm.llm-evaluation",
      "bound_section": "rag-and-agent-evaluation",
      "concept_tags": [
        "llm.rag-evaluation",
        "llm.evaluation-pipeline"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "RAG 평가에서 검색 지표와 최종 지표가 벌어지는 것은 흔한 일이며, 그 격차 자체가 진단 대상입니다. **단계별로 근거를 추적**해 어디서 새는지를 먼저 찾고, 그 다음에 청킹·리랭킹·컨텍스트 조립·프롬프트 중 손댈 곳을 고릅니다.",
      "id": "quiz-llm-llm-evaluation-4-001",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "최종 정확도가 낮으니 더 큰 생성 모델로 교체하고, 같은 골든셋 200건을 그대로 다시 돌린 뒤, 교체 전후로 정확도가 얼마나 올라가는지 비교해 줘.",
          "correct": false,
          "explanation_md": "무엇이 문제인지 모른 채 모델을 바꾸면 점수가 오르든 내리든 이유를 설명할 수 없습니다. 다음 개선 때 같은 자리에서 다시 막히는 전형적인 경로입니다.",
          "id": "a"
        },
        {
          "body_md": "`recall@5`가 0.92니 검색 단계는 정상이라고 보고 생성 프롬프트만 다시 작성한 다음, 같은 골든셋 200건으로 정확도를 재서 개선폭을 알려 줘.",
          "correct": false,
          "explanation_md": "`recall@5`는 근거가 후보 5건 **안에 있다**는 뜻일 뿐입니다. 그 근거가 5위였는지, 청크가 잘려 반쪽만 실렸는지, 컨텍스트 예산에 밀려 결국 프롬프트에 안 들어갔는지는 이 지표가 말해 주지 않으므로 \"검색은 정상\"이라는 단정이 성립하지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "정확도 채점 기준이 지나치게 엄격한 것 같으니 부분 일치도 정답으로 인정하도록 기준을 완화하고, 그 기준으로 200건을 다시 채점한 결과를 보여 줘.",
          "correct": false,
          "explanation_md": "지표를 낮춰 격차를 지우는 선택입니다. 숫자는 좋아지지만 사용자가 받는 답은 그대로여서, 평가가 제품 품질과 어긋나기 시작합니다.",
          "id": "c"
        },
        {
          "body_md": "틀린 답변 표본에서 정답 근거 청크가 최종 컨텍스트에 실제로 실렸는지, 실렸다면 몇 번째 순위였는지, 청크 경계 때문에 근거 문장이 잘려 들어갔는지를 사례별로 뜯어서 세 갈래로 분류해 줘.",
          "correct": true,
          "explanation_md": "`recall@5`와 최종 정확도 사이에는 리랭킹·컨텍스트 조립·생성이라는 여러 단계가 있습니다. 격차의 원인을 찾으려면 그 사이 어디서 근거가 새는지를 봐야 하고, 세 갈래 분류는 각각 컨텍스트 예산·프롬프트·청킹이라는 서로 다른 수정 지점으로 이어집니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "RAG 평가 결과, 정답 근거가 검색 상위 5건 안에 들어온 비율(`recall@5`)은 0.92인데 최종 답변 정확도는 0.58에 머뭅니다. 골든셋 200건은 사람이 직접 만들었고 라벨은 신뢰할 만합니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.loop-engineering": [
    {
      "answer_format": "block_placement",
      "binds_lesson": "llm.loop-engineering",
      "block_placement": {
        "block_split": {
          "blocks": [
            "for turn in range(MAX_TURNS):",
            "(step.tool, json.dumps(step.args, sort_keys=True))",
            "if step.is_final or key in seen:"
          ]
        },
        "distractors": [
          "while True:",
          "(step.tool, step.args)",
          "if step.is_final:"
        ],
        "full_solution": "seen = set()\nfor turn in range(MAX_TURNS):\n    step = model.decide(history)\n    key = (step.tool, json.dumps(step.args, sort_keys=True))\n    if step.is_final or key in seen:\n        break\n    seen.add(key)\n    history.append((step, run_tool(step.tool, step.args)))\nprint(turn + 1, len(seen))",
        "hints": [
          "루프에는 최소한 두 개의 출구가 필요합니다 — 정상 종료와 강제 종료.",
          "dict는 해시할 수 없어 `set`에 그대로 담기지 않습니다. 키 순서까지 고정해 문자열로 만들어야 같은 호출을 같은 것으로 셀 수 있습니다."
        ],
        "reveal_on_complete": true,
        "slots": [
          {
            "answer": "for turn in range(MAX_TURNS):",
            "id": "s1"
          },
          {
            "answer": "(step.tool, json.dumps(step.args, sort_keys=True))",
            "id": "s2"
          },
          {
            "answer": "if step.is_final or key in seen:",
            "id": "s3"
          }
        ],
        "static_output": "4 3"
      },
      "bound_section": "reason-act-loop",
      "concept_tags": [
        "llm.reason-act-loop",
        "llm.loop-termination"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "에이전트 루프에서 가장 흔한 사고는 오답이 아니라 **멈추지 못함**입니다. 그래서 출구를 둘 둡니다 — 모델이 스스로 끝났다고 말하는 정상 종료(`is_final`)와, 그 신호가 오지 않아도 반드시 끊기는 강제 종료(`MAX_TURNS`)입니다. 종료 신호만 믿으면 신호를 내지 않는 모델 앞에서 무한히 돌고, 상한만 두면 열두 번을 헛돌고 나서야 끊깁니다.\n\n중복 감지에는 한 단계가 더 필요합니다. `step.args`는 tool call 인자라 거의 항상 dict인데, dict는 해시할 수 없어 `set`에 담을 수도 `in`으로 검사할 수도 없습니다(`TypeError: unhashable type: 'dict'`). `json.dumps(..., sort_keys=True)`로 키 순서까지 고정해 문자열로 만들면 비로소 \"같은 도구를 같은 인자로 다시 불렀는가\"를 셀 수 있습니다. 정규화를 건너뛴 `(step.tool, step.args)`는 첫 turn에서 곧바로 터집니다.\n\n한 가지만 덧붙입니다 — 이 세 장치는 사고를 **막는** 안전장치이지 원인을 **알려 주는** 도구가 아닙니다. 루프가 왜 같은 자리를 도는지는 turn별로 모델에 들어간 입력을 따로 들여다봐야 알 수 있고, 그 진단을 건너뛴 채 상한만 조이면 실패가 더 빨리 조용해질 뿐입니다.",
      "id": "quiz-llm-loop-engineering-1-001",
      "item_type": "ai_code_verification",
      "options": [],
      "status": "draft",
      "stem_md": "AI가 만들어 준 reason-act 루프입니다. 추론하고 도구를 부르고 관찰을 히스토리에 쌓는 흐름 자체는 맞지만, **멈출 방법이 하나도 없습니다** — 반복 상한도, 종료 신호 확인도, 같은 호출이 되풀이되는지 보는 장치도 없습니다.\n\n멈출 수 있는 루프로 다시 쓰려 합니다. 세 빈칸에 들어갈 블록을 배치하세요. `step.args`는 tool call 인자라 dict라는 점에 주의하세요.",
      "stimulus": {
        "code": "while True:\n    step = model.decide(history)\n    observation = run_tool(step.tool, step.args)\n    history.append((step, observation))",
        "intentional_error": true,
        "language": "python"
      },
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "llm.loop-engineering",
      "bound_section": "research-agent-and-failure-modes",
      "concept_tags": [
        "llm.failure-mode-design",
        "llm.reason-act-loop"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "\"같은 호출의 반복\"은 그 자체가 진단 정보입니다 — 모델이 매번 **같은 것을 보고 있다**는 뜻이기 때문입니다. 그래서 다음 행동은 상한 조정이 아니라 turn별 입력 재구성이며, 여기서 도구 문제·하네스 문제·프롬프트 문제가 갈립니다.",
      "id": "quiz-llm-loop-engineering-6-002",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "반복 상한을 12에서 30으로 올려 탐색할 여지를 더 주고, 상한에 걸리는 세션의 비율을 다시 집계한 다음, 답을 끝까지 내는 세션이 얼마나 늘었는지 비교해 줘.",
          "correct": false,
          "explanation_md": "열두 번 헛돈 루프는 서른 번을 줘도 헛돕니다. 상한은 피해를 제한하는 장치이지 진전을 만드는 장치가 아니어서, 올리면 비용과 지연만 두 배 반으로 늘어납니다.",
          "id": "a"
        },
        {
          "body_md": "반복된 12번의 turn마다 모델에 들어간 관찰 내용과 직전 추론을 그대로 덤프하고, 도구가 빈 결과를 돌려줬는지·관찰이 히스토리에 반영되지 않았는지·종료 조건이 모델에 전달되지 않았는지 가려 줘.",
          "correct": true,
          "explanation_md": "같은 호출을 되풀이한다는 것은 모델이 매 turn 같은 상태를 보고 있다는 뜻입니다. 도구가 빈 결과를 준 것인지, 관찰이 히스토리에 안 실린 것인지, 끝내도 된다는 조건을 모델이 못 본 것인지는 turn별 실제 입력을 봐야 갈립니다. 이 셋은 고칠 곳이 각각 도구·하네스·프롬프트로 완전히 다릅니다.",
          "id": "b"
        },
        {
          "body_md": "같은 도구를 같은 인자로 두 번 부르면 즉시 루프를 끝내는 규칙을 넣고, 그때까지 모은 정보만으로 답을 만들게 한 다음, 반복 호출이 사라졌는지 같은 질문으로 확인해 줘.",
          "correct": false,
          "explanation_md": "**중복 감지 규칙 자체는 나쁘지 않습니다** — 오히려 reason-act 루프라면 처음부터 갖추고 있어야 할 안전장치이고, 이 세션이 열두 번을 돈 것은 그것이 없었다는 뜻이기도 합니다. 기각 사유는 규칙이 아니라 **순서와 뒤처리**입니다.\n\n왜 같은 상태를 반복해서 보는지 모르는 채 루프만 짧게 끊으면 이번엔 열두 번이 아니라 두 번 만에 같은 실패가 납니다. 게다가 \"그때까지 모은 정보만으로 답을 만들게\" 하면 근거가 모자란 답이 사용자에게 나가면서 실패가 지표에서 사라집니다. 안전장치는 진단과 **함께** 넣는 것이지 진단 **대신** 넣는 것이 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "에이전트의 판단력이 부족한 것 같으니 더 큰 모델로 교체하고, 같은 질문 50건을 다시 돌린 뒤, 반복 호출 발생률과 호출 비용이 어떻게 달라지는지 비교해 줘.",
          "correct": false,
          "explanation_md": "원인을 모델 능력으로 단정한 요청입니다. 관찰이 히스토리에 실리지 않는 하네스 버그가 원인이라면 어떤 모델을 넣어도 같은 자리를 돕니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "리서치 에이전트가 같은 검색 도구를 **동일한 인자로 12번 연속** 호출한 뒤 반복 상한에 걸려 종료했습니다. 상한 덕분에 사고는 막았지만 사용자는 답을 받지 못했습니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.lora-qlora": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "llm.lora-qlora",
      "bound_section": "prompt-vs-rag-vs-finetuning",
      "concept_tags": [
        "llm.fine-tuning-decision",
        "llm.lora"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "세 수단은 우열이 아니라 **다루는 문제가 다릅니다** — 프롬프트는 형태와 지시, RAG는 지식과 근거, 파인튜닝은 반복되는 형태를 가중치에 굳히는 일입니다. 증상이 형식 이탈이면 프롬프트에서 시작하고, 데이터가 모이고 흔들림이 남을 때 파인튜닝으로 올라갑니다.",
      "hint_md": "지금 틀린 것이 \"내용\"인지 \"형태\"인지 먼저 갈라 보세요.",
      "id": "quiz-llm-lora-qlora-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "RAG를 먼저 도입합니다 — 회사 표준 문서를 검색해 컨텍스트에 붙이면 모델이 그 규정을 읽고 형식과 어투를 스스로 맞추게 되기 때문입니다.",
          "correct": false,
          "explanation_md": "RAG가 다루는 것은 지식의 최신성과 근거이지 출력 형식이 아닙니다. 규정을 읽는 것과 그 형식대로 쓰는 것은 다른 일이라, 표준 문서를 붙여도 컨텍스트만 무거워지고 형식 이탈은 남는 경우가 많습니다.",
          "id": "a"
        },
        {
          "body_md": "즉시 LoRA 파인튜닝합니다 — 어투와 형식은 프롬프트로는 매번 흔들릴 수밖에 없어 가중치에 굳히는 것만이 유일한 해결책이기 때문입니다.",
          "correct": false,
          "explanation_md": "\"유일한 해결책\"이 과합니다. 형식과 어투는 few-shot 예시 몇 개로 상당 부분 잡히는 경우가 많고, 그것으로 충분한지 확인하기 전에 학습을 시작하면 데이터 구축·검증·재배포 비용을 불필요하게 치릅니다.",
          "id": "b"
        },
        {
          "body_md": "먼저 프롬프트와 few-shot 예시로 형식을 고정해 보고, 예시를 넣어도 흔들림이 남으면서 표준을 지킨 사례를 수백 건 모을 수 있을 때 LoRA 파인튜닝으로 넘어갑니다.",
          "correct": true,
          "explanation_md": "\"싼 수단부터, 안 되면 비싼 수단으로\"가 이 결정의 뼈대입니다. 형식과 어투는 반복되는 패턴이라 few-shot이 잘 듣는 영역이고, 그래도 흔들린다면 학습으로 굳히기에 적합한 대상이기도 합니다. 넘어가는 조건에 \"사례를 수백 건 모을 수 있는가\"를 붙인 점이 핵심입니다 — 데이터가 없으면 LoRA도 시작할 수 없습니다.",
          "id": "c"
        },
        {
          "body_md": "컨텍스트 윈도우가 더 큰 모델로 바꿉니다 — 회사 표준 문서를 통째로 넣어 두면 모델이 매 요청마다 규정 전문을 참고할 수 있게 되기 때문입니다.",
          "correct": false,
          "explanation_md": "표준 문서 전체를 상주시키는 것은 컨텍스트 예산을 가장 비싸게 쓰는 방식입니다. 잘 고른 예시 몇 개가 규정 전문보다 형식을 잘 고정하는 경우가 많아, 비용 대비 효과에서 먼저 검토할 수단이 아닙니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "사내 보고서 요약 서비스에서 모델이 **필요한 내용은 잘 찾아내는데 출력 형식과 어투가 회사 표준을 계속 벗어납니다**. 프롬프트·RAG·파인튜닝 중 무엇을 먼저 검토해야 하며, 그 근거는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "llm.lora-qlora",
      "block_placement": {
        "block_split": {
          "blocks": [
            "target_modules=[\"q_proj\", \"v_proj\"]"
          ]
        },
        "distractors": [
          "target_modules=[\"lm_head\"]",
          "target_modules=[\"q_proj\"]"
        ],
        "full_solution": "config = LoraConfig(r=16, lora_alpha=32, target_modules=[\"q_proj\", \"v_proj\"], task_type=\"CAUSAL_LM\")\nget_peft_model(base_model, config).print_trainable_parameters()",
        "hints": [
          "질의 투영은 어디를 볼지를, 값 투영은 거기서 무엇을 가져올지를 정합니다 — 둘 중 하나만으로는 반쪽입니다."
        ],
        "reveal_on_complete": true,
        "slots": [
          {
            "answer": "target_modules=[\"q_proj\", \"v_proj\"]",
            "id": "s1"
          }
        ],
        "static_output": "trainable params: 8,388,608 || all params: 6,746,804,224 || trainable%: 0.1243"
      },
      "bound_section": "lora-low-rank-adapters",
      "concept_tags": [
        "llm.lora"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "LoRA는 기반 가중치를 얼려 둔 채 얇은 저랭크 행렬만 덧대는 방식이라, **어디에 덧대는지**가 곧 설계 결정입니다. 어텐션의 질의(`q_proj`)와 값(`v_proj`) 투영은 각각 \"어디에 주목할지\"와 \"주목한 곳에서 무엇을 가져올지\"를 정하는 자리여서, 둘을 함께 잡아야 도메인 형식과 어투가 실제로 바뀝니다. 전체의 0.1% 남짓만 학습하고도 효과가 나는 이유가 여기 있습니다.\n\n`[\"q_proj\"]`만 붙이면 주목 대상은 조정되지만 거기서 가져오는 내용은 기반 모델 그대로라 적응 폭이 반쪽이 됩니다 — 설정을 복사하다 `v_proj`를 빠뜨리는 흔한 실수이고, 학습 파라미터도 8,388,608에서 4,194,304로 절반이 되어 어댑터가 배울 여지 자체가 줄어듭니다. `[\"lm_head\"]`만 붙이면 어휘 분포는 흔들려도 주목 방식이 그대로라 도메인 적응이 가장 얕습니다.\n\n참고로 선형 계층 전체에 붙이는 `\"all-linear\"`도 실무에서 널리 쓰이는 선택지입니다 — 이 모델 기준으로 학습 파라미터가 약 4.8배(그래도 전체의 0.6% 수준)로 늘고, 데이터가 충분하면 적응 폭이 넓어집니다. 이 문항이 묻는 것은 그 우열이 아니라 **어텐션 투영 중 무엇을 빠뜨리면 안 되는가**입니다.",
      "id": "quiz-llm-lora-qlora-2-002",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "7B 규모 기반 모델에 LoRA 어댑터를 붙이는 설정입니다. 어댑터를 **어느 모듈에 덧댈지**가 빈칸입니다. 블록을 배치하세요.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.open-weight-hosting": [
    {
      "answer_format": "true_false",
      "binds_lesson": "llm.open-weight-hosting",
      "bound_section": "open-weight-ecosystem-and-licenses",
      "concept_tags": [
        "llm.open-weight-license"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "자체 호스팅 검토는 GPU 비용 계산에서 시작하는 것 같지만 실제로는 라이선스 확인에서 시작합니다. 기술적으로 돌릴 수 있는지와 사업적으로 써도 되는지는 별개의 관문입니다.",
      "id": "quiz-llm-open-weight-hosting-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "\"내려받을 수 있다\"와 \"마음대로 써도 된다\"는 다른 이야기입니다. 가중치 공개는 배포 방식에 관한 것이고, 무엇에 쓸 수 있는지는 각 모델에 붙은 라이선스가 따로 정합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "오픈 웨이트는 오픈 소스 라이선스와 같은 말이 아닙니다. 상업적 이용 자체를 막는 연구용 라이선스도 있고, 일정 규모 이상 사용자에게 별도 계약을 요구하거나 파생 모델 이름에 원 모델을 표기하도록 요구하는 조항도 흔합니다. 조항은 모델과 세대마다 다르고 개정도 잦으므로, 자체 호스팅을 결정하기 전에 그 시점의 라이선스 본문을 직접 확인하는 것이 필수입니다.",
          "id": "x"
        }
      ],
      "status": "draft",
      "stem_md": "가중치를 내려받을 수 있게 공개된 모델(오픈 웨이트)이라면, 상업적 이용 조건도 모두 동일하게 자유롭습니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.pretraining-evolution": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "llm.pretraining-evolution",
      "bound_section": "survival-map-bert-as-reranker",
      "concept_tags": [
        "llm.bert-lineage",
        "llm.reranking"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "계보를 읽을 때 던질 질문은 \"무엇이 더 새로운가\"가 아니라 \"이 과제의 입출력 모양이 무엇을 요구하는가\"입니다. 리랭킹은 짧은 쌍을 읽고 점수 하나를 내는 과제이므로 양방향 인코더가 여전히 제자리를 지킵니다.",
      "hint_md": "리랭커의 출력이 문장인지 숫자인지, 그리고 질의 하나마다 몇 번 호출되는지를 떠올려 보세요.",
      "id": "quiz-llm-pretraining-evolution-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "리랭커도 결국 생성형 LLM으로 대체되는 것이 시간문제이고, 아직 검색 인프라를 옮기지 않아 과도기적으로 BERT 계열이 남아 있는 것일 뿐이기 때문입니다.",
          "correct": false,
          "explanation_md": "계보를 \"신형이 구형을 흡수한다\"로 읽는 흔한 오독입니다. 리랭킹에서 인코더가 남은 것은 이전이 덜 끝나서가 아니라 과제의 모양이 그 구조를 요구하기 때문이며, 생성 능력이 필요 없는 자리에서는 앞으로도 인코더가 유리합니다.",
          "id": "a"
        },
        {
          "body_md": "리랭킹은 질의와 문서를 함께 읽고 관련도 점수 하나만 내면 되는 과제이고, 양쪽 방향 문맥을 한 번에 보는 인코더가 이 모양에 맞으며 후보 수십 건을 매 질의마다 훑기에도 가볍기 때문입니다.",
          "correct": true,
          "explanation_md": "과제의 모양이 구조를 고릅니다. 리랭킹의 출력은 문장이 아니라 점수 하나이고, 입력은 질의와 문서를 붙인 짧은 쌍입니다. 생성 능력이 필요 없는 대신 후보 수십 건을 매 질의마다 처리해야 하므로, 양방향으로 읽고 점수만 내는 작은 인코더가 비용과 지연 양쪽에서 유리합니다.",
          "id": "b"
        },
        {
          "body_md": "BERT는 다음 토큰을 예측하지 않아 환각이 원리적으로 불가능하고, 그래서 후보의 순서를 바꾸는 데 그치지 않고 검색 단계 자체를 대신할 수 있기 때문입니다.",
          "correct": false,
          "explanation_md": "리랭커는 검색을 대신하지 않습니다. 1차 검색이 건져 올린 후보 안에서 순서만 바꾸는 역할이며, 후보에 없는 문서는 리랭커도 만들어 내지 못합니다. 검색 단계를 대체한다는 전제부터 성립하지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "생성형 LLM은 확률적으로 문장을 만드는 모델이라 문서에 일관된 순위를 매기는 능력이 없고, 같은 후보를 두 번 넣으면 서로 다른 순서를 내놓기 때문입니다.",
          "correct": false,
          "explanation_md": "**뒷부분은 사실입니다** — 샘플링을 쓰는 한 같은 입력에 다른 출력이 나올 수 있고, `temperature=0`으로 낮춰도 완전한 재현이 보장되지는 않습니다. 그러나 그것은 리랭킹에 쓸 수 없다는 근거가 아니라 온도를 낮추고 점수만 받는 형태로 호출하면 실용적으로 다룰 수 있는 문제이며, 실제로 순위 흔들림 때문에 생성형 LLM을 리랭커에서 배제하지는 않습니다.\n\n틀린 것은 앞부분입니다 — 생성형 LLM으로도 리랭킹은 가능하고 품질이 좋은 경우도 있습니다. 갈리는 지점은 능력이나 안정성이 아니라 비용과 지연입니다: 질의 하나마다 후보 수십 건을 큰 모델에 통과시키는 값이 검색 경로에서는 감당하기 어렵습니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "생성형 LLM이 대세가 된 지금도, 검색 결과를 다시 줄 세우는 **리랭커** 자리에는 BERT 계열 인코더가 주력으로 남아 있습니다. 이 생존의 근거로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "llm.pretraining-evolution",
      "bound_section": "instruction-tuning-and-rlhf",
      "concept_tags": [
        "llm.instruction-tuning",
        "llm.rlhf"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"무엇을 아는가\"와 \"어떻게 답하는가\"는 다른 축입니다. 사전학습이 앞의 축을, 인스트럭션 튜닝과 RLHF가 뒤의 축을 담당한다고 갈라 두면 이후 파인튜닝·RAG 선택에서 헤매지 않습니다.",
      "id": "quiz-llm-pretraining-evolution-4-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "지식의 대부분은 사전학습에서 들어옵니다. 인스트럭션 튜닝과 RLHF에 쓰이는 데이터는 사전학습 말뭉치에 비하면 매우 작아, 새 지식을 담는 그릇으로는 애초에 크기가 맞지 않습니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "이 단계가 바꾸는 것은 아는 것이 아니라 **행동**입니다. 이미 가진 능력을 \"지시를 읽고 그에 맞는 형태로 답하는\" 쪽으로 정렬하고, 사람이 선호하는 응답 쪽으로 기울이는 과정입니다. 최신 지식이 필요하면 RAG처럼 모델 밖에서 근거를 붙이는 수단을 씁니다.",
          "id": "x"
        }
      ],
      "status": "draft",
      "stem_md": "인스트럭션 튜닝과 RLHF는 사전학습을 마친 모델에 **새로운 사실 지식을 채워 넣는** 단계입니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.rag": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "llm.rag",
      "bound_section": "why-rag-hallucination-freshness",
      "concept_tags": [
        "llm.rag",
        "llm.fine-tuning-decision"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "선택의 기준은 \"둘 중 무엇이 좋은 기술인가\"가 아니라 \"무엇이 얼마나 자주 바뀌는가\"입니다. 자주 바뀌는 사실은 모델 밖에 두고 검색으로 붙이며, 잘 바뀌지 않는 형식이나 어투는 학습으로 굳히는 편이 유지 비용이 낮습니다.",
      "hint_md": "규정이 다음 분기에 또 바뀐다고 할 때, 각 방식에서 \"그때 무슨 일을 해야 하는지\"를 적어 보세요.",
      "id": "quiz-llm-rag-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "RAG는 바뀐 문서를 인덱스에 다시 넣는 것으로 지식이 교체되지만, 파인튜닝은 지식이 가중치 안에 섞여 들어가 개정 때마다 재학습과 회귀 검증을 다시 치러야 하기 때문입니다.",
          "correct": true,
          "explanation_md": "갱신 비용의 단위가 다릅니다. RAG에서 개정은 문서 교체와 재인덱싱이라는 데이터 작업이고, 옛 규정을 지우는 일도 인덱스에서 빼는 것으로 끝납니다. 반면 가중치에 스며든 옛 규정은 골라 지울 수 없어 재학습과 회귀 검증을 통째로 다시 해야 합니다.",
          "id": "a"
        },
        {
          "body_md": "파인튜닝은 어투와 형식만 학습할 수 있고 사실 지식은 가중치에 담기지 않으므로, 규정 조항처럼 내용의 정확성이 걸린 문제에는 애초에 적용할 수 없는 수단이기 때문입니다.",
          "correct": false,
          "explanation_md": "파인튜닝으로도 사실은 어느 정도 학습됩니다. 문제는 담기느냐가 아니라 **갱신과 검증의 비용**, 그리고 옛 지식이 남아 새 규정과 섞이는 위험입니다. \"아예 불가능하다\"는 과장이라 판단 근거로 쓰면 다른 상황에서 오판을 부릅니다.",
          "id": "b"
        },
        {
          "body_md": "RAG는 검색한 규정 원문을 컨텍스트에 함께 넣으므로 모델이 근거를 벗어난 답을 만들 여지가 원리적으로 사라지고, 답변마다 근거를 따로 검증할 필요도 없어지기 때문입니다.",
          "correct": false,
          "explanation_md": "근거를 넣어도 모델이 그것을 무시하거나 잘못 읽는 일은 남습니다. RAG는 환각의 **여지를 줄이고 근거를 추적 가능하게** 만드는 수단이지 제거 장치가 아니며, 그래서 근거 대조 평가가 오히려 더 필요해집니다.",
          "id": "c"
        },
        {
          "body_md": "RAG는 검색과 리랭킹 단계가 붙어도 파인튜닝한 모델보다 응답이 빠르고 호출 비용도 낮아, 최신성과 운영 비용 문제를 한 번에 해결하는 선택이기 때문입니다.",
          "correct": false,
          "explanation_md": "RAG는 질의마다 검색과 리랭킹 단계를 얹으므로 지연과 인프라 비용이 오히려 늘어납니다. RAG가 유리한 이유는 실행 비용이 아니라 지식이 자주 바뀌는 상황에서의 **갱신 비용**입니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "사내 규정이 분기마다 개정되는 Q&A 서비스입니다. 규정 최신성을 지키는 수단으로 파인튜닝보다 RAG를 먼저 검토하는 근거로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "llm.rag",
      "block_placement": {
        "block_split": {
          "blocks": [
            "split_by_headings(document, max_tokens=400, overlap_tokens=60)",
            "index.search(query_vector, top_k=30)",
            "reranker.rerank(question, candidates, top_n=5)"
          ]
        },
        "distractors": [
          "split_by_chars(document, size=400)",
          "index.search(query_vector, top_k=5)",
          "candidates[:5]"
        ],
        "full_solution": "chunks = split_by_headings(document, max_tokens=400, overlap_tokens=60)\nvectors = embed_texts([c.text for c in chunks], model=EMBED_MODEL)\nindex.upsert([(c.id, v, {\"source\": c.source, \"heading\": c.heading}) for c, v in zip(chunks, vectors)])\nquery_vector = embed_texts([question], model=EMBED_MODEL)[0]\ncandidates = index.search(query_vector, top_k=30)\ntop_docs = reranker.rerank(question, candidates, top_n=5)\nprint(len(chunks), len(candidates), len(top_docs))",
        "hints": [
          "청크 경계가 문장 한가운데를 자르면 근거 문장이 반쪽만 검색됩니다.",
          "1차 검색은 넓게 건지고, 좁히는 일은 리랭커에게 맡깁니다."
        ],
        "reveal_on_complete": true,
        "slots": [
          {
            "answer": "split_by_headings(document, max_tokens=400, overlap_tokens=60)",
            "id": "s1"
          },
          {
            "answer": "index.search(query_vector, top_k=30)",
            "id": "s2"
          },
          {
            "answer": "reranker.rerank(question, candidates, top_n=5)",
            "id": "s3"
          }
        ],
        "static_output": "128 30 5"
      },
      "bound_section": "chunking-and-indexing",
      "concept_tags": [
        "llm.chunking",
        "llm.embedding-search",
        "llm.reranking"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "RAG 파이프라인은 **넓게 건져 좁게 고르는** 2단 구조입니다. 청킹은 의미 경계(제목 단위)를 따라야 근거 문장이 온전히 한 청크에 담기고, 1차 벡터 검색은 재현율을 위해 넉넉히(30건) 가져온 뒤 리랭커가 질의와 문서를 함께 읽고 5건으로 줄입니다. 1차에서 바로 5건만 가져오면 리랭커가 고를 후보 자체가 없고, 벡터 순위를 그대로 자르면 리랭킹 단계가 사라집니다.",
      "id": "quiz-llm-rag-2-002",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "사내 매뉴얼을 청킹해 인덱싱하고, 질문이 오면 검색해 상위 문서를 고르는 RAG 파이프라인입니다. 빈칸에 들어갈 블록을 배치해 파이프라인을 완성하세요.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "llm.rag",
      "bound_section": "rag-in-practice",
      "concept_tags": [
        "llm.hallucination",
        "llm.grounding",
        "llm.rag"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "RAG의 환각은 원인이 두 갈래입니다 — **근거가 안 실렸거나, 실렸는데 무시됐거나**. 두 갈래는 고칠 곳이 완전히 다르므로, 어떤 수정을 하기 전에 실제 투입 컨텍스트를 확보해 주장과 문장을 대조하는 작업이 먼저 와야 합니다.",
      "id": "quiz-llm-rag-6-003",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "시스템 프롬프트에 \"근거에 없는 내용은 절대 말하지 마\"를 더 강한 어조로 추가하고, 표현을 여러 버전으로 만들어 본 다음, 가장 단호한 문구를 골라 전 세션에 배포해 줘.",
          "correct": false,
          "explanation_md": "지시의 강도를 올린다고 20건이 몇 건이 됐는지 잴 수 없습니다. 더 근본적으로, 원인이 검색 실패(근거가 아예 안 실림)라면 아무리 강한 지시라도 없는 근거를 만들어 낼 수는 없습니다.",
          "id": "a"
        },
        {
          "body_md": "답변 끝에 \"정확하지 않을 수 있으니 규정 원문을 확인하세요\"라는 안내를 붙이고, 안내가 붙은 답변의 비율을 집계한 다음, 다음 주 신고 건수가 줄어드는지 확인해 줘.",
          "correct": false,
          "explanation_md": "틀린 숫자는 그대로 남고 확인 책임만 사용자에게 넘어갑니다. 증상을 가리는 선택이며, 규정 안내처럼 정확성이 곧 신뢰인 서비스에서는 결국 신고 건수만 늘어납니다.",
          "id": "b"
        },
        {
          "body_md": "신고된 20건에 대해 그때 실제로 모델에 들어간 컨텍스트를 그대로 덤프하고, 답변의 각 주장을 컨텍스트 안 문장과 하나씩 대조한 뒤, \"근거가 컨텍스트에 아예 없었다\"와 \"근거는 있었는데 다르게 답했다\"로 갈라 분류해 줘.",
          "correct": true,
          "explanation_md": "같은 증상이 완전히 다른 두 원인에서 나옵니다. 검색이 근거를 못 찾은 경우라면 손댈 곳은 청킹과 검색이고, 근거가 실렸는데도 빗나갔다면 프롬프트와 모델 쪽입니다. 실제 투입 컨텍스트를 확보해 문장 단위로 대조하는 것이 이 갈림길을 여는 유일한 방법입니다.",
          "id": "c"
        },
        {
          "body_md": "검색 `top_k`를 지금의 네 배로 올려 컨텍스트에 들어가는 문서 수를 늘리고, 신고된 20건을 같은 질문으로 다시 물어본 다음, 환각이 사라졌는지 답변을 비교해 줘.",
          "correct": false,
          "explanation_md": "검색이 원인일 **가능성 자체는 열려 있습니다** — 이 문항이 아직 모른다고 전제한 것이 바로 그 점입니다. 문제는 확인하기 전에 값부터 올린다는 순서입니다. 근거가 이미 실려 있었다면 후보만 늘어 컨텍스트 예산을 잡아먹고 정답 근거가 잡음에 묻혀 오히려 정확도가 떨어지며, 설령 좋아지더라도 무엇이 원인이었는지는 여전히 모른 채로 남습니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "사내 규정 Q&A 에이전트가 \"연차는 연 25일까지 이월됩니다\"라고 답했는데, 그 자리에서 검색된 규정 문서 어디에도 25일이라는 숫자가 없습니다. 비슷한 신고가 이번 주에 20건 쌓였습니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.tool-protocols": [
    {
      "answer_format": "block_placement",
      "binds_lesson": "llm.tool-protocols",
      "block_placement": {
        "block_split": {
          "blocks": [
            "\"영문 2자와 숫자 8자리로 이루어진 주문 번호입니다. 예: AB12345678\"",
            "\"주문 번호로 주문의 배송 상태를 조회합니다. 주문 번호를 모르면 추측하지 말고 사용자에게 되물으세요.\""
          ]
        },
        "distractors": [
          "\"주문 번호입니다.\"",
          "\"주문 조회\""
        ],
        "full_solution": "ORDER_ID = {\"type\": \"string\", \"description\": \"영문 2자와 숫자 8자리로 이루어진 주문 번호입니다. 예: AB12345678\"}\nPARAMS = {\"type\": \"object\", \"properties\": {\"order_id\": ORDER_ID}, \"required\": [\"order_id\"]}\nSEARCH_ORDERS = {\"name\": \"search_orders\", \"description\": \"주문 번호로 주문의 배송 상태를 조회합니다. 주문 번호를 모르면 추측하지 말고 사용자에게 되물으세요.\", \"parameters\": PARAMS}\nprint(SEARCH_ORDERS[\"name\"], len(SEARCH_ORDERS[\"description\"]), len(ORDER_ID[\"description\"]), PARAMS[\"required\"])",
        "hints": [
          "인자 설명은 모델이 그 칸을 어떤 형식으로 채워야 하는지를 알려 주는 자리입니다.",
          "도구 설명은 언제 부를지뿐 아니라 정보가 없을 때 무엇을 해야 하는지까지 담습니다."
        ],
        "reveal_on_complete": true,
        "slots": [
          {
            "answer": "\"영문 2자와 숫자 8자리로 이루어진 주문 번호입니다. 예: AB12345678\"",
            "id": "s1"
          },
          {
            "answer": "\"주문 번호로 주문의 배송 상태를 조회합니다. 주문 번호를 모르면 추측하지 말고 사용자에게 되물으세요.\"",
            "id": "s2"
          }
        ],
        "static_output": "search_orders 56 43 ['order_id']"
      },
      "bound_section": "function-schema",
      "concept_tags": [
        "llm.function-schema",
        "llm.tool-calling"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "function schema는 모델과 시스템이 맺는 **계약서**이고, 그 계약의 대부분은 설명문에 실려 있습니다. 도구 수준 `description`은 호출 시점을 정하는 근거라 \"무엇을 하는 도구인지\"와 \"모르면 어떻게 해야 하는지\"까지 적어야 하고, 인자 수준 `description`은 모델이 그 칸을 어떤 형식으로 채울지를 정하므로 형식과 예시를 담아야 합니다.\n\n둘 중 하나가 \"주문 조회\"나 \"주문 번호입니다\" 수준으로 짧으면 스키마 자체는 여전히 유효하지만 모델의 판단 근거가 사라져, 부르지 말아야 할 때 부르거나 형식이 어긋난 인자를 채워 보냅니다. 그 오류는 애플리케이션 코드가 뒤늦게 걸러 내야 합니다.",
      "id": "quiz-llm-tool-protocols-2-001",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "모델에게 쥐여 줄 주문 조회 도구의 **function schema**입니다. 이 스키마에 담긴 두 설명문은 모델이 \"언제 이 도구를 부를지\"와 \"인자를 어떤 형식으로 채울지\"를 판단하는 유일한 근거입니다. 두 빈칸에 각각 알맞은 설명문을 배치하세요.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "llm.tool-protocols",
      "bound_section": "mcp-standard",
      "concept_tags": [
        "llm.mcp",
        "llm.tool-calling"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"모델이 무엇을 할 수 있는가\"와 \"모델에 무엇을 어떻게 붙이는가\"는 다른 층입니다. tool calling이 앞의 층, MCP가 뒤의 층이며, 이 구분이 서 있어야 연결이 표준화돼도 도구 설명과 권한 설계는 여전히 우리 몫이라는 점을 놓치지 않습니다.",
      "id": "quiz-llm-tool-protocols-3-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "MCP가 표준화하는 것은 접속 규격입니다 — 어떤 도구가 있고, 각 도구가 무엇을 받고 무엇을 돌려주는지를 서버가 알리고 클라이언트가 읽는 방식입니다. 도구를 고를지 말지는 여전히 모델의 tool calling 판단이고, MCP는 그 판단에 필요한 목록과 통로를 제공합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "도구 선택 능력은 모델이 인스트럭션 튜닝 과정에서 얻는 것이지 프로토콜이 부여하는 것이 아닙니다. MCP를 붙였다고 모델이 갑자기 도구를 잘 고르게 되지는 않으며, 반대로 MCP 없이도 tool calling은 동작합니다.",
          "id": "x"
        }
      ],
      "status": "draft",
      "stem_md": "MCP(Model Context Protocol)는 모델이 도구를 고르는 판단 능력 자체를 제공하는 규격이 아니라, 도구와 데이터 소스를 **모델 쪽에 붙이는 연결 방식**을 표준화한 규약입니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "llm.working-with-llms": [
    {
      "answer_format": "block_placement",
      "binds_lesson": "llm.working-with-llms",
      "block_placement": {
        "block_split": {
          "blocks": [
            "temperature=0"
          ]
        },
        "distractors": [
          "temperature=0.9",
          "top_p=0.95"
        ],
        "full_solution": "response = call_llm(model=\"tier-small\", messages=messages, response_format=INVOICE_SCHEMA, temperature=0)\nprint(json.loads(response.text))",
        "hints": [
          "출력이 사람이 읽을 글이 아니라 곧바로 `json.loads`에 들어갈 문자열이라는 점을 생각해 보세요."
        ],
        "reveal_on_complete": true,
        "slots": [
          {
            "answer": "temperature=0",
            "id": "s1"
          }
        ],
        "static_output": "{'invoice_no': 'INV-2026-0417', 'total': 128000, 'currency': 'KRW'}"
      },
      "bound_section": "structured-output-json",
      "concept_tags": [
        "llm.structured-output",
        "llm.sampling-parameters"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "구조화 출력에서 샘플링을 좁히는 이유는 **스키마를 벗어나는 저확률 토큰이 뽑힐 여지를 줄여 파싱 실패율을 낮추는 것**입니다. 온도를 올리거나 `top_p`를 넓히면 설명 문장이 앞에 붙거나 마크다운 코드펜스가 섞이는 등 형식이 흔들릴 확률이 함께 올라갑니다.\n\n다만 `temperature=0`이 **같은 출력을 보장하지는 않습니다** — 배치 구성이나 부동소수점 누적 순서 때문에 같은 입력에도 결과가 달라질 수 있고, 그래서 제공자들이 `seed` 파라미터를 따로 두고 있습니다. 여기서 얻는 것은 재현 보장이 아니라 형식이 흔들릴 확률의 감소이며, `response_format`으로 스키마를 못 박는 것과 함께 가야 효과가 납니다.",
      "hint_md": "이 호출의 답변에 형식이 흔들릴 여지를 남겨 둘 이유가 있는지 생각해 보세요.",
      "id": "quiz-llm-working-with-llms-4-001",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "영수증 이미지에서 뽑은 텍스트를 **정해진 JSON 스키마**로 받아 곧바로 파싱하는 호출입니다. 빈칸에 들어갈 블록을 배치해 호출을 완성하세요.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "llm.working-with-llms",
      "bound_section": "cost-logging-and-model-tiering",
      "concept_tags": [
        "llm.structured-output",
        "llm.observability-logging"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "간헐적 장애에서 가장 비싼 실수는 재현 자료 없이 고치는 것입니다. 실패한 응답의 **원문과 종료 사유**를 남기는 순간 문제는 \"가끔 깨진다\"에서 \"길이 초과가 절반, 코드펜스가 절반\"으로 바뀌고, 그때부터 수정은 검증 가능한 작업이 됩니다.",
      "id": "quiz-llm-working-with-llms-5-002",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "요청별 응답 시간과 토큰 사용량을 표로 뽑고, 사용량이 많은 구간의 프롬프트를 더 정확하게 다듬은 다음, 파싱 실패율이 3%보다 낮아졌는지 다시 재 줘.",
          "correct": false,
          "explanation_md": "재는 대상이 문제와 어긋나 있습니다. 응답 시간과 토큰 사용량은 파싱 실패와 직접 연결되지 않고, 그 위에서 \"더 정확하게 다듬기\"로 넘어가면 무엇이 어떻게 깨지는지 모르는 채 손을 대는 셈입니다. 3%가 2%가 됐는지 그날만 조용했는지 구분할 수 없습니다.",
          "id": "a"
        },
        {
          "body_md": "파싱이 실패하면 예외를 잡아 빈 dict를 반환하도록 감싸고, 실패 건수는 별도 카운터로만 집계한 뒤, 대시보드에서는 응답 성공률이 100%로 보이도록 정리해 줘.",
          "correct": false,
          "explanation_md": "에러는 사라지지만 3%의 요청은 여전히 답을 못 받습니다. 지표에서 실패가 보이지 않게 되어 원인을 찾을 마지막 단서까지 지우는 선택이며, 이런 은폐는 실무에서 실제로 자주 채택된다는 점에서 특히 위험합니다.",
          "id": "b"
        },
        {
          "body_md": "간헐적 실패는 temperature 때문이니 전 호출을 0으로 낮추는 패치를 만들고, 스테이징에 먼저 배포한 다음, 다음 주 파싱 실패율이 0%가 되는지 확인해 줘.",
          "correct": false,
          "explanation_md": "원인을 이미 단정한 요청입니다. 이미 0으로 호출하고 있을 수도 있고, 실제 원인이 응답 잘림이나 코드펜스 혼입이면 이 패치는 아무것도 바꾸지 못한 채 원인 탐색만 한 주 늦춥니다.",
          "id": "c"
        },
        {
          "body_md": "실패한 요청의 원본 응답 문자열과 입력 길이, 응답이 끊긴 사유를 함께 남기도록 로깅을 넓히고, 그 표본이 길이 초과로 잘림·스키마 위반·마크다운 코드펜스 혼입 중 어디에 몰리는지 분류한 뒤, 갈래별 수정 후보를 제시해 줘.",
          "correct": true,
          "explanation_md": "간헐적 실패는 원인이 하나가 아닐 가능성이 큽니다. 실패한 응답의 원문을 확보하는 것이 첫걸음이고, 잘림·스키마 위반·코드펜스라는 서로 다른 갈래로 나눠 놓으면 각 갈래에 맞는 수정(최대 토큰 상향, 스키마 강제, 후처리)을 따로 판정할 수 있습니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "구조화 출력으로 받는 추출 API에서 호출 로그를 보니, 전체 요청의 약 3%에서 `json.loads`가 실패하고 있습니다. 나머지 97%는 정상이고 실패는 특정 시간대나 특정 고객에 몰려 있지 않습니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.advanced-linalg-dimreduction": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "vector-space-and-basis",
      "concept_tags": [
        "math.basis",
        "math.vector-space"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "벡터 공간은 덧셈과 상수배가 닫혀 있는 무대이고, 기저는 그 무대에서 좌표를 읽는 기준 축입니다. 이 구분을 놓치면 임베딩 좌표를 절대적 의미로 오해하게 됩니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "숫자 목록은 벡터 그 자체가 아니라 어떤 축으로 읽은 결과입니다.",
          "correct": true,
          "explanation_md": "바뀐 것은 좌표축과 격자뿐이고 대상은 그대로입니다. 그래서 임베딩의 첫 번째 숫자가 절대적으로 \"의미 1\"을 뜻한다고 말할 수 없습니다.",
          "id": "a"
        },
        {
          "body_md": "기저를 바꾸면 벡터 자체가 다른 벡터가 됩니다.",
          "correct": false,
          "explanation_md": "벡터가 같은 자리에 그대로 있다는 것이 요점입니다. 대상은 그대로이고 읽는 기준만 달라집니다.",
          "id": "b"
        },
        {
          "body_md": "회전 기저에서는 벡터의 길이가 달라집니다.",
          "correct": false,
          "explanation_md": "30도 직교 회전은 좌표만 다시 읽으므로 내적과 유클리드 거리를 보존합니다. 길이는 그대로입니다.",
          "id": "c"
        },
        {
          "body_md": "좌표에 음수가 생기면 그 기저는 잘못된 기저입니다.",
          "correct": false,
          "explanation_md": "음수 좌표는 그 축의 반대 방향으로 갔다는 뜻일 뿐 결함이 아닙니다. 기저의 자격은 부호가 아니라 독립성과 생성 여부가 정합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "같은 벡터 $v$를 표준 기저로 읽으면 좌표가 $(3.00,\\ 1.00)$이고, 30° 회전한 직교 기저로 읽으면 $(3.10,\\ -0.63)$입니다. 이 사실이 말하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "vector-space-and-basis",
      "concept_tags": [
        "math.basis",
        "math.dimension"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "닫힌 규칙이 있기 때문에 데이터를 공간 안의 위치로 보고, 모델의 연산을 그 위치를 옮기거나 재표현하는 일로 이해할 수 있습니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-1-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "두 벡터를 더하거나 상수배를 해도 결과가 여전히 그 공간 안에 있어야 합니다.",
          "correct": true,
          "explanation_md": "덧셈과 상수배가 닫혀 있어야 합니다. AI 모델이 대부분 벡터를 더하고 가중합하고 행렬로 바꾸는 방식으로 작동하기 때문에 이 조건이 중요합니다.",
          "id": "a"
        },
        {
          "body_md": "모든 벡터의 길이가 1이어야 합니다.",
          "correct": false,
          "explanation_md": "길이 제약은 없습니다. $[3,1]$을 2배 한 $[6,2]$도 같은 공간 안의 벡터입니다.",
          "id": "b"
        },
        {
          "body_md": "차원이 3 이하여야 합니다.",
          "correct": false,
          "explanation_md": "AI에서는 512·768·4096처럼 큰 차원이 흔합니다. 눈으로 그리기 어려울 뿐 규칙은 같습니다.",
          "id": "c"
        },
        {
          "body_md": "모든 좌표가 0 이상이어야 합니다.",
          "correct": false,
          "explanation_md": "음수 좌표도 자연스럽게 등장합니다. $-0.5$배를 해도 여전히 같은 공간 안입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "\"벡터 공간\"이 되기 위한 조건으로 이 절이 든 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "vector-space-and-basis",
      "concept_tags": [
        "math.basis"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "\"좌표만 바뀐다\"는 말이 항상 \"관계가 그대로다\"를 뜻하지는 않습니다. 어떤 변환인지 확인해야 합니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-1-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문이 명시적으로 경계를 그은 지점입니다. 거리까지 그대로인 것은 이번처럼 **직교 기저로 좌표만 바꿀 때**이고, 축마다 길이를 다르게 바꾸는 whitening은 원래 거리를 바꿉니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 30도 직교 회전은 내적과 거리를 보존하지만, whitening은 데이터 표현 자체를 재스케일하므로 같은 결론을 가져가면 안 됩니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "좌표를 바꾸는 변환이면 무엇이든 원래의 유클리드 거리를 그대로 보존합니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "eigenvalue-and-eigenvector",
      "concept_tags": [
        "math.eigenvector"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"행렬곱은 그냥 길이만 바꾸는 것\"이 아니라, **특별한 방향에서만** 길이 조절로 끝난다는 것 — 이것이 고유벡터의 정의입니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "행렬을 곱한 뒤에도 원점을 지나는 같은 직선 위에 남기 때문입니다.",
          "correct": true,
          "explanation_md": "대부분의 벡터는 곱하기 전후의 방향이 다릅니다. 고유벡터는 방향이 꺾이지 않고 길이 조절로만 끝나는 특별한 축입니다.",
          "id": "a"
        },
        {
          "body_md": "그 방향의 벡터만 길이가 변하지 않기 때문입니다.",
          "correct": false,
          "explanation_md": "길이는 변합니다 — $[1,1]$ 방향은 3배가 됩니다. 변하지 않는 것은 길이가 아니라 놓인 **직선**입니다.",
          "id": "b"
        },
        {
          "body_md": "그 방향이 좌표축과 나란하기 때문입니다.",
          "correct": false,
          "explanation_md": "$[1,1]$과 $[1,-1]$은 좌표축과 나란하지 않습니다. 고유방향은 행렬이 정하는 것이지 좌표축이 정하는 것이 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "그 방향에서만 행렬곱을 계산할 수 있기 때문입니다.",
          "correct": false,
          "explanation_md": "행렬곱은 모든 벡터에 대해 계산됩니다. 다만 대부분은 방향이 꺾여 다른 직선으로 옮겨 갈 뿐입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "어떤 행렬 $A$를 곱하면 대부분의 벡터는 방향이 꺾입니다. 그런데 $[1,\\ 1]$과 $[1,\\ -1]$ 두 방향만은 길이만 달라지고 놓인 직선은 그대로입니다. 이 두 방향이 특별한 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "eigenvalue-and-eigenvector",
      "concept_tags": [
        "math.eigenvalue"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "고유벡터는 \"어느 직선에 머무는가\", 고유값은 \"그 직선에서 얼마나, 어느 쪽으로\"를 말합니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-2-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "길이는 $|\\lambda|$배가 되면서 화살표가 같은 직선의 반대쪽으로 뒤집힙니다.",
          "correct": true,
          "explanation_md": "고유값은 **부호 있는 배율**입니다. 부호가 방향의 앞뒤를 정하고, 크기가 늘어나거나 줄어드는 정도를 정합니다.",
          "id": "a"
        },
        {
          "body_md": "그 벡터는 고유벡터가 아니게 됩니다.",
          "correct": false,
          "explanation_md": "여전히 고유벡터입니다. 조건은 \"같은 **직선** 위에 남는가\"이고, 반대쪽도 그 직선 위입니다.",
          "id": "b"
        },
        {
          "body_md": "길이가 음수가 됩니다.",
          "correct": false,
          "explanation_md": "길이는 음수가 될 수 없습니다. 음수 부호는 길이가 아니라 방향의 앞뒤로 나타납니다.",
          "id": "c"
        },
        {
          "body_md": "행렬에 역행렬이 없다는 뜻입니다.",
          "correct": false,
          "explanation_md": "역행렬의 존재를 막는 것은 고유값이 **0**일 때입니다. 음수 고유값은 되돌리기와 무관합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "$Av = \\lambda v$에서 고유값 $\\lambda$가 **음수**라면 어떤 일이 일어날까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "eigenvalue-and-eigenvector",
      "concept_tags": [
        "math.eigenvector"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "고유벡터를 배우는 이유가 여기 있습니다 — 행렬의 핵심 작용을 몇 개의 방향으로 요약해 읽을 수 있기 때문입니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-2-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "맞습니다. 셋 다 \"복잡한 변환 안에서도 그대로 남는 방향\"을 찾는 문제라서 같은 도구로 풀립니다. PCA에서는 공분산 행렬의 고유벡터가 데이터가 가장 많이 퍼진 방향입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "이 절이 든 대표 사례가 정확히 이 셋입니다. 문제의 겉모습은 달라도 \"행렬이 숨기고 있는 특별한 방향을 찾는다\"는 구조는 같습니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "PCA의 주성분, PageRank의 페이지 중요도, spectral clustering의 군집 축은 모두 고유벡터입니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "svd",
      "concept_tags": [
        "math.svd"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "SVD는 어느 입력 방향이 어느 출력 방향으로 얼마나 강하게 전달되는지를 **큰 특이값부터** 읽게 해 줍니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "입력과 출력의 차원이 다른 직사각 행렬을 다룰 때",
          "correct": true,
          "explanation_md": "고유분해는 정사각 행렬이 **같은 공간 안에서** 보존하는 직선을 찾습니다. 사용자×아이템, 문서×단어처럼 $m \\times n$ 행렬은 $n$차원 입력을 $m$차원 출력으로 보내므로 두 공간을 잇는 도구가 필요합니다.",
          "id": "a"
        },
        {
          "body_md": "행렬의 성분이 모두 양수일 때",
          "correct": false,
          "explanation_md": "성분의 부호와는 무관합니다. SVD는 **어떤 실수 행렬이든** 세 조각으로 분해합니다.",
          "id": "b"
        },
        {
          "body_md": "행렬이 역행렬을 가질 때",
          "correct": false,
          "explanation_md": "역행렬의 존재 여부와 관계없이 SVD는 항상 존재합니다. 오히려 되돌릴 수 없는 행렬에서도 쓸 수 있다는 것이 장점입니다.",
          "id": "c"
        },
        {
          "body_md": "데이터의 차원이 3 이하일 때",
          "correct": false,
          "explanation_md": "차원 크기와 무관합니다. 실제 AI 데이터 행렬은 훨씬 크고, 그럴수록 SVD의 순서 정보가 유용합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "고유분해로는 부족해서 SVD가 필요한 상황은 언제일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "svd",
      "concept_tags": [
        "math.svd"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "$U$와 $V^T$는 회전뿐 아니라 반사를 포함할 수 있는 직교변환이고, 크기 정보는 오직 $\\Sigma$가 담습니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-3-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "방향별 전달 크기를 내림차순으로 주며, 길이를 음수로 뒤집지 않습니다.",
          "correct": true,
          "explanation_md": "특이값은 비음수이고 큰 것부터 정렬됩니다. 그래서 \"앞에서부터 몇 개만 남긴다\"는 저랭크 근사의 판단 근거가 됩니다.",
          "id": "a"
        },
        {
          "body_md": "고유값과 같은 값이라 음수가 될 수 있습니다.",
          "correct": false,
          "explanation_md": "고유값은 부호를 갖지만 특이값은 비음수입니다. $\\Sigma$ 단계가 원을 타원으로 늘리기만 하고 뒤집지 않는 이유입니다.",
          "id": "b"
        },
        {
          "body_md": "순서가 정해져 있지 않아 매번 다르게 나옵니다.",
          "correct": false,
          "explanation_md": "내림차순이 규약입니다. 순서가 정해져 있기 때문에 \"상위 $k$개\"라는 말이 의미를 갖습니다.",
          "id": "c"
        },
        {
          "body_md": "행렬의 rank와 같은 개수만큼 항상 0입니다.",
          "correct": false,
          "explanation_md": "거꾸로입니다 — 0이 아닌 특이값의 **개수**가 rank입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "$A = U\\Sigma V^T$에서 $\\Sigma$의 대각에 놓인 특이값에 대해 옳은 설명은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "svd",
      "concept_tags": [
        "math.svd"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "SVD가 순서를 매겨 주기 때문에 압축·요약·근사가 임의의 선택이 아니라 근거 있는 선택이 됩니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-3-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "맞습니다. 큰 특이값이 담는 구조를 먼저 살리고 뒤쪽을 버리는 같은 전략입니다. 다만 LoRA는 이미 있는 행렬을 SVD하는 것이 아니라 낮은 rank 업데이트를 학습한다는 차이가 있습니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "이 절이 든 응용 목록이 정확히 이것입니다. 세 응용 모두 \"중요도 순서표\"가 있어야 성립합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "LSA 주제 추출·이미지 압축·추천 잠재요인은 모두 특이값 순서와 상위 성분 근사를 사용합니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "pca",
      "concept_tags": [
        "math.pca"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "키와 몸무게처럼 함께 커지는 데이터에서 점구름의 긴 방향이 제1주성분입니다 — 샘플 간 차이가 가장 잘 드러나는 축입니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "앞의 두 좌표가 중요한 축이라는 보장이 없기 때문입니다.",
          "correct": true,
          "explanation_md": "고차원에서 무작정 앞 좌표만 고르면 위험합니다. PCA는 데이터를 먼저 살펴보고 실제로 가장 많이 변하는(분산이 큰) 방향을 새 축으로 정합니다.",
          "id": "a"
        },
        {
          "body_md": "좌표축은 항상 서로 직교하지 않기 때문입니다.",
          "correct": false,
          "explanation_md": "표준 좌표축은 서로 직교합니다. 문제는 직교성이 아니라 그 축들이 **데이터의 구조를 반영하지 않는다**는 점입니다.",
          "id": "b"
        },
        {
          "body_md": "새 축을 쓰면 데이터의 차원이 저절로 줄기 때문입니다.",
          "correct": false,
          "explanation_md": "축을 바꾸는 것만으로는 차원이 줄지 않습니다. 줄이는 것은 그 뒤에 상위 축만 남기는 선택입니다.",
          "id": "c"
        },
        {
          "body_md": "좌표축을 쓰면 평균을 계산할 수 없기 때문입니다.",
          "correct": false,
          "explanation_md": "평균은 어느 축에서든 계산됩니다. PCA에서 평균을 빼는 것은 중심화 단계이지 축 선택의 이유가 아닙니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "PCA가 좌표축을 그대로 쓰지 않고 새 축을 찾는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "pca",
      "concept_tags": [
        "math.pca"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "무엇이 사라졌는지는 재구성 오차와 downstream 지표로 따로 확인합니다. EVR 하나로 결론을 넓히지 않는 것이 이 절의 태도입니다.",
      "hint_md": "설명된 분산 비율(EVR)이 세는 대상이 무엇인지부터 짚어 보세요.",
      "id": "quiz-math-advanced-linalg-dimreduction-4-002",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "남긴 축이 전체 **분산**의 99.3%를 담는다는 것까지입니다.",
          "correct": true,
          "explanation_md": "EVR은 분산의 몫입니다. 본문이 못 박은 대로 정보·레이블·쌍별 거리·이웃 순서의 보존율은 아닙니다.",
          "id": "a"
        },
        {
          "body_md": "점 사이 거리가 99.3% 보존된다는 것",
          "correct": false,
          "explanation_md": "거리 보존은 별개의 문제입니다. 투영으로 사라진 성분이 특정 쌍의 거리를 크게 바꿀 수 있습니다.",
          "id": "b"
        },
        {
          "body_md": "원래 데이터의 정보 99.3%가 남는다는 것",
          "correct": false,
          "explanation_md": "\"정보\"는 분산보다 넓은 말입니다. 분산이 작은 방향에 결정적인 레이블 구분이 실려 있을 수 있습니다.",
          "id": "c"
        },
        {
          "body_md": "이웃 관계가 99.3% 유지된다는 것",
          "correct": false,
          "explanation_md": "2차원으로 줄인 결과가 보기 좋아도 원래 이웃 관계가 보존됐다고 단정하지 않습니다. trustworthiness·거리 왜곡·과제 성능을 따로 봐야 합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "PC1이 분산의 99.3%를 담는다는 결과를 얻었습니다. 이 값으로 주장할 수 있는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "pca",
      "concept_tags": [
        "math.pca",
        "math.eigenvector"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "7.2에서 배운 고유벡터가 여기서 곧바로 쓰입니다 — 공분산 행렬의 고유벡터가 데이터가 가장 많이 퍼진 방향입니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-4-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "평균을 뺀 데이터의 공분산 행렬",
          "correct": true,
          "explanation_md": "중심화한 데이터의 공분산 행렬에서 고유값이 큰 고유벡터부터 고릅니다. 그 고유값이 곧 해당 방향의 분산입니다.",
          "id": "a"
        },
        {
          "body_md": "원본 데이터 행렬 그 자체",
          "correct": false,
          "explanation_md": "데이터 행렬은 보통 정사각이 아니라 고유벡터를 직접 정의할 수 없습니다. 공분산 행렬을 거치는 이유가 이것입니다.",
          "id": "b"
        },
        {
          "body_md": "단위행렬",
          "correct": false,
          "explanation_md": "단위행렬의 고유벡터는 모든 방향이라 아무 정보도 주지 않습니다. 데이터의 구조가 들어간 행렬이어야 합니다.",
          "id": "c"
        },
        {
          "body_md": "평균을 빼지 않은 원자료의 상관행렬",
          "correct": false,
          "explanation_md": "중심화가 빠지면 원점에서 멀리 떨어진 위치 자체가 큰 방향으로 잡혀, 데이터의 퍼짐이 아니라 평균의 위치를 주성분으로 고르게 됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "PCA의 주성분은 어떤 행렬의 고유벡터일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "low-rank-approximation",
      "concept_tags": [
        "math.low-rank-approximation",
        "math.svd"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "저랭크 근사의 힘은 \"자른다\"가 아니라 \"**SVD가 이미 정렬해 준 순서대로** 자른다\"에서 나옵니다. 중요도 순서표가 없다면 어느 $k$개를 남길지 고를 근거도 없습니다.",
      "hint_md": "$\\Sigma$의 대각선에 특이값이 어떤 순서로 놓여 있었는지 떠올려 보세요.",
      "id": "quiz-math-advanced-linalg-dimreduction-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "앞쪽 조각일수록 계산이 빨라서 앞에서 자릅니다.",
          "correct": false,
          "explanation_md": "자르는 위치가 계산 속도를 정하는 것이 아닙니다. 어느 $k$개를 남기든 저장하는 조각의 크기는 같습니다 — 앞에서 자르는 이유는 비용이 아니라 **남는 정보의 양**입니다.",
          "id": "a"
        },
        {
          "body_md": "SVD가 특이값을 큰 것부터 정렬해 주므로, 앞쪽이 원본을 가장 강하게 설명하는 방향이기 때문입니다.",
          "correct": true,
          "explanation_md": "SVD는 $\\sigma_1 \\ge \\sigma_2 \\ge \\dots \\ge 0$ 순서로 조각을 내놓습니다. 앞쪽 조각이 행렬의 구조를 크게 설명하고 뒤쪽은 상대적으로 작은 흔들림이므로, 같은 개수를 남긴다면 앞에서 자르는 편이 원본에 가장 가깝습니다.",
          "id": "b"
        },
        {
          "body_md": "뒤쪽 특이값은 항상 노이즈라서 버려도 정보 손실이 없기 때문입니다.",
          "correct": false,
          "explanation_md": "\"항상\"이 지나칩니다. 본문의 흔한 오해에서 짚었듯, 작은 특이값이 영향이 작은 경우가 많을 뿐 문제에 따라 중요한 신호일 수 있습니다. 그리고 $k$가 원래 rank보다 작으면 손실은 실제로 발생합니다 — 저랭크 근사는 무손실 압축이 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "$k$를 크게 잡을수록 원본에 가까워지므로, 앞에서 잘라야 $k$를 키울 수 있기 때문입니다.",
          "correct": false,
          "explanation_md": "$k$를 키우는 것과 어디서 자르는지는 별개의 선택입니다. 이 문항이 묻는 것은 \"$k$개를 남긴다면 **어느** $k$개인가\"이고, 그 답의 근거는 SVD가 매겨 준 중요도 순서입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "rank-$k$ 근사가 SVD 조각을 **앞에서부터** $k$개 자르는 이유로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "low-rank-approximation",
      "concept_tags": [
        "math.low-rank-approximation"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "\"작아졌다\"를 한 조각으로 오해하기 쉽지만, 복원에 필요한 것은 **세 조각 전부**입니다. 그래서 정확 저장량이 $k(m+n)+k$로 세 항의 합입니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-5-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "$U_k$ 하나면 됩니다. 나머지는 $U_k$로부터 다시 계산할 수 있습니다.",
          "correct": false,
          "explanation_md": "$U_k$만으로는 복원이 되지 않습니다. $U_k$는 방향만 담고 있고, 각 방향을 얼마나 늘릴지($\\Sigma_k$)와 어떤 입력 방향에 대응하는지($V_k^T$)가 없으면 $A$를 되살릴 수 없습니다.",
          "id": "a"
        },
        {
          "body_md": "$U_k$, $\\Sigma_k$, $V_k^T$ 세 조각을 모두 저장합니다.",
          "correct": true,
          "explanation_md": "rank-$k$ 근사는 $A \\approx U_k \\Sigma_k V_k^T$이므로 세 조각이 모두 있어야 곱해서 복원할 수 있습니다. 그래서 저장량도 세 조각을 각각 세어 $k(m+n)+k$가 됩니다 — 마지막 $+k$가 $\\Sigma_k$의 대각 원소입니다.",
          "id": "b"
        },
        {
          "body_md": "원본 $A$와 세 조각을 함께 저장합니다.",
          "correct": false,
          "explanation_md": "원본을 계속 들고 있으면 저장량을 줄이려는 목적 자체가 사라집니다. 저랭크 근사는 원본을 **대신하는** 표현이지 원본에 덧붙이는 정보가 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "$k \\times k$ 크기의 작은 행렬 하나만 저장합니다.",
          "correct": false,
          "explanation_md": "$k \\times k$인 것은 $\\Sigma_k$뿐이고, 그것도 대각선만 쓰므로 실제 값은 $k$개입니다. $U_k$와 $V_k^T$는 원래 행렬의 변 $m$, $n$을 그대로 한쪽에 갖고 있어서 $k \\times k$로 줄어들지 않습니다 — 저장량이 $k$만이 아니라 $k(m+n)$에 비례하는 이유입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "행렬 $A$를 rank-$k$ 근사로 바꿔 저장하려고 합니다. 실제로 저장해야 하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "low-rank-approximation",
      "concept_tags": [
        "math.low-rank-approximation"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"낮은 rank로 간다\"는 발상은 같지만 적용하는 **대상**이 다릅니다 — 저랭크 근사는 완성된 행렬을, LoRA는 앞으로 일어날 변화량을 낮은 rank로 둡니다. LoRA의 자세한 구조는 다음 절에서 다룹니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-5-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문이 짚은 차이가 정확히 이 지점입니다. LoRA는 $W$를 자르지 않습니다 — $W$는 그대로 두고 **업데이트** $\\Delta W$를 낮은 rank의 두 행렬 곱 $BA$로 두어 처음부터 학습합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 저랭크 근사는 이미 있는 행렬을 사후에 요약하지만, LoRA는 $W$ 전체를 새로 학습하는 대신 $\\Delta W \\approx BA$라는 낮은 rank의 변화량만 학습합니다. 덕분에 학습 파라미터와 저장 용량이 줄어듭니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "LoRA는 이미 학습된 가중치 행렬 $W$에 SVD를 적용해 뒤쪽 조각을 잘라내는 방법입니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "ai-link-recsys-lora-spectral",
      "concept_tags": [
        "math.svd",
        "math.low-rank-approximation"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "구조도의 왼쪽 세로줄이 이 장의 흐름이고, 오른쪽 세 상자가 그 흐름이 실제 시스템에서 갖는 얼굴입니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-6-001",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "거대한 행렬을 소수의 축으로 요약해 읽고, 그 축 위에서 판단한다.",
          "correct": true,
          "explanation_md": "기저·고유벡터·SVD·PCA·저랭크 근사가 따로 배울 때는 분리된 공식 같지만, AI 시스템 안에서는 \"큰 행렬에서 중요한 방향을 찾는다\"는 한 줄로 이어집니다.",
          "id": "a"
        },
        {
          "body_md": "세 기술 모두 같은 손실 함수로 학습한다.",
          "correct": false,
          "explanation_md": "학습 목표는 제각각입니다. 공통점은 목적 함수가 아니라 데이터를 읽는 구조입니다.",
          "id": "b"
        },
        {
          "body_md": "세 기술 모두 행렬의 역행렬을 계산한다.",
          "correct": false,
          "explanation_md": "역행렬은 등장하지 않습니다. 오히려 되돌릴 수 없는 큰 행렬을 다루는 상황에서 쓰입니다.",
          "id": "c"
        },
        {
          "body_md": "세 기술 모두 데이터의 차원을 2차원으로 줄인다.",
          "correct": false,
          "explanation_md": "축의 개수는 응용마다 다릅니다. 2차원은 시각화용 선택일 뿐 공통 성질이 아닙니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "추천시스템의 잠재요인, LoRA의 $\\Delta W = BA$, 그래프 spectral clustering을 하나의 렌즈로 묶는 문장은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "ai-link-recsys-lora-spectral",
      "concept_tags": [
        "math.svd",
        "math.recsys"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "7.5의 $k$ 다이얼이 여기서는 잠재요인의 개수가 됩니다 — 적게 잡으면 가볍고 거칠며, 많이 잡으면 정교하고 무겁습니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-6-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "취향이 상대적으로 적은 수의 잠재요인으로 설명된다고 보는 것입니다.",
          "correct": true,
          "explanation_md": "\"액션 선호\", \"코미디 선호\" 같은 소수의 축으로 거대한 평점표를 설명할 수 있다는 가정입니다. 그래서 표를 사용자 요인 행렬과 아이템 요인 행렬의 곱으로 봅니다.",
          "id": "a"
        },
        {
          "body_md": "평점표의 빈칸이 실제로 0점이라고 보는 것입니다.",
          "correct": false,
          "explanation_md": "빈칸은 \"평가하지 않음\"이지 0점이 아닙니다. 저랭크 관점은 빈칸의 값을 단정하는 것이 아니라 구조를 가정하는 것입니다.",
          "id": "b"
        },
        {
          "body_md": "모든 사용자의 취향이 같다고 보는 것입니다.",
          "correct": false,
          "explanation_md": "취향이 같다면 요인이 하나면 충분합니다. 저랭크는 \"적다\"이지 \"하나\"가 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "평점표를 완벽히 복원할 수 있다고 보는 것입니다.",
          "correct": false,
          "explanation_md": "저랭크 근사는 무손실 복원이 아닙니다. 목적은 완벽한 복원이 아니라 비용 대비 충분히 좋은 근사입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "추천시스템에서 사용자 × 아이템 평점표를 저랭크로 보는 관점의 의미는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.advanced-linalg-dimreduction",
      "bound_section": "ai-link-recsys-lora-spectral",
      "concept_tags": [
        "math.eigenvector",
        "math.spectral-clustering"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "각 절을 따로 외우지 않아도 구조도 하나로 연결이 잡힙니다 — eigenvector는 spectral clustering으로, SVD는 추천 잠재요인으로, low-rank는 LoRA로 이어집니다.",
      "id": "quiz-math-advanced-linalg-dimreduction-6-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "고유벡터 — 그래프에서 얻은 행렬의 고유벡터를 군집 축으로 씁니다.",
          "correct": true,
          "explanation_md": "구조도에서 eigenvector가 spectral clustering으로 이어집니다. 노드를 그 고유벡터 좌표에 놓으면 연결이 약한 지점에서 자연스럽게 갈립니다.",
          "id": "a"
        },
        {
          "body_md": "broadcasting — 크기가 다른 배열을 맞춰 인접행렬을 만듭니다.",
          "correct": false,
          "explanation_md": "broadcasting은 2장의 배열 문법이고 이 장의 도구가 아닙니다. spectral clustering의 핵심은 축을 찾는 일입니다.",
          "id": "b"
        },
        {
          "body_md": "gradient — 손실을 줄이는 방향으로 군집을 옮깁니다.",
          "correct": false,
          "explanation_md": "spectral clustering은 gradient 기반 학습이 아니라 행렬의 고유구조를 직접 계산하는 방법입니다.",
          "id": "c"
        },
        {
          "body_md": "조건수 — 그래프의 민감도를 재어 군집을 나눕니다.",
          "correct": false,
          "explanation_md": "조건수는 계산의 민감도를 진단하는 값이고 군집 축을 주지 않습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "그래프 spectral clustering이 이 장의 도구 중 어느 것과 직접 이어지는지 옳게 짝지은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.data-representation": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "sets-and-data",
      "concept_tags": [
        "math.sets"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "집합은 데이터의 위치가 아니라 원소의 소속 여부를 표현합니다. 이 관점이 있어야 훈련·시험 분할을 '겹쳤는가·빠졌는가'로 검사할 수 있습니다.",
      "id": "quiz-math-data-representation-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "이 원소가 몇 번째에 있는가?",
          "correct": false,
          "explanation_md": "순서는 집합이 답하는 질문이 아닙니다. 그래서 $\\{a,b\\}$와 $\\{b,a\\}$가 같은 집합입니다. 몇 번째인지가 필요할 때는 리스트·배열처럼 순서를 유지하는 저장 구조를 씁니다.",
          "id": "a"
        },
        {
          "body_md": "이 원소가 들어 있는가?",
          "correct": true,
          "explanation_md": "집합은 소속 여부를 참·거짓으로 판단하는 언어입니다. 그래서 순서와 중복을 구별하지 않고, $\\{a,a,b\\}=\\{a,b\\}$가 됩니다.",
          "id": "b"
        },
        {
          "body_md": "이 원소가 몇 번 들어 있는가?",
          "correct": false,
          "explanation_md": "중복 횟수도 집합이 구별하지 않습니다. $\\{a,a,b\\}$와 $\\{a,b\\}$는 같은 집합이며, 실제로 파이썬 `set`으로 바꾸면 중복이 저절로 사라집니다.",
          "id": "c"
        },
        {
          "body_md": "이 원소를 어떤 자료구조에 저장했는가?",
          "correct": false,
          "explanation_md": "저장 구조는 집합보다 나중 문제입니다. 본문의 표현대로 **개념은 집합으로 세우고 저장은 목적에 맞는 구조를 고릅니다** — 집합은 저장 모양보다 먼저 '무엇이 들어 있는지'를 정합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "집합이 데이터를 볼 때 **먼저 답하는 질문**은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "sets-and-data",
      "concept_tags": [
        "math.sets",
        "math.train-test-split"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "좋은 분할은 두 질문을 통과합니다 — 빠진 원소가 없는가($\\cup$가 전체인가), 겹친 원소가 없는가($\\cap$가 공집합인가). 두 집합에 동시에 속한 원소가 없다는 확인은 두 번째 질문에 대한 답입니다.",
      "hint_md": "분할을 검사하는 두 질문 중 어느 쪽이 '겹침'에 대한 것이었는지 떠올려 보세요.",
      "id": "quiz-math-data-representation-1-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "$D_{\\text{train}} \\cup D_{\\text{test}} = D$ — 빠진 원소가 없다는 것",
          "correct": false,
          "explanation_md": "빠짐 여부는 합집합이 전체를 덮는지로 봅니다. 빠짐 여부의 근거는 두 집합이 겹치지 않는다는 사실이 아니라 96 + 24 = 120으로 **전체 개수가 유지된다**는 쪽입니다.",
          "id": "a"
        },
        {
          "body_md": "$D_{\\text{train}} \\cap D_{\\text{test}} = \\varnothing$ — 겹친 원소가 없다는 것",
          "correct": true,
          "explanation_md": "한 점이 두 표식을 동시에 갖지 못한다는 것은 어떤 원소도 두 집합에 함께 속하지 않는다는 뜻이고, 그것이 곧 교집합이 비어 있다는 조건입니다. 이 조건이 깨지면 데이터 누수입니다.",
          "id": "b"
        },
        {
          "body_md": "두 부분집합의 크기가 같다는 것",
          "correct": false,
          "explanation_md": "96과 24로 크기는 다릅니다. 분할이 요구하는 것은 크기가 같은 것이 아니라 **겹치지 않고 빠짐없이** 덮는 것입니다.",
          "id": "c"
        },
        {
          "body_md": "훈련 집합이 시험 집합의 부분집합이라는 것",
          "correct": false,
          "explanation_md": "정반대 상황입니다. 한쪽이 다른 쪽의 부분집합이라면 두 집합이 겹친다는 뜻이고, 그것이 바로 피하려는 데이터 누수입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "전체 데이터 120개를 훈련 96개와 시험 24개로 나눴습니다. 확인해 보니 어떤 원소도 두 집합에 동시에 속하지 않았습니다. 이 사실이 확인해 주는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.data-representation",
      "bound_section": "sets-and-data",
      "concept_tags": [
        "math.sets"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "수학의 집합과 실제 저장 구조는 역할이 다릅니다. 집합은 '무엇이 들어 있는가'를 판단하고, 배열은 '몇 번째인가'를 유지합니다.",
      "id": "quiz-math-data-representation-1-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "`set`은 **검사할 때** 쓰는 도구입니다. 중복 제거·부분집합·교집합 확인에는 좋지만, 배치 순서나 '92번째 샘플'처럼 위치가 필요한 저장에는 순서가 사라져 쓸 수 없습니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "본문이 구분한 그대로입니다 — 개념은 집합으로 세우고, 저장은 목적에 맞는 구조를 고릅니다. 누수·중복 검사에는 `set`을, 순서가 필요한 학습 파이프라인에는 리스트·배열을 씁니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "파이썬 `set`이 중복을 없애 주므로, 모델에 넣을 데이터도 항상 리스트 대신 `set`으로 저장하는 편이 낫습니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "scalar-vector-matrix-tensor",
      "concept_tags": [
        "math.tensor",
        "math.axis"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "축의 개수와 각 축의 길이는 다른 정보입니다. 축의 개수는 '숫자를 찾는 데 인덱스가 몇 개 필요한가', 각 축의 길이는 '그 방향에 칸이 몇 개인가'를 말합니다.",
      "id": "quiz-math-data-representation-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "인덱스 1개 — 전체를 한 줄로 세면 되기 때문입니다.",
          "correct": false,
          "explanation_md": "한 줄로 펴서 세는 것은 shape을 바꾸는 별개의 연산입니다. 지금 이 구조에서 숫자를 찾으려면 축의 개수만큼 인덱스가 필요합니다.",
          "id": "a"
        },
        {
          "body_md": "인덱스 3개 — 몇 번째 시험·몇 번째 학생·몇 번째 과목",
          "correct": true,
          "explanation_md": "축이 3개이므로 각 축에서 위치를 하나씩 정해야 숫자 하나가 결정됩니다. 축의 개수가 곧 '숫자를 찾는 데 필요한 인덱스 개수'입니다.",
          "id": "b"
        },
        {
          "body_md": "인덱스 2개 — 행과 열만 있으면 표에서 찾을 수 있습니다.",
          "correct": false,
          "explanation_md": "행·열 2개로는 성적표 한 장 안에서만 찾을 수 있습니다. 시험이 2회분 쌓여 있어 '어느 장인가'를 정하는 축이 하나 더 필요합니다.",
          "id": "c"
        },
        {
          "body_md": "인덱스 9개 — 2 + 4 + 3만큼 필요합니다.",
          "correct": false,
          "explanation_md": "`(2, 4, 3)`의 숫자들은 **각 축의 길이**이지 인덱스의 개수가 아닙니다. 필요한 인덱스 개수는 축의 개수, 즉 괄호 안 숫자의 **개수**인 3입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "어떤 텐서의 `shape`이 `(2, 4, 3)`이고 세 축이 각각 시험·학생·과목을 뜻합니다. 이 안에서 숫자 하나를 지목하려면 무엇이 필요할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "scalar-vector-matrix-tensor",
      "concept_tags": [
        "math.tensor",
        "math.shape"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "`ndim`은 축이 몇 개인지, `shape`은 그 축들이 각각 몇 칸인지를 말합니다. 둘을 섞으면 모델 입력 규격을 맞출 때 바로 어긋납니다.",
      "id": "quiz-math-data-representation-2-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "행과 열의 크기를 알 수 있습니다.",
          "correct": false,
          "explanation_md": "축이 2개라는 사실과 각 축이 몇 칸인지는 별개입니다. $(4,3)$도 $(1000,768)$도 모두 `ndim=2`입니다.",
          "id": "a"
        },
        {
          "body_md": "축이 2개, 즉 행렬이라는 것까지만 알 수 있습니다.",
          "correct": true,
          "explanation_md": "`ndim`은 축의 **개수**만 말합니다. 각 축에 칸이 몇 개인지는 shape을 봐야 알 수 있고, 그래서 다음 절에서 shape을 따로 다룹니다.",
          "id": "b"
        },
        {
          "body_md": "원소의 총 개수를 알 수 있습니다.",
          "correct": false,
          "explanation_md": "총 개수는 각 축의 길이를 곱해야 나옵니다. 축이 2개라는 사실만으로는 곱할 값을 모릅니다.",
          "id": "c"
        },
        {
          "body_md": "이 배열이 텐서가 아니라 행렬이라는 것을 알 수 있습니다.",
          "correct": false,
          "explanation_md": "행렬은 텐서가 아닌 것이 아니라 **2축 텐서**입니다. 프레임워크는 스칼라·벡터·행렬을 모두 텐서 계열로 다루며, 축의 개수만 다릅니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "어떤 배열이 `ndim = 2`라는 것만 알고 있습니다. 이 정보로 알 수 있는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.data-representation",
      "bound_section": "scalar-vector-matrix-tensor",
      "concept_tags": [
        "math.tensor"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "네 구조는 다른 종류가 아니라 축이 0·1·2·3개로 늘어난 같은 계열입니다. 이 관점이 있어야 컬러 이미지(3축)에 배치 축이 붙어 4축이 되는 상황을 자연스럽게 읽습니다.",
      "id": "quiz-math-data-representation-2-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "프레임워크는 스칼라·벡터·행렬을 포함해 숫자 배열을 모두 텐서라고 부릅니다. 서로 다른 자료형이 아니라 **축의 개수만 다른 같은 계열**입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 스칼라는 0축 텐서, 벡터는 1축 텐서, 행렬은 2축 텐서입니다. 그래서 4축 이상이 나와도 '각 축이 무엇을 뜻하는지'만 말할 수 있으면 같은 방식으로 읽습니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "딥러닝 프레임워크에서 스칼라와 벡터는 텐서와 다른 자료형이라, 텐서라고 부르지 않습니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "shape",
      "concept_tags": [
        "math.shape",
        "math.reshape"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "reshape 전후에 숫자의 값과 개수는 같고, 달라지는 것은 축별 배치뿐입니다. 그래서 판단 기준도 오직 총 원소 수입니다.",
      "id": "quiz-math-data-representation-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "축의 개수가 같아야 합니다.",
          "correct": false,
          "explanation_md": "문두의 예가 반례입니다. $(2,6)$은 2축, $(12,)$는 1축인데도 reshape가 됩니다. 축의 개수는 바뀌어도 됩니다.",
          "id": "a"
        },
        {
          "body_md": "바꾸기 전후의 축 길이 곱, 즉 총 원소 수가 같아야 합니다.",
          "correct": true,
          "explanation_md": "reshape는 숫자를 새로 만들거나 버리지 않고 자리만 바꾸는 연산이라, 담을 칸의 총수가 같아야 성립합니다. 세 모양이 모두 원소 12개를 유지하는 이유입니다.",
          "id": "b"
        },
        {
          "body_md": "새 shape의 각 축 길이가 원래 축 길이보다 작아야 합니다.",
          "correct": false,
          "explanation_md": "$(2,6) \\to (3,4)$에서 첫 축은 2에서 3으로 **늘어났습니다**. 개별 축은 커져도 되고, 조건은 곱에만 걸립니다.",
          "id": "c"
        },
        {
          "body_md": "원소의 순서가 바뀌지 않아야 합니다.",
          "correct": false,
          "explanation_md": "순서 보존은 조건이 아니라 결과 쪽 이야기입니다. reshape의 성립 여부를 정하는 것은 총 칸 수가 맞는지이며, 12칸을 15칸에 놓으려 하면 그 순간 불가능해집니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "숫자 0부터 11까지 열두 개가 든 배열의 모양을 $(2,6) \\to (12,) \\to (3,4)$로 바꿔도 원소는 그대로 열두 개입니다. reshape가 가능한지 판단하는 기준은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "shape",
      "concept_tags": [
        "math.shape"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "$(4,3)$은 \"4와 3\"이 아니라 \"첫 축 4칸, 둘째 축 3칸\"입니다. 자리와 의미가 묶여 있다는 점이 shape을 계약으로 만듭니다.",
      "id": "quiz-math-data-representation-3-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "축 순서와 각 축의 길이를 함께 기록하기 때문입니다.",
          "correct": true,
          "explanation_md": "shape의 각 숫자는 정해진 한 축에 1:1로 대응합니다. 그래서 위치마다 의미가 정해진 데이터 계약이 되고, 축 순서를 바꾸면 데이터 해석도 달라집니다.",
          "id": "a"
        },
        {
          "body_md": "shape을 보면 안에 들어 있는 값의 범위를 알 수 있기 때문입니다.",
          "correct": false,
          "explanation_md": "shape은 칸의 배치만 말하고 값에 대해서는 아무것도 말하지 않습니다. 같은 $(4,3)$ 안에 어떤 숫자가 들어 있는지는 별개의 정보입니다.",
          "id": "b"
        },
        {
          "body_md": "shape이 모델의 파라미터 수를 결정하기 때문입니다.",
          "correct": false,
          "explanation_md": "이 절은 데이터 덩어리의 모양을 읽는 이야기이고, 모델 파라미터는 아직 등장하지 않았습니다. shape이 라벨인 이유는 축과 길이를 짝지어 기록한다는 성질 자체에 있습니다.",
          "id": "c"
        },
        {
          "body_md": "shape의 숫자를 자유롭게 재배열해도 같은 데이터를 뜻하기 때문입니다.",
          "correct": false,
          "explanation_md": "정반대입니다. 축은 물리적 방향이 아니라 '배치·길이·특징'처럼 자리마다 의미가 고정된 계약이라, 순서를 바꾸면 다른 데이터가 됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "shape이 \"숫자 몇 개의 묶음\"이 아니라 **라벨**이라고 말하는 이유로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "shape",
      "concept_tags": [
        "math.shape"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "축의 개수는 구조의 종류를, shape은 실제 크기를 말합니다. 딥러닝 코드에서 만나는 모양 불일치 오류는 대부분 후자를 확인하지 않아 생깁니다.",
      "id": "quiz-math-data-representation-3-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "같은 2축이라도 $(4,3)$과 $(1000,768)$은 전혀 다른 입력이기 때문입니다.",
          "correct": true,
          "explanation_md": "축의 개수만 맞아서는 모델 입력 규격을 만족했다고 할 수 없습니다. 축별 칸 수까지 맞아야 계산이 성립하고, 모양 불일치 오류도 shape을 추적해야 잡힙니다.",
          "id": "a"
        },
        {
          "body_md": "`ndim`은 값이 자주 바뀌지만 shape은 고정되기 때문입니다.",
          "correct": false,
          "explanation_md": "둘 다 데이터에 따라 정해지는 값이고, 오히려 shape이 연산마다 바뀌는 쪽입니다. 확인해야 하는 이유는 변동성이 아니라 **`ndim`이 담지 못하는 정보가 있기 때문**입니다.",
          "id": "b"
        },
        {
          "body_md": "shape을 알면 배열에 들어 있는 값까지 알 수 있기 때문입니다.",
          "correct": false,
          "explanation_md": "shape은 칸의 배치만 알려 줍니다. 값은 shape과 무관하며, 이 절에서 shape이 답하는 질문은 '계산할 수 있는 모양인가'입니다.",
          "id": "c"
        },
        {
          "body_md": "shape이 같으면 reshape 없이 어떤 연산이든 가능하기 때문입니다.",
          "correct": false,
          "explanation_md": "shape이 같다는 것은 모양이 같다는 뜻일 뿐, 모든 연산의 성립 조건은 아닙니다. 이 절이 말하는 것은 shape이 '모델 입력 규격을 맞추고 오류를 추적하는 근거'라는 점까지입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "모델에 데이터를 넣기 전에 `ndim`이 아니라 shape까지 확인해야 하는 이유로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "norm-and-distance",
      "concept_tags": [
        "math.norm",
        "math.distance"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "그래서 norm 값이나 거리를 말할 때는 **어떤 norm인지** 함께 밝혀야 합니다. 숫자만으로는 크기가 정해지지 않습니다.",
      "hint_md": "세 상태에서 바뀐 것은 점이 아니라 무엇이었는지 보세요.",
      "id": "quiz-math-data-representation-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "두 점의 좌표가 상태마다 조금씩 달라지기 때문입니다.",
          "correct": false,
          "explanation_md": "두 끝점은 바뀌지 않았습니다. 요점이 바로 '같은 두 점인데도' 값이 갈린다는 점입니다.",
          "id": "a"
        },
        {
          "body_md": "차이 벡터는 같지만 어떤 norm으로 재는지가 다르기 때문입니다.",
          "correct": true,
          "explanation_md": "거리는 차이 벡터 $(3,4)$의 norm입니다. L2로 재면 $\\sqrt{3^2+4^2}=5$, L1으로 재면 $|3|+|4|=7$입니다 — 자의 규칙이 다르면 같은 대상도 다른 크기를 냅니다.",
          "id": "b"
        },
        {
          "body_md": "L1이 L2보다 항상 부정확하기 때문입니다.",
          "correct": false,
          "explanation_md": "정확·부정확의 문제가 아닙니다. 둘은 서로 다른 측정 규칙이고, 격자를 따라 움직이는 상황에서는 L1이 오히려 맞는 자입니다.",
          "id": "c"
        },
        {
          "body_md": "L2는 거리이고 L1은 크기라서 애초에 다른 것을 재기 때문입니다.",
          "correct": false,
          "explanation_md": "둘 다 거리로 쓸 수 있습니다. 거리는 '차이 벡터에 norm을 적용한 값'이고, 그 norm 자리에 L2를 넣든 L1을 넣든 거리입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "두 점 $(0,0)$과 $(3,4)$ 사이의 거리를 쟀더니 한 번은 $5$, 다른 한 번은 $7$이 나왔습니다. 두 점은 바뀌지 않았습니다. 값이 갈리는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "norm-and-distance",
      "concept_tags": [
        "math.distance"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "거리 = 차이 벡터의 norm. 이 한 문장이 L2든 L1이든 공통으로 적용되며, 바뀌는 것은 마지막 norm의 종류뿐입니다.",
      "id": "quiz-math-data-representation-4-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "$a$와 $b$의 norm을 각각 구한 뒤 그 차이를 잽니다.",
          "correct": false,
          "explanation_md": "각자의 크기를 재서 빼면 방향 정보가 사라집니다. 길이가 같고 방향만 다른 두 벡터는 이 방식에서 거리 0이 되어 버립니다.",
          "id": "a"
        },
        {
          "body_md": "먼저 성분별 차이 $b-a$를 만든 뒤, 그 차이 벡터의 norm을 잽니다.",
          "correct": true,
          "explanation_md": "거리는 차이 벡터의 norm입니다. 그래서 코드에서도 `np.linalg.norm`에 원래 두 벡터가 아니라 **차이 벡터**를 넣습니다.",
          "id": "b"
        },
        {
          "body_md": "$a$와 $b$의 성분을 각각 더한 뒤 두 합의 차를 구합니다.",
          "correct": false,
          "explanation_md": "성분을 먼저 합치면 서로 다른 축의 차이가 상쇄될 수 있습니다. 거리는 축마다 차이를 남긴 채 하나의 크기로 요약해야 합니다.",
          "id": "c"
        },
        {
          "body_md": "두 벡터를 곱한 뒤 그 결과의 norm을 잽니다.",
          "correct": false,
          "explanation_md": "곱은 이 절의 거리 정의에 등장하지 않습니다. 두 벡터를 곱하는 계산(내적)은 다음 절의 코사인 유사도에서 다른 목적으로 쓰입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "shape이 같은 두 벡터 $a$, $b$의 거리를 구하는 순서로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.data-representation",
      "bound_section": "norm-and-distance",
      "concept_tags": [
        "math.norm"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "norm은 하나의 값이 아니라 규칙의 이름입니다. 임베딩 검색에서 어떤 거리로 후보를 골랐는지가 결과를 바꾸는 이유도 같습니다.",
      "id": "quiz-math-data-representation-4-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "같은 벡터 $v=(1,2,2)$도 L2로 재면 3, L1으로 재면 5입니다. 어떤 자로 쟀는지를 빼면 숫자만으로는 크기가 정해지지 않습니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. norm은 '벡터의 크기를 재는 **규칙**'이고 규칙이 여러 개이므로, 값과 함께 어떤 norm인지 밝혀야 말이 완결됩니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "\"이 벡터의 크기는 3입니다\"라는 말은 그 자체로 벡터의 크기를 정확히 전달합니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "similarity-cosine",
      "concept_tags": [
        "math.cosine-similarity"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "활동량이 10배 달라도 액션·로맨스의 비율이 같으면 같은 방향입니다. 크기를 무시하고 방향만 비교하려는 상황에서 코사인을 고르는 이유가 여기 있습니다.",
      "id": "quiz-math-data-representation-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "두 벡터의 성분 합이 비슷하기 때문입니다.",
          "correct": false,
          "explanation_md": "합은 10과 100으로 10배 차이입니다. 코사인이 보는 것은 합이나 크기가 아니라 성분 사이의 **비율**이 만드는 방향입니다.",
          "id": "a"
        },
        {
          "body_md": "$B$가 $A$의 양의 배수라서 방향이 같기 때문입니다.",
          "correct": true,
          "explanation_md": "$B=10A$이므로 길이만 10배 늘었고 방향은 그대로입니다. 코사인 유사도는 길이를 나누어 없애고 각도만 남기므로 $0°$, 즉 $1.00$이 됩니다.",
          "id": "b"
        },
        {
          "body_md": "두 벡터의 L2 거리가 0이기 때문입니다.",
          "correct": false,
          "explanation_md": "L2 거리는 0이 아니라 꽤 큽니다. 거리는 두 사람을 멀다고 보고 코사인은 같다고 보는 이 차이가, 이 절이 코사인을 따로 배우는 이유입니다.",
          "id": "c"
        },
        {
          "body_md": "코사인 유사도는 항상 양수라 최대값이 나오기 때문입니다.",
          "correct": false,
          "explanation_md": "코사인 유사도는 $-1$까지 내려갑니다. 반대 방향이면 $-1.00$이고, 직각이면 $0.00$입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "취향 벡터 $A=(8,2)$와 $B=(80,20)$이 있습니다. 코사인 유사도가 $1$이 나오는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "similarity-cosine",
      "concept_tags": [
        "math.cosine-similarity"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "분자는 길이와 각도를 함께 담고, 분모는 길이를 걷어냅니다. 남는 것이 방향의 닮음뿐이라 활동량이 다른 사용자도 같은 기준으로 비교됩니다.",
      "id": "quiz-math-data-representation-5-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "점수를 $0$과 $1$ 사이로 맞춰 줍니다.",
          "correct": false,
          "explanation_md": "코사인 유사도의 범위는 $-1$부터 $1$까지입니다. 반대 방향에서 $-1$이 나오므로 0 아래로도 내려갑니다.",
          "id": "a"
        },
        {
          "body_md": "길이의 영향을 없애 방향만 남깁니다.",
          "correct": true,
          "explanation_md": "분자 $a \\cdot b$에는 두 벡터의 길이와 각도 정보가 함께 들어 있습니다. 두 길이로 나누면 길이가 약분되고 $\\cos\\theta$만 남습니다.",
          "id": "b"
        },
        {
          "body_md": "두 벡터의 차이 벡터를 만들어 줍니다.",
          "correct": false,
          "explanation_md": "차이 벡터는 앞 절의 거리에서 쓰던 것입니다. 코사인 유사도의 식에는 뺄셈이 등장하지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "영벡터를 안전하게 처리해 줍니다.",
          "correct": false,
          "explanation_md": "오히려 반대입니다. 영벡터는 길이가 0이라 분모가 0이 되어 **코사인 유사도를 정의할 수 없습니다** — 그래서 계산 전에 영벡터가 있는지 확인해야 합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "코사인 유사도 $\\cos\\theta = \\dfrac{a \\cdot b}{\\lVert a \\rVert \\lVert b \\rVert}$에서 분모가 하는 일은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "similarity-cosine",
      "concept_tags": [
        "math.cosine-similarity",
        "math.distance"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "무엇을 닮음으로 볼지에 따라 자를 고릅니다 — 크기 차이까지 보고 싶으면 거리, 비율만 보고 싶으면 코사인입니다. 검색·추천·RAG가 코사인을 자주 쓰는 이유입니다.",
      "id": "quiz-math-data-representation-5-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "L2 거리 — 값이 작을수록 닮은 것으로 봅니다.",
          "correct": false,
          "explanation_md": "L2 거리는 길이 차이도 함께 반영합니다. 비율이 같아도 활동량이 10배 차이면 멀다고 판단해, 묶고 싶은 두 사용자를 갈라놓습니다.",
          "id": "a"
        },
        {
          "body_md": "코사인 유사도 — 값이 클수록 닮은 것으로 봅니다.",
          "correct": true,
          "explanation_md": "코사인 유사도는 길이를 나누어 없애고 방향만 비교하므로, 활동량이 달라도 비율이 같으면 높은 점수를 줍니다. 이 절이 거리와 별개로 코사인을 배우는 이유가 정확히 이 상황입니다.",
          "id": "b"
        },
        {
          "body_md": "L1 거리 — 성분별 차이를 그대로 더해 봅니다.",
          "correct": false,
          "explanation_md": "L1도 거리라서 길이 차이를 반영합니다. 자의 규칙만 바뀔 뿐, 활동량 차이를 무시하지 못한다는 문제는 그대로입니다.",
          "id": "c"
        },
        {
          "body_md": "두 벡터의 shape이 같은지 확인하는 것으로 충분합니다.",
          "correct": false,
          "explanation_md": "shape이 같은지는 **비교가 가능한가**를 정하는 조건이고, 얼마나 닮았는지는 답해 주지 않습니다. 앞 절의 표현대로 shape은 '계산할 수 있나'를 담당합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "활동량은 크게 다르지만 취향의 비율이 비슷한 사용자들을 \"닮았다\"고 묶으려 합니다. 이 절의 내용에 비추어 적절한 기준은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "ai-link-embeddings",
      "concept_tags": [
        "math.embedding",
        "math.shape"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "$D$는 '누구 중에서', 숫자 그릇은 '어떻게 저장해', shape은 '계산할 수 있나', 거리·코사인은 '얼마나 닮았나'를 담당합니다. 이 장의 다섯 개념이 검색 한 번에 각자 다른 질문으로 모입니다.",
      "id": "quiz-math-data-representation-6-001",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "누구 중에서 고를 것인가",
          "correct": false,
          "explanation_md": "그 질문은 집합 $D$의 몫입니다. 후보의 경계를 먼저 정하지 않으면 답이 어디서 나올지 알 수 없습니다.",
          "id": "a"
        },
        {
          "body_md": "계산할 수 있는 모양인가",
          "correct": true,
          "explanation_md": "모든 문서 벡터와 질문 벡터의 성분 수가 같아야 비교가 성립합니다. 후보가 $N$개이고 벡터 길이가 $d$면 문서 행렬은 $(N,d)$, 질문 벡터는 $(d,)$입니다.",
          "id": "b"
        },
        {
          "body_md": "얼마나 닮았는가",
          "correct": false,
          "explanation_md": "닮음의 정도는 거리와 코사인 유사도가 답합니다. shape은 그 계산이 애초에 가능한지까지만 보장합니다.",
          "id": "c"
        },
        {
          "body_md": "어떤 자료구조에 저장할 것인가",
          "correct": false,
          "explanation_md": "저장 방식은 벡터·행렬·텐서라는 숫자 그릇이 맡습니다. shape은 그 그릇의 크기가 서로 맞물리는지를 봅니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "임베딩 검색 한 번에서 **shape**이 담당하는 질문은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.data-representation",
      "bound_section": "ai-link-embeddings",
      "concept_tags": [
        "math.embedding",
        "math.cosine-similarity"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "거리라면 작은 값, 코사인 유사도라면 큰 값을 고릅니다. 기준을 바꾸면 부등호의 방향도 함께 바뀐다는 점이 실무에서 자주 놓치는 지점입니다.",
      "id": "quiz-math-data-representation-6-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "그대로 최솟값을 고릅니다. 기준만 코사인으로 바꾸면 됩니다.",
          "correct": false,
          "explanation_md": "방향이 뒤집힙니다. 거리는 작을수록 가깝지만 코사인 유사도는 **클수록** 닮은 것이라, 최솟값을 고르면 가장 안 닮은 후보를 집게 됩니다.",
          "id": "a"
        },
        {
          "body_md": "최댓값을 고릅니다.",
          "correct": true,
          "explanation_md": "코사인 유사도는 같은 방향에서 $+1$로 가장 크므로, 점수가 가장 큰 후보를 고릅니다. 어떤 기준을 쓰느냐에 따라 고르는 방향이 뒤집힌다는 점을 함께 기억해야 합니다.",
          "id": "b"
        },
        {
          "body_md": "절댓값이 가장 큰 후보를 고릅니다.",
          "correct": false,
          "explanation_md": "절댓값을 쓰면 $-1$(정반대 방향)도 $+1$과 같은 점수로 취급됩니다. 정반대를 가리키는 후보를 가장 닮았다고 고르게 되므로 쓸 수 없습니다.",
          "id": "c"
        },
        {
          "body_md": "질의 $q$를 빼는 대신 더한 뒤 최솟값을 고릅니다.",
          "correct": false,
          "explanation_md": "코사인 유사도의 식에는 덧셈도 뺄셈도 없습니다. 내적을 두 길이의 곱으로 나눌 뿐이며, 바뀌는 것은 고르는 방향입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "후보를 고르는 식이 $\\hat{x} = \\arg\\min_{x \\in D} \\lVert x - q \\rVert$입니다. 거리 대신 코사인 유사도를 쓰면 이 식은 어떻게 바뀔까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.data-representation",
      "bound_section": "ai-link-embeddings",
      "concept_tags": [
        "math.embedding"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "임베딩 공간에서는 점의 가까움뿐 아니라 이동 방향도 관계를 설명할 수 있습니다. 다만 설명용 예시와 실제 모델의 성질을 구분해 두는 것이 이 절의 태도입니다.",
      "id": "quiz-math-data-representation-6-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문이 직접 못 박은 부분입니다. 이 좌표는 원리를 눈으로 확인하려고 손으로 정한 **2차원 설명용 fixture**이고, 실제 모델이 학습한 임베딩이 아닙니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 설명용 좌표이며, 실제 임베딩에서도 이런 관계가 언제나 정확히 성립한다고 보장하지 않습니다. 이 예시가 보여 주는 것은 '이동 방향이 의미 관계를 나타낼 수 있다'는 가능성까지입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "`king - man + woman ≈ queen`을 보여 주는 2차원 예시는, 실제 학습된 단어 임베딩에서 이 관계가 언제나 성립함을 보여 주는 근거입니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.functions-and-differentiation": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "model-is-a-function",
      "concept_tags": [
        "math.function",
        "math.activation"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "모델은 하나의 큰 함수이고 층은 그 함수를 조립하는 부품입니다. 활성화 함수는 그 조립이 직선을 넘어서게 해 주는 자리에 있습니다.",
      "id": "quiz-math-functions-and-differentiation-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "층 수만큼 표현력이 늘어 더 복잡한 경계를 만듭니다.",
          "correct": false,
          "explanation_md": "깊이가 표현력을 주는 것이 아닙니다. 활성화가 없으면 아무리 쌓아도 결국 직선 하나와 같은 함수가 되어, 층을 늘린 만큼의 이득이 사라집니다.",
          "id": "a"
        },
        {
          "body_md": "아무리 깊게 쌓아도 직선 하나로 붕괴합니다.",
          "correct": true,
          "explanation_md": "선형 변환을 여러 번 이어 붙여도 전체는 여전히 하나의 선형 변환입니다. 그래서 층 사이의 활성화 함수가 \"곡선을 만들 수 있게 하는\" 필수 부품이 됩니다.",
          "id": "b"
        },
        {
          "body_md": "학습은 되지만 계산 속도가 느려집니다.",
          "correct": false,
          "explanation_md": "속도 문제가 아니라 **표현할 수 있는 함수의 종류**가 제한되는 문제입니다. 곡선으로 나뉘어야 할 데이터를 직선 하나로만 나누게 됩니다.",
          "id": "c"
        },
        {
          "body_md": "출력이 확률 분포가 되지 않습니다.",
          "correct": false,
          "explanation_md": "확률 분포로 만드는 것은 출력층의 softmax가 하는 별개의 일입니다. 활성화가 없을 때 생기는 문제는 모델 전체가 선형으로 붕괴한다는 점입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "층 사이에 활성화 함수를 넣지 않고 선형층만 깊게 쌓으면 어떻게 될까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "model-is-a-function",
      "concept_tags": [
        "math.activation"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "은닉층과 출력층은 고르는 기준이 다릅니다 — 은닉층은 gradient가 잘 흐르는가, 출력층은 필요한 답의 형태(확률 하나인가, 확률 분포인가)입니다.",
      "id": "quiz-math-functions-and-differentiation-1-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "sigmoid — 모든 입력을 0~1로 눌러 담기 때문입니다.",
          "correct": false,
          "explanation_md": "sigmoid는 \"스팸인가 아닌가\"처럼 **예/아니오 확률 하나**가 필요할 때 맞습니다. 후보가 여럿이면 각 값이 0~1이어도 서로 배타적이라는 관계가 반영되지 않습니다.",
          "id": "a"
        },
        {
          "body_md": "softmax — 점수를 합이 1인 확률 분포로 바꾸기 때문입니다.",
          "correct": true,
          "explanation_md": "배타적 후보들 사이에서 확률을 나눠 가지려면 합이 1이어야 합니다. 챗봇의 다음 토큰 예측이 대표적인 softmax 사용 장면입니다.",
          "id": "b"
        },
        {
          "body_md": "ReLU — 계산이 단순하고 gradient 전달에 유리하기 때문입니다.",
          "correct": false,
          "explanation_md": "ReLU의 장점은 **은닉층**에서의 이야기입니다. 출력을 확률로 만들어 주지 않으므로 후보 중 하나를 고르는 출력층에는 맞지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "GELU — 현대 모델이 널리 사용하기 때문입니다.",
          "correct": false,
          "explanation_md": "널리 쓰인다는 것은 은닉층 활성화로서의 이야기이고, 그 자체가 출력층 선택의 근거가 되지는 않습니다. 출력층은 '어떤 형태의 답이 필요한가'로 고릅니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "서로 배타적인 후보 여러 개 중 하나를 고르는 출력층에 적합한 함수는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "model-is-a-function",
      "concept_tags": [
        "math.activation"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "활성화 선택은 규칙이 아니라 판단입니다. 다만 sigmoid를 은닉층에 반복해 쌓으면 양 끝의 평평한 구간 때문에 gradient가 작아진다는 것은 분명한 근거입니다.",
      "id": "quiz-math-functions-and-differentiation-1-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문이 직접 경계를 그은 부분입니다. ReLU가 유리한 이유는 분명하지만, 현대 모델은 과제와 구조에 따라 GELU·SiLU 같은 다른 활성화도 널리 사용합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. ReLU는 계산이 단순하고 양수 구간의 기울기가 1이라 깊은 합성에서 유리하지만, 유일한 기본값으로 외울 대상은 아닙니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "ReLU는 모든 은닉층의 유일한 기본값이므로, 은닉층 활성화는 ReLU로 외워 두면 됩니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "derivative-and-tangent",
      "concept_tags": [
        "math.derivative"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"조금 밀었을 때 얼마나 변하는가\"가 미분이고, 그래프에서는 그 지점의 접선 기울기입니다. 기울어져 있다면 아직 내려갈 방향이 남아 있다는 뜻입니다.",
      "id": "quiz-math-functions-and-differentiation-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "곡선 위 두 점을 잇는 직선(할선)의 기울기",
          "correct": false,
          "explanation_md": "그것은 **평균** 변화율입니다. 두 점을 점점 가까이 붙여 한 점에 닿게 만든 극한이 미분계수입니다.",
          "id": "a"
        },
        {
          "body_md": "그 지점에서 곡선에 닿는 접선의 기울기",
          "correct": true,
          "explanation_md": "할선의 두 점을 붙여 가면 곡선에 살짝 닿는 직선이 되고, 그 기울기가 미분계수입니다. 그래서 위치마다 미분계수가 달라집니다.",
          "id": "b"
        },
        {
          "body_md": "그 지점에서의 함수값",
          "correct": false,
          "explanation_md": "함수값은 '지금 어디 있는가'이고, 미분은 '조금 밀면 얼마나 변하는가'입니다. 같은 높이에서도 기울기는 얼마든지 다를 수 있습니다.",
          "id": "c"
        },
        {
          "body_md": "곡선이 $x$축과 만나는 지점",
          "correct": false,
          "explanation_md": "그것은 함수의 근(root)이고 미분과는 다른 개념입니다. 미분은 위치가 아니라 변화의 비율을 말합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "미분계수를 함수의 그래프 위에서 읽으면 무엇에 해당할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "derivative-and-tangent",
      "concept_tags": [
        "math.derivative"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "미분이 학습의 출발점인 이유가 이것입니다 — 어느 쪽으로 얼마나 움직일지를 접선의 기울기가 알려 줍니다.",
      "id": "quiz-math-functions-and-differentiation-2-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "아직 손실을 줄일 방향이 남아 있다는 뜻입니다.",
          "correct": true,
          "explanation_md": "기울어져 있다는 것은 조금만 움직여도 값이 달라진다는 뜻입니다. 딥러닝은 손실을 줄이는 방향으로 파라미터를 조금씩 바꾸는 과정이므로, 기울기가 그 방향을 알려 줍니다.",
          "id": "a"
        },
        {
          "body_md": "그 지점이 최저점이라는 뜻입니다.",
          "correct": false,
          "explanation_md": "반대입니다. 최저점 근처에서는 접선이 평평해집니다 — 기울어져 있다는 것은 아직 최저점이 아니라는 신호입니다.",
          "id": "b"
        },
        {
          "body_md": "모델이 이미 학습을 마쳤다는 뜻입니다.",
          "correct": false,
          "explanation_md": "움직일 방향이 뚜렷하게 남아 있는 상태입니다. 학습을 멈출 근거가 되기는 어렵습니다.",
          "id": "c"
        },
        {
          "body_md": "손실 함수가 잘못 설계됐다는 뜻입니다.",
          "correct": false,
          "explanation_md": "기울기가 있다는 것은 정상적인 상태이며 설계 결함의 신호가 아닙니다. 오히려 기울기가 사라져 버리는 쪽이 학습을 어렵게 만듭니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "손실 곡면 위 어떤 지점에서 접선이 뚜렷하게 기울어져 있다면, 학습 관점에서 이것은 무엇을 뜻할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "derivative-and-tangent",
      "concept_tags": [
        "math.derivative"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "미분계수가 위치마다 다르기 때문에 학습이 '한 번 계산하고 끝'이 아니라 반복이 됩니다.",
      "id": "quiz-math-functions-and-differentiation-2-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "$f(x)=x^2-1$에서 $x=-1.5$의 기울기는 $-3$, $x=+1.5$의 기울기는 $+3$입니다. 위치가 달라지면 접선의 기울기도 달라집니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 미분은 **위치마다 다른** 접선의 기울기입니다. 그래서 학습 중에도 파라미터가 움직일 때마다 gradient를 다시 계산합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "한 함수의 미분계수는 함수마다 하나로 정해지므로, 어느 지점에서 재든 같은 값이 나옵니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "composite-functions-and-chain-rule",
      "concept_tags": [
        "math.chain-rule"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "합성함수의 미분은 새로운 공식이 아니라 각 단계의 민감도를 차례로 곱한 값입니다. `loss.backward()`가 하는 일이 정확히 이 곱셈 릴레이입니다.",
      "id": "quiz-math-functions-and-differentiation-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "각 구간의 민감도를 모두 더합니다.",
          "correct": false,
          "explanation_md": "더하면 $3+2=5$가 되어 실제 값 6과 맞지 않습니다. 변화가 구간을 지날 때마다 **배율이 겹쳐 곱해지기** 때문에 곱셈입니다.",
          "id": "a"
        },
        {
          "body_md": "출력까지 이어지는 모든 구간의 민감도를 곱합니다.",
          "correct": true,
          "explanation_md": "$\\frac{dy}{dx}=\\frac{dy}{du}\\times\\frac{du}{dx}=3\\times2=6$입니다. 흔들림이 구간을 지날 때마다 그 구간의 배율만큼 커지므로, 전체 민감도는 배율들의 곱입니다.",
          "id": "b"
        },
        {
          "body_md": "가장 큰 민감도 하나만 취합니다.",
          "correct": false,
          "explanation_md": "가장 큰 값 3만 쓰면 6이 나오지 않습니다. 모든 구간이 전달에 관여하므로 어느 하나도 빠뜨릴 수 없습니다.",
          "id": "c"
        },
        {
          "body_md": "마지막 구간의 민감도만 취합니다.",
          "correct": false,
          "explanation_md": "마지막 구간만 보면 앞 구간에서 이미 2배가 된 사실이 사라집니다. 릴레이의 앞 주자를 빼고 기록을 셀 수 없는 것과 같습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "합성함수 $y = f(g(x))$에서 입력을 $1$만큼 흔들었더니 중간값 $u$가 $2$만큼, 최종 출력 $y$가 $6$만큼 변했습니다. 연쇄법칙이 말하는 규칙은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "composite-functions-and-chain-rule",
      "concept_tags": [
        "math.chain-rule"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "층이 합성함수이므로 층이 수백 개인 모델의 gradient도 같은 규칙 하나로 구할 수 있습니다. 연쇄법칙이 없으면 \"학습\"이라는 것 자체가 성립하지 않습니다.",
      "id": "quiz-math-functions-and-differentiation-3-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "선형층·활성화·출력 함수가 모두 입력을 받아 출력을 내는 함수이고, 앞의 출력이 뒤의 입력이 되기 때문입니다.",
          "correct": true,
          "explanation_md": "합성함수의 정의가 그대로 적용됩니다. MLP의 선형층·활성화·softmax를 각각 $f_1, f_2, f_3, f_4$라는 함수로 바꿔 적을 수 있는 이유입니다.",
          "id": "a"
        },
        {
          "body_md": "모든 층이 같은 함수를 사용하기 때문입니다.",
          "correct": false,
          "explanation_md": "층마다 하는 일이 다릅니다 — 선형층, ReLU, softmax는 서로 다른 함수입니다. 합성의 조건은 같은 함수인 것이 아니라 **이어 붙는** 것입니다.",
          "id": "b"
        },
        {
          "body_md": "층의 개수가 정해져 있기 때문입니다.",
          "correct": false,
          "explanation_md": "개수와는 무관합니다. 둘이든 수백이든 앞의 출력이 뒤의 입력이 되면 합성함수입니다.",
          "id": "c"
        },
        {
          "body_md": "각 층이 서로 독립적으로 계산되기 때문입니다.",
          "correct": false,
          "explanation_md": "정반대입니다. 층은 독립이 아니라 **줄줄이 이어져** 있고, 그 이어짐이 바로 합성입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "MLP를 \"하나의 큰 합성함수\"로 읽을 수 있는 근거는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "composite-functions-and-chain-rule",
      "concept_tags": [
        "math.chain-rule"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "연쇄법칙이 곱셈이라는 사실은 학습이 가능하다는 근거이면서 동시에 깊이가 만들어 내는 문제의 근거이기도 합니다.",
      "id": "quiz-math-functions-and-differentiation-3-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "구간 수만큼 커집니다.",
          "correct": false,
          "explanation_md": "1보다 작은 수를 계속 곱하면 커질 수 없습니다. 커지는 것은 각 구간의 배율이 1보다 클 때의 이야기입니다.",
          "id": "a"
        },
        {
          "body_md": "곱이 거듭되며 점점 작아집니다.",
          "correct": true,
          "explanation_md": "전체 민감도는 구간 배율의 곱이므로, 1보다 작은 값이 여러 번 곱해지면 빠르게 줄어듭니다. sigmoid를 은닉층에 반복해 쌓을 때 gradient가 작아지는 현상이 이 구조에서 나옵니다.",
          "id": "b"
        },
        {
          "body_md": "구간 수와 무관하게 일정합니다.",
          "correct": false,
          "explanation_md": "구간마다 배율이 곱해지므로 깊이가 전체 값에 직접 영향을 줍니다. 이것이 깊은 신경망에서 gradient 문제를 다루는 이유입니다.",
          "id": "c"
        },
        {
          "body_md": "1보다 작은 값들이 서로 상쇄되어 1이 됩니다.",
          "correct": false,
          "explanation_md": "곱셈에는 그런 상쇄가 없습니다. $0.5 \\times 0.5$는 1로 돌아오지 않고 더 작아집니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "층이 깊어질수록 각 구간의 민감도가 대부분 1보다 작다면, 전체 민감도는 어떻게 될까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "partial-derivatives-and-gradient",
      "concept_tags": [
        "math.partial-derivative"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "움직일 수 있는 방향이 여러 개일 때는 \"기울기가 얼마인가\"를 한 번에 물을 수 없습니다. 그래서 방향을 하나씩 고정해 묻고, 그 답들을 나중에 모읍니다.",
      "id": "quiz-math-functions-and-differentiation-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "다른 변수를 고정해 곡면을 곡선으로 줄인 뒤, 그 곡선의 기울기를 잽니다.",
          "correct": true,
          "explanation_md": "$y=1.0$으로 고정하면 절단 평면이 곡면을 잘라 곡선 하나만 남고, 그 곡선 위에서는 1변수 미분으로 기울기를 구할 수 있습니다. 이것이 $\\partial f/\\partial x$입니다.",
          "id": "a"
        },
        {
          "body_md": "모든 변수를 동시에 움직여 평균 기울기를 잽니다.",
          "correct": false,
          "explanation_md": "동시에 움직이면 어느 변수 때문에 변했는지 구분할 수 없습니다. 편미분은 질문을 나눠 **한 번에 한 방향씩** 묻는 도구입니다.",
          "id": "b"
        },
        {
          "body_md": "곡면 전체의 최저점을 찾습니다.",
          "correct": false,
          "explanation_md": "최저점을 찾는 것은 최적화의 목표이고, 편미분은 그 과정에서 쓰는 국소 정보입니다.",
          "id": "c"
        },
        {
          "body_md": "곡면을 평평하게 만든 뒤 기울기를 0으로 만듭니다.",
          "correct": false,
          "explanation_md": "곡면을 바꾸지 않습니다. 자르는 것은 **보는 방식**이고 함수 자체는 그대로입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "편미분 기호 $\\partial$가 뜻하는 동작을 옳게 설명한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "partial-derivatives-and-gradient",
      "concept_tags": [
        "math.gradient"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "편미분은 방향별 숫자이고 gradient는 \"그래서 어느 쪽으로\"에 답하는 화살표입니다. 경사 하강법·Adam 같은 옵티마이저가 전부 이 화살표 위에서 돕니다.",
      "id": "quiz-math-functions-and-differentiation-4-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "$\\nabla f$ 방향으로 움직입니다.",
          "correct": false,
          "explanation_md": "$\\nabla f$는 **가장 가파른 오르막**을 가리킵니다. 그 방향으로 가면 손실이 오히려 커집니다.",
          "id": "a"
        },
        {
          "body_md": "$-\\nabla f$ 방향으로 움직입니다.",
          "correct": true,
          "explanation_md": "가장 빨리 올라가는 방향의 정반대가 가장 빨리 내려가는 방향입니다. 모든 딥러닝 학습이 이 방향으로 파라미터를 조금씩 옮기며 진행됩니다.",
          "id": "b"
        },
        {
          "body_md": "$\\nabla f$에 수직인 방향으로 움직입니다.",
          "correct": false,
          "explanation_md": "수직 방향은 등고선을 따라가는 방향이라 값이 거의 변하지 않습니다. 줄이려는 목적에는 맞지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "$\\nabla f$의 가장 큰 성분 하나만 골라 그 축으로 움직입니다.",
          "correct": false,
          "explanation_md": "성분 하나만 쓰면 다른 방향의 정보를 버리게 됩니다. gradient는 편미분들을 **모아** 하나의 방향을 만든 것이라, 통째로 써야 그 방향이 됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "손실을 줄이려 할 때 gradient $\\nabla f$를 어떻게 쓸까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "partial-derivatives-and-gradient",
      "concept_tags": [
        "math.gradient"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "숫자 여러 개를 모아 벡터로 만들면 크기뿐 아니라 방향이 생깁니다. 학습에서 정말 필요한 것이 그 방향입니다.",
      "id": "quiz-math-functions-and-differentiation-4-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "맞습니다. 편미분 하나하나는 \"그 축으로 얼마나 변하는가\"라는 숫자이고, 그것들을 묶으면 \"어느 쪽으로 움직일까\"에 답하는 화살표가 됩니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "편미분은 방향별 기울기 값이고, gradient는 그 값들을 성분으로 갖는 벡터입니다. 벡터가 되면서 방향이라는 새로운 정보가 생깁니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "gradient는 편미분들을 하나의 벡터로 묶은 것이므로, 편미분과 달리 방향 정보를 갖습니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "jacobian-and-hessian",
      "concept_tags": [
        "math.jacobian"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "출력이 하나뿐이면 행이 하나인 Jacobian이 되고, 그것이 앞 절의 gradient와 같은 역할을 합니다. gradient는 Jacobian의 특별한 경우인 셈입니다.",
      "id": "quiz-math-functions-and-differentiation-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "행 = 출력, 열 = 입력",
          "correct": true,
          "explanation_md": "$J_{ij}=\\partial y_i / \\partial x_j$이므로 행 $i$는 출력 $y_i$, 열 $j$는 입력 $x_j$입니다. 출력 하나를 고정하고 입력들을 훑으면 한 행이 채워지고, 그 행은 $y_i$의 gradient처럼 보입니다.",
          "id": "a"
        },
        {
          "body_md": "행 = 입력, 열 = 출력",
          "correct": false,
          "explanation_md": "뒤집혔습니다. 표를 읽는 질문이 \"$y_i$가 $x_j$에 얼마나 반응합니까?\"이므로, 한 행을 훑으면 출력 하나에 대한 모든 입력의 영향이 모입니다.",
          "id": "b"
        },
        {
          "body_md": "행 = 층, 열 = 파라미터",
          "correct": false,
          "explanation_md": "Jacobian은 한 함수의 입출력 민감도 표이지 층·파라미터의 목록이 아닙니다. 층이 여럿이면 각 층의 Jacobian을 **곱해서** 잇습니다.",
          "id": "c"
        },
        {
          "body_md": "행 = 1차 미분, 열 = 2차 미분",
          "correct": false,
          "explanation_md": "2차 미분을 담는 표는 Hessian이고 Jacobian과 별개입니다. Jacobian의 두 축은 모두 1차 미분의 주소입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "Jacobian 표에서 **행**과 **열**은 각각 무엇을 뜻할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "jacobian-and-hessian",
      "concept_tags": [
        "math.jacobian",
        "math.chain-rule"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "1변수의 연쇄법칙이 \"배율의 곱\"이었다면, 다변수의 연쇄법칙은 \"민감도 표의 곱\"입니다. 구조는 같고 담는 그릇만 커졌습니다.",
      "id": "quiz-math-functions-and-differentiation-5-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "작은 변화가 $dx \\to dz \\to dy$로 흐르면서 각 구간의 민감도 표가 이어 붙기 때문입니다.",
          "correct": true,
          "explanation_md": "연쇄법칙이 벡터로 확장된 모습입니다. 스칼라에서 배율을 곱했듯, 벡터에서는 민감도 표를 곱합니다 — 그래서 역전파가 여러 층의 Jacobian을 순서대로 곱합니다.",
          "id": "a"
        },
        {
          "body_md": "Jacobian이 정방행렬이라 곱셈이 항상 가능하기 때문입니다.",
          "correct": false,
          "explanation_md": "Jacobian은 $m \\times n$이라 정방행렬이 아닐 수 있습니다. 곱셈이 성립하는 이유는 중간 단계의 차원이 서로 **맞물리기** 때문입니다.",
          "id": "b"
        },
        {
          "body_md": "행렬곱이 덧셈보다 계산이 빠르기 때문입니다.",
          "correct": false,
          "explanation_md": "속도 때문에 고른 연산이 아닙니다. 변화가 단계를 지나며 전달되는 구조 자체가 곱셈으로 표현됩니다.",
          "id": "c"
        },
        {
          "body_md": "각 층이 서로 독립이라 결과를 곱해도 되기 때문입니다.",
          "correct": false,
          "explanation_md": "층은 독립이 아니라 이어져 있습니다. 이어져 있기 때문에 곱으로 연결되는 것입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "함수가 이어질 때 Jacobian **행렬곱**이 자연스럽게 나오는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "jacobian-and-hessian",
      "concept_tags": [
        "math.hessian"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "Hessian은 손실 지형의 굽음을 말해 주는 유용한 정보이지만, 크기 때문에 있는 그대로 쓰기 어렵습니다. 개념은 알되 계산은 우회하는 대표적인 사례입니다.",
      "id": "quiz-math-functions-and-differentiation-5-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문이 명시한 제약입니다. Hessian은 gradient를 다시 미분한 표라 파라미터 수의 제곱만큼 커지므로, 대형 모델에서는 **너무 커서 통째로 만들지 않습니다**.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 그래서 실무에서는 Hessian을 직접 만들지 않고, 학습률 조정이나 곡률 근사 옵티마이저처럼 곡률의 성질만 빌려 쓰는 방식이 쓰입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "대형 모델에서도 Hessian을 통째로 만들어 곡률을 직접 계산합니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "gradient-check",
      "concept_tags": [
        "math.gradient-check"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "미분 공식이 맞아도 코드로 옮기며 부호 하나, 축 하나가 틀릴 수 있습니다. 이런 실수는 문법 오류를 내지 않으므로 따로 검산해야 합니다.",
      "id": "quiz-math-functions-and-differentiation-6-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "미분을 더 빠르게 구하는 기술입니다.",
          "correct": false,
          "explanation_md": "오히려 느립니다. 입력을 하나씩 밀어 보며 함수값을 여러 번 계산하므로, 속도로는 역전파를 이길 수 없습니다.",
          "id": "a"
        },
        {
          "body_md": "손으로 구현한 미분이 맞는지 대조하는 검산 절차입니다.",
          "correct": true,
          "explanation_md": "느린 대신 backward 코드와 **완전히 독립적**이라, 에러 없이 학습만 망가뜨리는 조용한 실수를 잡아냅니다. 그래서 학습 방법이 아니라 안전장치입니다.",
          "id": "b"
        },
        {
          "body_md": "학습률을 자동으로 정해 주는 기법입니다.",
          "correct": false,
          "explanation_md": "학습률과는 무관합니다. gradient check는 값이 맞는지만 보고, 그 값을 얼마나 크게 쓸지는 다루지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "모델의 성능을 평가하는 지표입니다.",
          "correct": false,
          "explanation_md": "성능이 아니라 **구현의 정확성**을 봅니다. gradient가 맞아도 모델 성능은 별개의 문제입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "gradient check의 목적으로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "gradient-check",
      "concept_tags": [
        "math.gradient-check",
        "math.floating-point"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "앞 장에서 본 부동소수점의 성질이 여기서 다시 등장합니다. 가까운 두 값을 빼면 유효숫자가 줄어들기 때문에, 무한히 작게 밀 수는 없습니다.",
      "hint_md": "$h$가 클 때 생기는 오차와, $h$를 아주 작게 만들 때 생기는 오차는 서로 다른 종류입니다.",
      "id": "quiz-math-functions-and-differentiation-6-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "$h$가 크면 근사 자체가 거칠고, $h$가 너무 작으면 반올림 오차가 커지기 때문입니다.",
          "correct": true,
          "explanation_md": "두 종류의 오차가 반대 방향으로 움직입니다. 그래서 $h$를 줄이면 처음에는 좋아지다가 어느 지점부터 다시 나빠지고, 그 사이에 가장 좋은 구간이 생깁니다.",
          "id": "a"
        },
        {
          "body_md": "$h$가 작을수록 항상 정확해지므로 오차가 단조 감소하기 때문입니다.",
          "correct": false,
          "explanation_md": "그러면 U자가 아니라 계속 내려가는 곡선이어야 합니다. 아주 작은 $h$에서는 가까운 두 함수값의 차이가 반올림 오차에 묻혀 오히려 나빠집니다.",
          "id": "b"
        },
        {
          "body_md": "함수가 볼록해서 오차도 볼록해지기 때문입니다.",
          "correct": false,
          "explanation_md": "함수의 모양과는 무관합니다. U자는 서로 다른 두 오차원이 겹쳐 생기는 결과입니다.",
          "id": "c"
        },
        {
          "body_md": "할선이 접선보다 항상 가파르기 때문입니다.",
          "correct": false,
          "explanation_md": "방향의 문제가 아니라 크기의 문제입니다. 그리고 할선이 항상 더 가파르지도 않습니다 — 함수의 굽은 방향에 따라 달라집니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "수치 미분의 오차가 미는 폭 $h$에 대해 **U자** 모양을 그리는 이유로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "gradient-check",
      "concept_tags": [
        "math.gradient-check"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "실무에서는 복잡한 모델 전체보다 작은 함수 하나를 떼어 내 먼저 검산합니다. 틀린 자리를 좁혀 두어야 대조가 의미를 갖기 때문입니다.",
      "id": "quiz-math-functions-and-differentiation-6-003",
      "item_type": "ai_code_verification",
      "options": [
        {
          "body_md": "프로그램이 그대로 실행되어 에러 없이 학습만 잘못된 방향으로 진행되기 때문입니다.",
          "correct": true,
          "explanation_md": "본문이 \"조용한 오류\"라고 부른 상황입니다. 문법 오류가 없으니 실행은 되고, 다만 모델이 나쁜 방향으로 움직이거나 손실이 거의 줄지 않을 뿐입니다.",
          "id": "a"
        },
        {
          "body_md": "실행 중에 `nan`이 발생해 학습이 즉시 멈추기 때문입니다.",
          "correct": false,
          "explanation_md": "즉시 멈춰 준다면 오히려 발견하기 쉽습니다. 문제는 멈추지 않고 계속 돈다는 데 있습니다.",
          "id": "b"
        },
        {
          "body_md": "shape 불일치로 행렬곱이 실패하기 때문입니다.",
          "correct": false,
          "explanation_md": "계수만 틀렸을 뿐 모양은 그대로라 shape 검사에 걸리지 않습니다. 그래서 shape 검사만으로는 못 잡습니다.",
          "id": "c"
        },
        {
          "body_md": "자동미분이 이 오류를 자동으로 고쳐 주기 때문입니다.",
          "correct": false,
          "explanation_md": "직접 만든 backward 코드는 자동미분이 대신 검사해 주지 않습니다. 그래서 커스텀 레이어·손실 함수는 gradient check로 따로 확인합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "$f(x,y)=x^2y$의 편미분을 코드로 옮기며 $2xy$ 대신 $xy$를 썼습니다. 이 실수가 위험한 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "ai-link-backpropagation",
      "concept_tags": [
        "math.backpropagation",
        "math.chain-rule"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "역전파는 새로운 마법이 아니라 연쇄법칙의 반복 적용입니다 — \"뒤에서 온 민감도 × 내 단계의 국소 미분\"을 곱해 나갑니다.",
      "id": "quiz-math-functions-and-differentiation-7-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "각 층이 계산한 값 자체",
          "correct": false,
          "explanation_md": "값은 순전파에서 왼쪽에서 오른쪽으로 흐릅니다. 역방향으로 흐르는 것은 값이 아닙니다 — 값의 흐름과 gradient의 흐름이 서로 반대 방향인 이유입니다.",
          "id": "a"
        },
        {
          "body_md": "손실의 민감도 — 그 중간값이 변하면 손실이 얼마나 변하는가",
          "correct": true,
          "explanation_md": "역전파는 손실에서 출발해 계산 그래프를 거꾸로 훑으며 민감도를 나눠 내려보냅니다. 값의 흐름과 gradient의 흐름이 서로 반대라는 것이 역전파를 읽는 첫 열쇠입니다.",
          "id": "b"
        },
        {
          "body_md": "정답 라벨 $y$",
          "correct": false,
          "explanation_md": "정답은 손실을 계산할 때 한 번 쓰이고 끝입니다. 층을 거슬러 전달되지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "업데이트된 파라미터 값",
          "correct": false,
          "explanation_md": "파라미터 업데이트는 gradient를 모두 구한 **뒤** optimizer가 하는 별도 단계입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "역전파에서 **뒤로 흐르는 것**은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "ai-link-backpropagation",
      "concept_tags": [
        "math.backpropagation"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "이미지 분류·추천·음성 인식·LLM이 모두 \"예측 → 손실 → 역전파 → 업데이트\"를 반복하며 만들어집니다.",
      "id": "quiz-math-functions-and-differentiation-7-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "한 번의 역방향 통과로 **모든** 파라미터의 gradient가 함께 구해지기 때문입니다.",
          "correct": true,
          "explanation_md": "파라미터마다 따로 계산하지 않습니다. 순전파에서 저장해 둔 중간값을 재사용하며 한 번 거슬러 내려가는 동안 모든 gradient가 동시에 완성됩니다.",
          "id": "a"
        },
        {
          "body_md": "파라미터를 하나씩 조금씩 바꿔 손실 변화를 재기 때문입니다.",
          "correct": false,
          "explanation_md": "그 방식이 수치 미분이고, 파라미터 수만큼 순전파를 반복해야 해서 대형 모델에는 쓸 수 없습니다. 검산용으로만 씁니다.",
          "id": "b"
        },
        {
          "body_md": "gradient를 근사하지 않고 무작위로 추정하기 때문입니다.",
          "correct": false,
          "explanation_md": "역전파는 근사가 아니라 연쇄법칙에 따른 정확한 계산입니다.",
          "id": "c"
        },
        {
          "body_md": "층마다 독립적으로 계산해 병렬화할 수 있기 때문입니다.",
          "correct": false,
          "explanation_md": "층은 이어져 있어 순서를 지켜야 합니다. 효율의 근거는 병렬성이 아니라 중간값 재사용입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "파라미터가 수백만 개인 모델에서도 역전파가 실용적인 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.functions-and-differentiation",
      "bound_section": "ai-link-backpropagation",
      "concept_tags": [
        "math.backpropagation"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "gradient를 구하는 일과 그 방향으로 움직이는 일은 별개의 책임입니다 — 4장의 학습 루프에서 다시 만나는 구분입니다.",
      "id": "quiz-math-functions-and-differentiation-7-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "역전파는 gradient를 **구하는** 단계입니다. 그 값을 받아 파라미터를 옮기는 일은 다음 박자인 update가 합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 학습 루프는 predict → loss → backward → update 네 박자이고, 역전파는 세 번째 자리입니다. 두 단계를 섞으면 코드에서 `loss.backward()`와 `optimizer.step()`이 왜 따로인지 설명할 수 없습니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "역전파는 파라미터를 직접 업데이트하는 단계입니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.generalization-high-dim": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "overfitting",
      "concept_tags": [
        "math.overfitting"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "판단 기준은 \"얼마나 잘 외웠는가\"가 아니라 \"처음 보는 데이터에서도 같은 규칙이 통하는가\"입니다.",
      "id": "quiz-math-generalization-high-dim-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "훈련 손실과 검증 손실의 격차가 벌어지는가",
          "correct": true,
          "explanation_md": "훈련 손실이 낮다는 사실 자체는 과적합이 아닙니다. 두 곡선이 갈라지기 시작하는 지점이 신호입니다.",
          "id": "a"
        },
        {
          "body_md": "훈련 손실이 충분히 낮은가",
          "correct": false,
          "explanation_md": "학습 초반에는 두 손실이 나란히 내려갑니다. 훈련 손실이 낮은 것 자체는 좋은 학습일 수도 있습니다.",
          "id": "b"
        },
        {
          "body_md": "모델의 파라미터 수가 데이터 수보다 많은가",
          "correct": false,
          "explanation_md": "자유도가 크면 과적합 위험이 커지지만, 그 자체가 판정 기준은 아닙니다. 판정은 검증 손실이 합니다.",
          "id": "c"
        },
        {
          "body_md": "학습을 몇 epoch 돌렸는가",
          "correct": false,
          "explanation_md": "epoch 수는 데이터와 모델에 따라 적정값이 다릅니다. 언제 멈출지는 곡선이 알려 줍니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "과적합을 판단하는 기준으로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "overfitting",
      "concept_tags": [
        "math.overfitting"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "잘 맞히는 것과 지나치게 맞히는 것의 경계를 검증 손실이 알려 줍니다.",
      "id": "quiz-math-generalization-high-dim-1-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "새 데이터에서도 유지되는 구조를 배웠다면 좋은 학습이기 때문입니다.",
          "correct": true,
          "explanation_md": "문제는 \"지나치게\"입니다. 훈련 데이터에만 존재하는 잡음까지 맞추면 그것이 일반화가 아니라 암기입니다.",
          "id": "a"
        },
        {
          "body_md": "훈련 손실은 어차피 검증 손실과 무관하기 때문입니다.",
          "correct": false,
          "explanation_md": "무관하지 않습니다. 학습 초반에는 함께 내려가고, 갈라지는 시점이 문제입니다.",
          "id": "b"
        },
        {
          "body_md": "훈련 데이터에는 잡음이 없기 때문입니다.",
          "correct": false,
          "explanation_md": "잡음은 있습니다. 그 잡음까지 맞추기 시작하는 것이 과적합의 정의입니다.",
          "id": "c"
        },
        {
          "body_md": "검증 데이터가 훈련 데이터의 일부이기 때문입니다.",
          "correct": false,
          "explanation_md": "겹치면 안 됩니다. 1장에서 본 데이터 누수가 바로 그 상황입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "\"모델이 훈련 데이터를 잘 맞히는 것 자체는 나쁘지 않다\"는 말의 뜻은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "overfitting",
      "concept_tags": [
        "math.overfitting"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "훈련 손실은 모델이 이미 본 데이터에서 잰 값이라, 처음 보는 데이터에 대해서는 아무 약속도 하지 않습니다.",
      "id": "quiz-math-generalization-high-dim-1-003",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "이미 본 문제를 외운 모델도 훈련 점수는 높게 나옵니다. 그래서 훈련 점수만으로는 배포해도 되는지 알 수 없습니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 이미지 분류기·추천 모델·LLM 파인튜닝 모두 \"이 모델을 배포해도 되는가\"를 검증 손실 곡선과 과적합 신호로 판단합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "훈련 점수만으로 모델을 평가해도 배포 판단에 충분합니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "bias-variance-tradeoff",
      "concept_tags": [
        "math.bias-variance"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"체계적으로 빗나감\"과 \"상황마다 흔들림\"은 둘 다 틀림이지만 성격이 다릅니다. 원인이 다르면 처방도 다릅니다.",
      "id": "quiz-math-generalization-high-dim-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "편향은 화살들의 평균이 중심에서 치우친 정도, 분산은 화살들이 서로 흩어진 정도",
          "correct": true,
          "explanation_md": "과녁 중심이 참값, 파란 점들이 훈련 데이터를 바꿔 가며 학습한 모델들의 예측, 주황 X가 그 평균입니다.",
          "id": "a"
        },
        {
          "body_md": "편향은 화살의 개수, 분산은 과녁의 크기",
          "correct": false,
          "explanation_md": "개수와 크기는 이 비유의 대응이 아닙니다. 둘 다 \"어디에 꽂혔는가\"의 성질입니다.",
          "id": "b"
        },
        {
          "body_md": "편향은 훈련 손실, 분산은 검증 손실",
          "correct": false,
          "explanation_md": "손실 값과 직접 대응하지 않습니다. 편향·분산은 오차를 **원인별로** 나눈 것입니다.",
          "id": "c"
        },
        {
          "body_md": "편향은 데이터의 잡음, 분산은 모델의 크기",
          "correct": false,
          "explanation_md": "줄일 수 없는 잡음은 편향·분산과 별개의 세 번째 항입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "과녁에 화살을 여러 번 쏘는 비유에서 **편향**과 **분산**은 각각 무엇에 해당할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "bias-variance-tradeoff",
      "concept_tags": [
        "math.bias-variance"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "원인을 나누는 순간 다음에 손댈 손잡이가 정해집니다 — 편향이면 모델을 키우고, 분산이면 데이터나 정칙화를 봅니다.",
      "id": "quiz-math-generalization-high-dim-2-002",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "편향 쪽 — 모델이 기본 패턴도 못 잡는 과소적합입니다.",
          "correct": true,
          "explanation_md": "둘 다 높다는 것은 훈련 데이터조차 설명하지 못한다는 뜻입니다. 더 큰 모델이나 더 나은 특성이 필요한 상황입니다.",
          "id": "a"
        },
        {
          "body_md": "분산 쪽 — 잡음까지 외우고 있습니다.",
          "correct": false,
          "explanation_md": "잡음까지 외웠다면 훈련 손실은 **낮아야** 합니다. 두 손실이 함께 높은 상황과 맞지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "줄일 수 없는 잡음 때문이므로 손댈 것이 없습니다.",
          "correct": false,
          "explanation_md": "잡음 하한에 도달했는지는 별도 근거가 필요합니다. 먼저 의심할 것은 모델이 너무 단순한 경우입니다.",
          "id": "c"
        },
        {
          "body_md": "regularization을 더 세게 걸어야 합니다.",
          "correct": false,
          "explanation_md": "정칙화는 분산을 줄이는 장치입니다. 과소적합 상태에서 더 걸면 문제가 커집니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "훈련 손실도 높고 검증 손실도 높습니다. 이 절의 언어로 읽으면 어느 쪽 실패일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "bias-variance-tradeoff",
      "concept_tags": [
        "math.bias-variance"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "어디까지가 우리가 손댈 수 있는 영역인지 아는 것도 진단의 일부입니다.",
      "id": "quiz-math-generalization-high-dim-2-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "세 번째 항이 있습니다 — **줄일 수 없는 잡음**입니다. 데이터 자체에 있는 불확실성이라 어떤 모델로도 없앨 수 없습니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 편향·분산·줄일 수 없는 잡음 세 항입니다. 잡음 항의 존재를 알아야 \"손실이 0이 안 된다\"를 실패로 오해하지 않습니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "총 오차는 편향과 분산 두 가지로만 나뉩니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "regularization-and-normalization",
      "concept_tags": [
        "math.regularization",
        "math.normalization"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "이름은 닮았지만 푸는 문제가 달라서, **과적합에 layer norm을 처방하면 어긋납니다**.",
      "id": "quiz-math-generalization-high-dim-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "목적 — 하나는 과적합 억제, 다른 하나는 학습 신호 안정화입니다.",
          "correct": true,
          "explanation_md": "작용 위치는 겹칠 수 있습니다. dropout과 layer norm 둘 다 activation을 바꾸지만 목적이 다릅니다.",
          "id": "a"
        },
        {
          "body_md": "작용 위치 — 정칙화는 가중치에, 정규화는 activation에 작용합니다.",
          "correct": false,
          "explanation_md": "dropout은 정칙화인데 activation에 작용합니다. 위치로는 갈리지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "적용 시점 — 정칙화는 학습에만, 정규화는 추론에만 적용됩니다.",
          "correct": false,
          "explanation_md": "layer norm은 추론에서도 동작합니다. dropout이 학습에만 켜지는 것은 사실이지만 그것이 두 범주를 가르는 기준은 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "이름 — regularization이 붙으면 정칙화입니다.",
          "correct": false,
          "explanation_md": "이름은 오히려 헷갈리게 만듭니다. 두 단어가 닮았기 때문에 목적으로 구분해야 합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "정칙화(regularization)와 정규화(normalization)를 가르는 기준은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "regularization-and-normalization",
      "concept_tags": [
        "math.regularization"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "dropout은 학습 중에만 적용되고 배포 추론에서는 꺼집니다 — 이 비대칭도 함께 기억해야 하는 성질입니다.",
      "id": "quiz-math-generalization-high-dim-3-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "학습 중 일부 뉴런을 무작위로 꺼서 특정 경로에만 의존하지 못하게 합니다.",
          "correct": true,
          "explanation_md": "한 경로가 사라져도 예측이 무너지지 않으려면 여러 경로가 함께 정보를 담아야 합니다. 그 결과 훈련 데이터의 특정 패턴에 과하게 기대는 일이 줄어듭니다.",
          "id": "a"
        },
        {
          "body_md": "가중치의 크기에 벌점을 매깁니다.",
          "correct": false,
          "explanation_md": "그것은 weight decay입니다. 둘 다 정칙화지만 작동 방식이 다릅니다.",
          "id": "b"
        },
        {
          "body_md": "activation의 평균과 분산을 맞춰 줍니다.",
          "correct": false,
          "explanation_md": "그것은 정규화의 일입니다. dropout은 값의 규모를 다듬지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "학습률을 낮춰 천천히 학습시킵니다.",
          "correct": false,
          "explanation_md": "학습률과 무관합니다. dropout은 순전파에서 mask를 곱하는 방식으로 작동합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "dropout이 과적합을 줄이는 원리는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "regularization-and-normalization",
      "concept_tags": [
        "math.normalization"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "정규화도 때때로 일반화에 간접적으로 도움을 주지만, 핵심 목적은 \"신호가 너무 커지거나 작아지지 않게 정돈하기\"입니다.",
      "id": "quiz-math-generalization-high-dim-3-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "batch norm은 배치 단위 통계를, layer norm은 한 샘플·한 토큰 내부의 특징값을 기준으로 맞춥니다.",
          "correct": true,
          "explanation_md": "기준으로 삼는 축이 다릅니다. 그래서 배치 크기에 민감한 상황이나 시퀀스 길이가 다른 Transformer에서는 layer norm이 쓰입니다.",
          "id": "a"
        },
        {
          "body_md": "batch norm은 학습에만, layer norm은 추론에만 쓰입니다.",
          "correct": false,
          "explanation_md": "둘 다 학습과 추론 모두에서 동작합니다. batch norm이 추론에서 이동평균 통계를 쓰는 차이는 있지만 꺼지지는 않습니다.",
          "id": "b"
        },
        {
          "body_md": "batch norm은 정칙화이고 layer norm은 정규화입니다.",
          "correct": false,
          "explanation_md": "둘 다 정규화입니다. 목적이 신호의 규모를 정돈하는 쪽입니다.",
          "id": "c"
        },
        {
          "body_md": "layer norm은 가중치를, batch norm은 activation을 다룹니다.",
          "correct": false,
          "explanation_md": "둘 다 activation을 다룹니다. 가중치에 직접 벌점을 주는 것은 weight decay입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "batch normalization과 layer normalization의 차이로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "curse-of-dimensionality-and-concentration",
      "concept_tags": [
        "math.curse-of-dimensionality"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "데이터가 희박하면 가까운 이웃을 찾을 때 충분한 비교 사례가 주변에 없고, 저차원에서 얻은 거리 감각도 약해집니다.",
      "hint_md": "단위 정육면체 $[0,1]^d$의 부피가 차원에 따라 어떻게 되는지 먼저 따져 보세요.",
      "id": "quiz-math-generalization-high-dim-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "공간을 같은 해상도로 나눌 때 필요한 칸의 수",
          "correct": true,
          "explanation_md": "축 하나를 6칸으로 나누면 $d$차원은 $6^d$칸입니다. 같은 12개 점이 1차원에서는 6칸을 모두 채우지만 2차원에서는 9칸밖에 못 채웁니다.",
          "id": "a"
        },
        {
          "body_md": "단위 정육면체의 부피",
          "correct": false,
          "explanation_md": "본문이 특별히 짚은 오해입니다. $[0,1]^d$의 부피는 차원이 몇이든 $1^d = 1$입니다.",
          "id": "b"
        },
        {
          "body_md": "각 데이터 점이 차지하는 공간",
          "correct": false,
          "explanation_md": "점은 크기가 없습니다. 달라지는 것은 점들 사이의 빈 곳입니다.",
          "id": "c"
        },
        {
          "body_md": "벡터의 길이",
          "correct": false,
          "explanation_md": "성분이 늘면 길이가 달라질 수 있지만, 희박성의 원인은 길이가 아니라 칸의 수입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "차원이 커질 때 실제로 **폭발하는 것**은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "curse-of-dimensionality-and-concentration",
      "concept_tags": [
        "math.curse-of-dimensionality",
        "math.cosine-similarity"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "그래서 실무에서는 ANN으로 후보를 좁힌 뒤 **재랭킹**을 덧붙입니다 — 촘촘한 점수 사이에서 순서를 다시 잡기 위해서입니다.",
      "id": "quiz-math-generalization-high-dim-4-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "의미가 통하는 쌍만 그 집중에서 벗어나기 때문입니다.",
          "correct": true,
          "explanation_md": "무작위 쌍은 거의 직각이라 0 근처에 몰리지만, 실제로 관련 있는 쌍은 그 분포에서 튀어나옵니다. 그 대비가 검색을 가능하게 합니다.",
          "id": "a"
        },
        {
          "body_md": "고차원에서는 코사인 유사도 대신 L2 거리를 쓰기 때문입니다.",
          "correct": false,
          "explanation_md": "거리를 바꿔도 집중 현상은 남습니다. 척도 교체가 해결책이 아닙니다.",
          "id": "b"
        },
        {
          "body_md": "차원을 줄이면 집중 현상이 사라지기 때문입니다.",
          "correct": false,
          "explanation_md": "차원 축소는 별도의 선택이고, 그 자체로 검색이 되는 이유를 설명하지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "임베딩이 무작위 벡터가 아니기 때문에 집중 현상이 아예 없기 때문입니다.",
          "correct": false,
          "explanation_md": "집중 현상은 실제 임베딩에서도 나타납니다. 그래서 유사도 값들이 촘촘해지고 순위가 흔들리기 쉽습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "고차원에서 무작위 벡터쌍의 코사인 유사도가 0 근처로 몰리는데도 임베딩 검색이 작동하는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "curse-of-dimensionality-and-concentration",
      "concept_tags": [
        "math.curse-of-dimensionality"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "2차원에서 통하던 가까움과 멂의 감각이 512차원에서는 그대로 통하지 않습니다. 이 차이를 모르면 검색 품질 문제를 잘못 진단합니다.",
      "id": "quiz-math-generalization-high-dim-4-003",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "고차원에서 흔한 현상이며, 작은 점수 차이로 순위가 뒤집히기 쉬우니 재랭킹을 고려합니다.",
          "correct": true,
          "explanation_md": "점수가 촘촘하면 임베딩의 작은 흔들림에도 순서가 바뀝니다. 1등과 4등의 차이를 신뢰하기 어렵다는 뜻입니다.",
          "id": "a"
        },
        {
          "body_md": "네 후보가 모두 정답이라는 뜻입니다.",
          "correct": false,
          "explanation_md": "점수가 비슷하다는 것과 모두 관련 있다는 것은 다릅니다. 고차원에서는 무관한 쌍끼리도 비슷한 점수를 받을 수 있습니다.",
          "id": "b"
        },
        {
          "body_md": "임베딩 모델이 고장 났다는 신호입니다.",
          "correct": false,
          "explanation_md": "고장이 아니라 고차원 공간의 성질입니다. 정상 동작에서도 나타납니다.",
          "id": "c"
        },
        {
          "body_md": "유사도 임계값을 0.70으로 정하면 됩니다.",
          "correct": false,
          "explanation_md": "촘촘한 점수 위에 임계값을 세우면 아주 작은 변동에도 결과가 크게 달라집니다. 오히려 위험한 처방입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "검색 결과 상위 후보들의 유사도 점수가 0.71, 0.70, 0.70, 0.69로 촘촘합니다. 이 상황을 어떻게 읽어야 할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "scaling-law-intuition",
      "concept_tags": [
        "math.scaling-law"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "축을 바꾸는 것만으로 숨어 있던 규칙이 드러납니다 — 작은 실험으로 큰 규모의 성능을 예측할 수 있게 하는 근거입니다.",
      "id": "quiz-math-generalization-high-dim-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "손실이 $L \\approx aN^{-\\alpha}$ 꼴의 거듭제곱 법칙을 따른다는 것",
          "correct": true,
          "explanation_md": "거듭제곱 관계는 양쪽에 로그를 취하면 직선이 됩니다. 그 직선의 기울기가 $-\\alpha$입니다.",
          "id": "a"
        },
        {
          "body_md": "손실이 지수적으로 감소한다는 것",
          "correct": false,
          "explanation_md": "지수 감소라면 세로축만 로그로 바꿔도 직선이 됩니다. **양축** 모두 로그여야 직선이 되는 것이 거듭제곱의 특징입니다.",
          "id": "b"
        },
        {
          "body_md": "데이터를 늘려도 손실이 줄지 않는다는 것",
          "correct": false,
          "explanation_md": "줄어듭니다. 선형 축에서 평평해 보이는 것은 초반 하락이 커서 뒤쪽 변화가 눌려 보이기 때문입니다.",
          "id": "c"
        },
        {
          "body_md": "관측 노이즈 때문에 규칙이 없다는 것",
          "correct": false,
          "explanation_md": "2% 노이즈가 얹혀 있어도 log-log에서 직선 패턴이 뚜렷합니다. 규칙이 노이즈에 묻히지 않습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "규모 $N$에 따른 손실을 선형 축에 그리면 규칙이 잘 보이지 않는데, 양축을 로그로 바꾸면 직선이 드러납니다. 이것이 뜻하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "scaling-law-intuition",
      "concept_tags": [
        "math.scaling-law"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "고정된 계산 예산을 모델 크기와 데이터 양에 어떻게 나눌지가 실제 설계 문제입니다.",
      "id": "quiz-math-generalization-high-dim-5-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "모델·데이터·계산을 **함께** 키워야 규칙적인 개선이 유지됩니다.",
          "correct": true,
          "explanation_md": "모델만 키우고 데이터가 부족하면 효과가 제한되고, 데이터만 많고 모델이 작으면 충분히 흡수하지 못합니다. 결론은 무작정 확장이 아니라 균형입니다.",
          "id": "a"
        },
        {
          "body_md": "모델을 크게 만들수록 항상 좋아집니다.",
          "correct": false,
          "explanation_md": "\"무한히 키우면 무조건 좋다\"는 단순 구호가 아닙니다. 비용이 함께 커지고 데이터가 받쳐 주지 않으면 효과가 제한됩니다.",
          "id": "b"
        },
        {
          "body_md": "데이터만 늘리면 모델 크기는 상관없습니다.",
          "correct": false,
          "explanation_md": "작은 모델은 많은 데이터를 충분히 흡수하지 못합니다. 한쪽만 키우는 것이 답이 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "스케일링 법칙은 이론적으로 증명된 정리입니다.",
          "correct": false,
          "explanation_md": "**경험적** 규칙입니다 — 여러 규모의 모델을 실제로 학습해 얻은 관찰에서 나옵니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "스케일링 법칙이 주는 실무적 결론으로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "scaling-law-intuition",
      "concept_tags": [
        "math.scaling-law"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "기울기를 알면 \"데이터를 10배 늘리면 손실이 얼마나 줄까\"라는 질문에 숫자로 답할 수 있습니다.",
      "id": "quiz-math-generalization-high-dim-5-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "맞습니다. 기울기가 $-\\alpha$이므로 $\\alpha$가 클수록 같은 규모 증가에 대해 손실이 더 많이 떨어집니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "기울기가 곧 개선 속도입니다. 그래서 기울기 삼각형을 그려 $\\alpha$를 읽는 것이 예산 설계의 출발점이 됩니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "log-log 좌표에서 직선의 기울기가 가파를수록 규모를 키울 때 손실이 더 빠르게 줄어듭니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "ai-link-evaluation-and-deployment",
      "concept_tags": [
        "math.evaluation"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "배포 판단은 하나의 숫자가 아니라 질문 묶음입니다 — 11장 앞 절들이 각각 그 질문 하나씩을 담당했습니다.",
      "id": "quiz-math-generalization-high-dim-6-001",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "고정된 순서의 파이프라인이 아니며, 네 번째(검색 품질)는 조건부입니다.",
          "correct": true,
          "explanation_md": "검증 곡선을 먼저 보는 편이 합리적이지만, 편향·분산 진단과 비용 점검 사이에는 고정된 순서가 없습니다. 검색 품질은 RAG·추천처럼 임베딩 검색을 쓰는 시스템에서만 봅니다.",
          "id": "a"
        },
        {
          "body_md": "모든 모델이 다섯 근거를 차례대로 통과해야 합니다.",
          "correct": false,
          "explanation_md": "본문이 명시적으로 부정한 읽기입니다. 다섯 근거가 하나의 배포 판단으로 **모인다**고 말하는 이유가 이것입니다.",
          "id": "b"
        },
        {
          "body_md": "손실값 하나로 다섯 근거를 대신할 수 있습니다.",
          "correct": false,
          "explanation_md": "숫자 하나가 낮다고 모델을 믿을 수는 없습니다. 그 숫자가 어떤 데이터에서 나왔는지 함께 봐야 합니다.",
          "id": "c"
        },
        {
          "body_md": "검색 품질은 모든 모델에 필수 항목입니다.",
          "correct": false,
          "explanation_md": "검색을 쓰지 않는 시스템에는 해당하지 않습니다. 조건부 항목입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "배포 판단의 다섯 근거에 대한 설명으로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "ai-link-evaluation-and-deployment",
      "concept_tags": [
        "math.evaluation",
        "math.overfitting"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "로그 패턴 → 원인 → 처방으로 이어지는 이 진단 사슬이 11장 전체가 만들어 낸 실무 도구입니다.",
      "id": "quiz-math-generalization-high-dim-6-002",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "분산 쪽 처방 — 정칙화 강화, 데이터 추가, early stopping",
          "correct": true,
          "explanation_md": "두 곡선이 갈라지는 것은 전형적인 과적합 신호이고, 과적합은 분산 쪽 실패입니다. 모델을 더 키우는 것은 반대 방향입니다.",
          "id": "a"
        },
        {
          "body_md": "모델 크기를 키웁니다.",
          "correct": false,
          "explanation_md": "모델을 키우면 자유도가 늘어 분산이 더 커집니다. 편향 쪽 실패였을 때의 처방입니다.",
          "id": "b"
        },
        {
          "body_md": "학습률을 크게 올립니다.",
          "correct": false,
          "explanation_md": "학습률은 수렴 속도와 안정성에 관여합니다. 훈련·검증이 갈라지는 현상의 처방이 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "검증 데이터를 훈련에 합칩니다.",
          "correct": false,
          "explanation_md": "그러면 과적합을 감지할 수단 자체가 사라집니다. 데이터 누수이기도 합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "학습 로그에서 훈련 손실은 계속 내려가는데 검증 손실이 어느 시점부터 올라갑니다. 이 절의 진단표로 읽으면 무엇을 먼저 손대야 할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generalization-high-dim",
      "bound_section": "ai-link-evaluation-and-deployment",
      "concept_tags": [
        "math.evaluation"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "이 절의 네 번째 근거(과제별 품질)가 서비스 성격에 따라 달라진다는 것을 보여 주는 대표 사례입니다.",
      "id": "quiz-math-generalization-high-dim-6-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "관련 문서를 못 찾은 문제와, 찾은 문서를 잘못 활용한 문제를 구분하기 위해서입니다.",
          "correct": true,
          "explanation_md": "두 실패는 처방이 다릅니다. 검색 경계에서는 recall@k·precision@k·hit@1·MRR을, 답변 경계에서는 문맥 충실성과 답변 정확성을 봅니다.",
          "id": "a"
        },
        {
          "body_md": "검색과 생성이 서로 다른 모델이므로 지표를 합칠 수 없기 때문입니다.",
          "correct": false,
          "explanation_md": "합칠 수 없어서가 아니라 **원인을 가르기 위해서**입니다. 최종 답변 품질 하나만 보면 어디를 고쳐야 할지 알 수 없습니다.",
          "id": "b"
        },
        {
          "body_md": "검색 품질이 답변 품질보다 항상 중요하기 때문입니다.",
          "correct": false,
          "explanation_md": "중요도의 순위를 매기는 것이 아닙니다. 둘 다 보되 나눠 보는 것이 요점입니다.",
          "id": "c"
        },
        {
          "body_md": "답변 경계에서는 지표를 계산할 수 없기 때문입니다.",
          "correct": false,
          "explanation_md": "문맥 충실성·답변 정확성 같은 지표가 있습니다. 계산할 수 없어서 나누는 것이 아닙니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "RAG 시스템을 평가할 때 검색 경계와 답변 경계를 나눠 보는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.generative-ai-math": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "distribution-and-latent-variable",
      "concept_tags": [
        "math.generative-model",
        "math.distribution"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "분류는 이미 주어진 데이터에 이름표를 붙이고, 생성은 아직 없는 데이터를 만들어야 하므로 분포 자체를 배웁니다.",
      "id": "quiz-math-generative-ai-math-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "\"나올 법한 자리\"가 공간의 아주 일부이므로 그 영역을 배워야 합니다.",
          "correct": true,
          "explanation_md": "모든 픽셀 조합이 똑같이 그럴듯하지 않습니다. 생성 모델은 훈련 데이터들이 모여 만든 영역을 배우고 그 안에서 새 표본을 만듭니다.",
          "id": "a"
        },
        {
          "body_md": "훈련 데이터를 그대로 외우면 됩니다.",
          "correct": false,
          "explanation_md": "좋은 생성 모델은 외우지 않습니다. 외우면 **새** 데이터를 만들 수 없고, 목표는 그 영역 안의 새 표본입니다.",
          "id": "b"
        },
        {
          "body_md": "무작위 픽셀 조합도 충분히 학습하면 자연스러워집니다.",
          "correct": false,
          "explanation_md": "무작위 조합은 거의 전부 실제 데이터처럼 보이지 않습니다. 무작위 조합과 실제 데이터를 나란히 두고 비교하는 이유가 이것입니다.",
          "id": "c"
        },
        {
          "body_md": "데이터 차원을 줄이면 분포를 배울 필요가 없어집니다.",
          "correct": false,
          "explanation_md": "차원을 줄여도 \"어떤 것이 자연스러운가\"라는 질문은 남습니다. 잠재변수는 그 질문을 더 단순한 공간으로 옮길 뿐입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "손글씨 숫자 이미지처럼, 실제 데이터는 가능한 모든 픽셀 조합 가운데 좁고 얇은 영역에만 모여 있습니다. 이 사실이 생성 모델에 주는 뜻은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "distribution-and-latent-variable",
      "concept_tags": [
        "math.latent-variable"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "얼굴·문장·음악·영상 생성이 모두 이 관점을 공유합니다 — 단순한 $z$에서 복잡한 $x$로 가는 길을 배웁니다.",
      "id": "quiz-math-generative-ai-math-1-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "복잡한 $x$ 뒤에 더 단순한 원인 $z$가 있다고 보고, $z$에서 $x$로 가는 변환을 배웁니다.",
          "correct": true,
          "explanation_md": "단순한 구름 모양의 $z$ 분포가 초승달처럼 휜 데이터 분포로 변환됩니다. 모델이 배우는 것은 그 변환입니다.",
          "id": "a"
        },
        {
          "body_md": "$z$는 관찰된 데이터의 일부입니다.",
          "correct": false,
          "explanation_md": "잠재(latent)라는 이름 그대로 관찰되지 않습니다. 데이터 뒤에 있다고 **가정하는** 변수입니다.",
          "id": "b"
        },
        {
          "body_md": "$x$와 $z$는 항상 같은 차원이어야 합니다.",
          "correct": false,
          "explanation_md": "보통 $z$가 훨씬 낮은 차원입니다. 그래서 \"압축\"이라는 표현이 자연스럽습니다.",
          "id": "c"
        },
        {
          "body_md": "적분이 있으므로 $p(x)$는 항상 쉽게 계산됩니다.",
          "correct": false,
          "explanation_md": "정반대입니다. 모든 $z$를 훑는 적분이라 직접 계산하기 어렵고, 그래서 다음 절의 ELBO 같은 우회가 필요합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "잠재변수 $z$를 도입하는 관점 $p(x) = \\int p(x \\mid z)\\,p(z)\\,dz$가 뜻하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "distribution-and-latent-variable",
      "concept_tags": [
        "math.generative-model"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "외우기와 배우기의 구분은 4장 regularization에서 본 것과 같은 문제의식입니다.",
      "id": "quiz-math-generative-ai-math-1-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "재현이 목표라면 데이터베이스면 충분합니다. 목표는 훈련 데이터들이 만든 \"나올 법한 영역\"을 배우고 그 안에서 **새** 표본을 만드는 것입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 좋은 생성 모델은 단순히 훈련 데이터를 외우지 않습니다. $p_\\theta(x)$가 $p_{\\text{data}}(x)$를 흉내 내고, 거기서 새 데이터를 뽑는 것이 목표입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "생성 모델의 목표는 훈련 데이터를 최대한 정확히 재현하는 것입니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "vae-and-elbo",
      "concept_tags": [
        "math.vae"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "손글씨 2 하나를 보더라도 획 두께나 기울기에는 작은 불확실성이 있습니다. 분포로 압축한다는 것은 그 불확실성을 표현에 남긴다는 뜻입니다.",
      "id": "quiz-math-generative-ai-math-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "잠재벡터 하나가 아니라 잠재벡터가 나올 **분포**($\\mu$와 $\\log\\sigma^2$)를 내놓습니다.",
          "correct": true,
          "explanation_md": "\"정확히 이 점\"이 아니라 \"이 근처의 구름\"으로 압축합니다. 덕분에 잠재공간이 부드러워져 아무 점이나 뽑아도 갑자기 이상한 결과로 튀는 일이 줄어듭니다.",
          "id": "a"
        },
        {
          "body_md": "압축을 하지 않고 원본을 그대로 전달합니다.",
          "correct": false,
          "explanation_md": "압축은 합니다. 다른 것은 압축 결과가 점인가 분포인가입니다.",
          "id": "b"
        },
        {
          "body_md": "디코더 없이 인코더만으로 데이터를 생성합니다.",
          "correct": false,
          "explanation_md": "생성은 디코더가 합니다. 인코더는 데이터를 보고 \"어떤 잠재 원인에서 나왔을 법한가\"를 말합니다.",
          "id": "c"
        },
        {
          "body_md": "잠재 차원이 데이터 차원보다 큽니다.",
          "correct": false,
          "explanation_md": "보통 더 작습니다. 차원의 크기가 VAE를 정의하는 특징은 아닙니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "VAE의 인코더가 일반 오토인코더와 다른 점은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "vae-and-elbo",
      "concept_tags": [
        "math.elbo"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "직접 못 푸는 목표를 계산 가능한 하한으로 바꾸는 것 — 이것이 변분(variational) 방법의 핵심 전략입니다.",
      "id": "quiz-math-generative-ai-math-2-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "$\\log p(x)$는 모든 $z$를 훑는 적분을 포함해 직접 계산하기 어렵기 때문입니다.",
          "correct": true,
          "explanation_md": "정직한 목표는 $\\log p(x)$이지만 계산이 안 됩니다. ELBO는 그 **하한**이라, 하한을 올리면 원래 목표도 함께 밀어 올릴 수 있습니다.",
          "id": "a"
        },
        {
          "body_md": "ELBO가 $\\log p(x)$보다 항상 큰 값이기 때문입니다.",
          "correct": false,
          "explanation_md": "반대입니다. ELBO는 **하한**이므로 $\\log p(x)$ 이하입니다. 그래서 올려서 밀어붙이는 전략이 성립합니다.",
          "id": "b"
        },
        {
          "body_md": "$\\log p(x)$를 쓰면 잠재공간이 필요 없어지기 때문입니다.",
          "correct": false,
          "explanation_md": "잠재공간은 목표 함수 선택과 무관하게 VAE의 구조입니다. 문제는 계산 가능성입니다.",
          "id": "c"
        },
        {
          "body_md": "ELBO는 재구성 항만으로 이루어져 계산이 단순하기 때문입니다.",
          "correct": false,
          "explanation_md": "재구성 항과 KL 항 두 개로 이루어집니다. 재구성은 원본을 되살리라고, KL은 잠재공간을 단정하게 정리하라고 요구합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "VAE가 $\\log p(x)$ 대신 ELBO를 올리는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "vae-and-elbo",
      "concept_tags": [
        "math.vae",
        "math.gradient"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "무작위성은 $\\epsilon$에 남기고 학습 파라미터는 미분 가능한 경로에 두는 것 — 이 재배치 하나가 VAE 학습을 가능하게 합니다.",
      "hint_md": "무작위로 값을 뽑는 연산을 그대로 두면 gradient가 어디서 끊기는지 생각해 보세요.",
      "id": "quiz-math-generative-ai-math-2-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "샘플링이 낀 모델도 경사하강법으로 학습되게 만듭니다.",
          "correct": true,
          "explanation_md": "무작위성을 $\\epsilon$으로 밀어내면 $\\mu$, $\\log\\sigma^2$까지 곱셈·덧셈의 **미분 가능한 길**이 이어집니다. 그래서 gradient가 인코더까지 도달합니다.",
          "id": "a"
        },
        {
          "body_md": "잠재 차원을 자동으로 정해 줍니다.",
          "correct": false,
          "explanation_md": "차원은 설계자가 정합니다. trick이 다루는 것은 차원이 아니라 미분 가능성입니다.",
          "id": "b"
        },
        {
          "body_md": "KL 항을 계산에서 제거합니다.",
          "correct": false,
          "explanation_md": "KL 항은 그대로 남습니다. 잠재공간을 정리하는 역할이 사라지면 VAE가 성립하지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "디코더를 결정론적으로 만듭니다.",
          "correct": false,
          "explanation_md": "디코더의 성격을 바꾸는 것이 아닙니다. 바꾸는 것은 무작위성이 계산 그래프의 **어디에 놓이는가**입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "reparameterization trick이 해결하는 문제는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "gan-overview",
      "concept_tags": [
        "math.gan"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "위조범과 감별사의 비유가 정확합니다 — 위조범이 나아지면 감별사가 날카로워지고, 감별사가 날카로워지면 위조범이 정교해집니다.",
      "id": "quiz-math-generative-ai-math-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "판별자가 주는 기울기가 어느 방향이 가짜 같아 보이는지 알려 주기 때문입니다.",
          "correct": true,
          "explanation_md": "생성자는 판별자를 속이는 과정에서 배웁니다. 실제 데이터 분포를 직접 계산하지 않아도 그 분포에 가까워지는 것이 이 구조의 묘미입니다.",
          "id": "a"
        },
        {
          "body_md": "훈련 데이터에서 가장 비슷한 이미지를 찾아 복사하기 때문입니다.",
          "correct": false,
          "explanation_md": "복사하지 않습니다. 생성자는 노이즈 $z$에서 출발해 이미지를 만들고, 훈련 데이터를 직접 보지도 않습니다.",
          "id": "b"
        },
        {
          "body_md": "판별자가 정답 이미지를 생성자에게 전달하기 때문입니다.",
          "correct": false,
          "explanation_md": "전달되는 것은 이미지가 아니라 **기울기**입니다. 판별자의 출력은 진짜일 확률 하나뿐입니다.",
          "id": "c"
        },
        {
          "body_md": "생성자와 판별자가 같은 가중치를 공유하기 때문입니다.",
          "correct": false,
          "explanation_md": "두 모델은 별개이고 목표도 반대입니다. G-step에서는 D가, D-step에서는 G가 고정됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "GAN에서 생성자가 \"정답 이미지\" 없이도 배울 수 있는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "gan-overview",
      "concept_tags": [
        "math.gan"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "수식의 $\\min_G \\max_D$는 코드에서 두 모델을 번갈아 업데이트하는 방식으로 구현됩니다 — 동시에 최적화하는 것이 아닙니다.",
      "id": "quiz-math-generative-ai-math-3-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "판별자가 진짜와 가짜를 더는 구별하지 못하는 지점",
          "correct": true,
          "explanation_md": "$D$가 어느 쪽에도 확신을 갖지 못한다는 것은 두 분포가 겹쳤다는 뜻입니다. $D$의 출력이 $0.5$로 수렴하는 상태가 그 지점입니다.",
          "id": "a"
        },
        {
          "body_md": "판별자가 모든 가짜를 완벽히 잡아내는 지점",
          "correct": false,
          "explanation_md": "그것은 생성자가 실패한 상태입니다. 판별자가 이기면 게임이 끝난 것이 아니라 생성이 안 되고 있는 것입니다.",
          "id": "b"
        },
        {
          "body_md": "생성자의 손실이 0이 되는 지점",
          "correct": false,
          "explanation_md": "두 모델이 서로를 밀어내므로 한쪽 손실이 0으로 수렴하는 것이 목표가 아닙니다. 균형이 목표입니다.",
          "id": "c"
        },
        {
          "body_md": "생성자가 훈련 데이터와 똑같은 이미지를 만드는 지점",
          "correct": false,
          "explanation_md": "똑같이 만드는 것은 외우기입니다. 목표는 같은 **분포**에서 나온 새 표본입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "GAN 학습의 이상적인 종착점은 어디일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "gan-overview",
      "concept_tags": [
        "math.gan"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "손실 값이 좋아 보인다는 것이 분포를 맞췄다는 증거가 되지 않습니다 — GAN에서 특히 그렇습니다.",
      "id": "quiz-math-generative-ai-math-3-003",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "mode collapse — 생성자가 판별자를 속이기 쉬운 일부 패턴에만 몰린 상태",
          "correct": true,
          "explanation_md": "속이는 데만 성공하면 되므로 다양성을 잃어도 손실은 나쁘지 않아 보일 수 있습니다. 그래서 손실 곡선만으로는 잡히지 않고 샘플의 다양성을 함께 봐야 합니다.",
          "id": "a"
        },
        {
          "body_md": "학습이 잘 수렴한 상태",
          "correct": false,
          "explanation_md": "분포를 맞추는 것이 목표인데 일부 패턴만 낸다면 분포를 맞춘 것이 아닙니다. 정상 학습과 mode collapse를 구분해야 하는 이유가 이것입니다.",
          "id": "b"
        },
        {
          "body_md": "판별자가 너무 약해진 상태",
          "correct": false,
          "explanation_md": "판별자 강도만으로 단정할 수 없습니다. 관찰된 사실은 생성 결과의 다양성이 무너졌다는 것입니다.",
          "id": "c"
        },
        {
          "body_md": "학습률이 너무 작은 상태",
          "correct": false,
          "explanation_md": "학습률이 작으면 전반적으로 느려집니다. 특정 패턴으로 쏠리는 현상과는 다른 증상입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "GAN 학습 중 생성 결과가 몇 가지 패턴만 반복해서 나옵니다. 손실 값은 안정적으로 보입니다. 이 상황을 무엇으로 읽어야 할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "diffusion-and-noise-schedule",
      "concept_tags": [
        "math.diffusion"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "쉬운 방향(망가뜨리기)을 먼저 정의하고, 어려운 방향(되돌리기)만 신경망에게 배우게 하는 것 — 이것이 diffusion의 설계입니다.",
      "id": "quiz-math-generative-ai-math-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "\"여기 섞인 노이즈가 무엇인가\"라는 한 단계 문제로 학습을 쉽게 만들기 위해서입니다.",
          "correct": true,
          "explanation_md": "\"아무것도 없는 곳에서 완성 이미지를 그려라\"는 너무 어렵습니다. 노이즈를 조금 더한 상태를 보여 주고 그 노이즈를 맞히게 하면 풀 수 있는 문제가 됩니다.",
          "id": "a"
        },
        {
          "body_md": "훈련 데이터를 늘리기 위해서입니다.",
          "correct": false,
          "explanation_md": "데이터 증강이 목적이 아닙니다. forward process는 되돌리는 법을 배우기 위한 **문제 만들기**입니다.",
          "id": "b"
        },
        {
          "body_md": "원본 이미지를 압축하기 위해서입니다.",
          "correct": false,
          "explanation_md": "압축은 VAE의 잠재공간 이야기입니다. diffusion의 forward는 압축이 아니라 파괴입니다.",
          "id": "c"
        },
        {
          "body_md": "노이즈가 섞인 이미지가 더 자연스럽기 때문입니다.",
          "correct": false,
          "explanation_md": "자연스러움과 무관합니다. 망가뜨리는 과정을 정의해 두어야 그 역과정을 배울 수 있다는 것이 이유입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "diffusion이 이미지를 만들기 위해 **먼저 망가뜨리는** 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "diffusion-and-noise-schedule",
      "concept_tags": [
        "math.diffusion"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "$t=0$에서 $\\sqrt{\\bar\\alpha_t}=1.0$으로 원본 그대로이고, $t$가 커질수록 원본 비중이 줄어 결국 무작위 잡음처럼 보이게 됩니다.",
      "id": "quiz-math-generative-ai-math-4-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "각 시점 $t$에서 원본과 노이즈를 섞는 비율의 시간표",
          "correct": true,
          "explanation_md": "forward 공식이 섞는 비율의 **형태**를 정하고, schedule이 그 비율이 시간에 따라 어떻게 변할지를 정합니다. linear와 cosine이 서로 다른 $\\sqrt{\\bar\\alpha_t}$ 곡선을 그립니다.",
          "id": "a"
        },
        {
          "body_md": "신경망의 층 수와 크기",
          "correct": false,
          "explanation_md": "모델 구조와 무관합니다. schedule은 데이터를 어떻게 망가뜨릴지에 대한 규칙입니다.",
          "id": "b"
        },
        {
          "body_md": "샘플링에 쓸 학습률",
          "correct": false,
          "explanation_md": "학습률은 옵티마이저의 값입니다. schedule은 노이즈 비율의 시간표입니다.",
          "id": "c"
        },
        {
          "body_md": "생성할 이미지의 해상도",
          "correct": false,
          "explanation_md": "해상도는 데이터 형식의 문제이고 schedule과 별개입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "noise schedule이 정하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "diffusion-and-noise-schedule",
      "concept_tags": [
        "math.diffusion"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "학습에서는 원본을 망가뜨려 문제를 만들고, 생성에서는 원본 없이 노이즈에서 출발합니다 — 같은 reverse process를 쓰지만 시작점이 다릅니다.",
      "id": "quiz-math-generative-ai-math-4-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "무작위 노이즈 — 진짜 원본 없이 시작합니다.",
          "correct": true,
          "explanation_md": "학습한 reverse process를 따라가면 훈련 데이터 분포에 있을 법한 새 이미지가 나타납니다. 원본이 필요하다면 새 이미지를 만든다고 할 수 없습니다.",
          "id": "a"
        },
        {
          "body_md": "훈련 데이터 중 한 장의 원본 이미지",
          "correct": false,
          "explanation_md": "원본에서 출발하면 그 이미지의 변형일 뿐입니다. 생성은 노이즈에서 시작합니다.",
          "id": "b"
        },
        {
          "body_md": "잠재공간에서 인코더가 만든 $z$",
          "correct": false,
          "explanation_md": "그것은 VAE의 방식입니다. diffusion은 노이즈에서 시작해 단계적으로 걷어냅니다.",
          "id": "c"
        },
        {
          "body_md": "판별자가 통과시킨 후보 이미지",
          "correct": false,
          "explanation_md": "판별자는 GAN의 구성 요소이고 diffusion에는 없습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "새 이미지를 생성할 때 diffusion 모델이 출발하는 지점은 어디일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "score-matching-and-sde-ode",
      "concept_tags": [
        "math.score"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "diffusion에서 \"노이즈를 어떻게 걷어낼까\"였던 질문이, score 관점에서는 \"확률밀도가 커지는 방향은 어디인가\"가 됩니다.",
      "id": "quiz-math-generative-ai-math-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "그 자리에서 로그밀도가 가장 빠르게 커지는 방향, 즉 데이터가 많이 몰린 쪽",
          "correct": true,
          "explanation_md": "지형도 위의 등산 방향표와 같습니다 — 높이가 $\\log p(x)$이고 화살표가 가장 빨리 올라가는 방향입니다. 생성은 밀도가 낮은 노이즈에서 높은 데이터 영역으로 이동하는 일입니다.",
          "id": "a"
        },
        {
          "body_md": "가장 가까운 훈련 데이터 점의 방향",
          "correct": false,
          "explanation_md": "특정 점이 아니라 **밀도**의 기울기입니다. 여러 데이터가 만든 분포 전체가 방향을 정합니다.",
          "id": "b"
        },
        {
          "body_md": "손실이 가장 빨리 줄어드는 방향",
          "correct": false,
          "explanation_md": "손실이 아니라 로그밀도의 기울기입니다. 대상이 다릅니다.",
          "id": "c"
        },
        {
          "body_md": "노이즈가 가장 큰 방향",
          "correct": false,
          "explanation_md": "노이즈를 향하는 것이 아니라 노이즈에서 벗어나 데이터 쪽으로 가는 방향입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "score $\\nabla_x \\log p(x)$가 가리키는 방향은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "score-matching-and-sde-ode",
      "concept_tags": [
        "math.score"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "정규화가 무엇을 감췄는지 아는 것도 시각화를 읽는 능력입니다. 길이를 표준화한 벡터장에서는 크기 비교를 하지 않습니다.",
      "id": "quiz-math-generative-ai-math-5-002",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "화살표 길이로 실제 score의 크기나 중심까지의 거리를 판단하는 것",
          "correct": true,
          "explanation_md": "이 자산은 방향을 읽기 쉽도록 길이를 **모두 정규화**했습니다. 실제 가우시안 score의 크기는 중심에서 멀수록 커지지만 정규화한 벡터장은 그 크기를 숨깁니다.",
          "id": "a"
        },
        {
          "body_md": "화살표가 어느 쪽을 향하는지 비교하는 것",
          "correct": false,
          "explanation_md": "방향 비교는 정규화가 의도한 읽기입니다. 그래서 길이를 정규화한 것입니다.",
          "id": "b"
        },
        {
          "body_md": "데이터가 몰린 중심이 어디인지 파악하는 것",
          "correct": false,
          "explanation_md": "화살표가 향하는 곳이 밀도가 큰 쪽이므로 중심의 위치는 읽을 수 있습니다.",
          "id": "c"
        },
        {
          "body_md": "노이즈 수준에 따라 방향장이 어떻게 달라지는지 비교하는 것",
          "correct": false,
          "explanation_md": "노이즈 수준별 상태를 나란히 둔 이유가 바로 그 비교입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "score 벡터장을 그릴 때 방향을 읽기 쉽도록 화살표 길이를 모두 같게 정규화하는 경우가 있습니다. 이렇게 그린 벡터장에서 읽으면 **안 되는** 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "score-matching-and-sde-ode",
      "concept_tags": [
        "math.score",
        "math.sde"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "score 관점은 diffusion·score-based model·probability-flow ODE·빠른 결정론적 sampler를 한 틀에서 비교하게 해 줍니다.",
      "id": "quiz-math-generative-ai-math-5-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "같은 score를 재료로 쓰지만 score 앞의 계수와 무작위항이 달라 서로 다른 방정식입니다.",
          "correct": true,
          "explanation_md": "\"같은 방향장, 다른 걸음걸이\"로 요약할 수 있습니다. SDE에는 무작위항이 있어 경로가 매번 다르고, ODE는 결정론적이라 같은 출발점에서 같은 경로를 그립니다.",
          "id": "a"
        },
        {
          "body_md": "완전히 같은 방정식을 다르게 부르는 이름입니다.",
          "correct": false,
          "explanation_md": "재료가 같을 뿐 방정식이 다릅니다. 그래서 sampler와 solver 선택이 실제로 결과에 영향을 줍니다.",
          "id": "b"
        },
        {
          "body_md": "ODE는 score를 쓰지 않습니다.",
          "correct": false,
          "explanation_md": "둘 다 score를 씁니다. 차이는 계수와 무작위항의 유무입니다.",
          "id": "c"
        },
        {
          "body_md": "SDE는 학습에, ODE는 생성에만 쓰입니다.",
          "correct": false,
          "explanation_md": "둘 다 생성 단계의 적분 방식입니다. 학습은 score를 배우는 별도의 과정입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "역시간 SDE와 probability-flow ODE의 관계로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "ai-link-generation-common-math",
      "concept_tags": [
        "math.generative-model"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "생성 AI 기술은 이름이 빠르게 바뀌지만 수학적 뼈대는 비교적 안정적입니다. 뼈대를 잡으면 새 모델 이름을 만나도 차분히 분해할 수 있습니다.",
      "id": "quiz-math-generative-ai-math-6-001",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "$p_\\theta(x) \\approx p_{\\text{data}}(x)$를 만들고, 그 분포에서 $x$를 뽑는다.",
          "correct": true,
          "explanation_md": "왼쪽이 학습(분포 흉내 내기), 오른쪽이 생성(표본 뽑기)입니다. 네 모델은 이 두 질문에 서로 다른 답을 냈을 뿐입니다.",
          "id": "a"
        },
        {
          "body_md": "훈련 데이터를 가장 잘 압축하는 표현을 찾는다.",
          "correct": false,
          "explanation_md": "압축은 VAE의 방식이고 GAN·diffusion은 그렇게 작동하지 않습니다. 공통 목표는 압축이 아니라 분포입니다.",
          "id": "b"
        },
        {
          "body_md": "판별자를 속이는 표본을 만든다.",
          "correct": false,
          "explanation_md": "판별자는 GAN에만 있습니다. 다른 세 모델에는 존재하지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "노이즈를 예측하는 신경망을 학습한다.",
          "correct": false,
          "explanation_md": "노이즈 예측은 diffusion의 방식입니다. 네 모델의 학습 신호는 각각 재구성+KL, 적대적 손실, 노이즈 MSE, 다음 토큰 교차엔트로피로 다릅니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "VAE·GAN·Diffusion·Autoregressive 모델이 공유하는 큰 목표를 한 줄로 옳게 적은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "ai-link-generation-common-math",
      "concept_tags": [
        "math.sampling"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"어떤 분포를 배우고, 어떤 방식으로 표본을 뽑는가\" — 모델을 설계하거나 사용할 때 늘 이 두 질문으로 돌아옵니다.",
      "id": "quiz-math-generative-ai-math-6-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "맞습니다. 어휘 전체에 놓인 분포에서 토큰을 뽑는 일이고, temperature가 그 분포의 뾰족함을 조절합니다. 5장의 샘플링과 같은 구조입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "이 절이 텍스트·이미지·영상·음성을 한 틀로 묶는 근거가 정확히 이것입니다. 데이터의 모양만 다를 뿐 질문은 같습니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "LLM의 다음 토큰 생성도 이 장의 \"분포에서 표본을 뽑는다\"는 틀로 읽을 수 있습니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.generative-ai-math",
      "bound_section": "ai-link-generation-common-math",
      "concept_tags": [
        "math.generative-model",
        "math.shape"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "데이터 모양만 보면 서로 다른 과목처럼 보이지만, 학습의 질문과 생성의 질문은 그대로입니다.",
      "id": "quiz-math-generative-ai-math-6-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "데이터의 모양(shape)과 표본을 뽑는 방식이고, 큰 질문 두 개는 같습니다.",
          "correct": true,
          "explanation_md": "토큰 시퀀스·픽셀 격자·파형/스펙트로그램·시간축 프레임으로 shape이 다르고, 한 번에 뽑을지 여러 단계로 뽑을지도 다릅니다. 그러나 \"어떤 분포인가, 어떻게 뽑는가\"는 공통입니다.",
          "id": "a"
        },
        {
          "body_md": "분포를 배운다는 목표 자체가 달라집니다.",
          "correct": false,
          "explanation_md": "목표는 같습니다. 이 절 전체가 그 공통점을 세우기 위한 것입니다.",
          "id": "b"
        },
        {
          "body_md": "확률의 정의가 도메인마다 달라집니다.",
          "correct": false,
          "explanation_md": "확률의 정의는 같습니다. 달라지는 것은 확률을 얹는 대상의 형태입니다.",
          "id": "c"
        },
        {
          "body_md": "생성에 무작위성이 필요한지 여부가 달라집니다.",
          "correct": false,
          "explanation_md": "무작위성을 얼마나 남길지는 sampler 설계의 선택이고, 도메인이 자동으로 정하지 않습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "텍스트·이미지·음성·영상 생성에서 실제로 달라지는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.information-theory-loss": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "entropy",
      "concept_tags": [
        "math.information"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "확률이 작을수록 놀라움이 커지는 성질을 $-\\log p$가 정확히 담고 있습니다. 이 한 사건의 놀라움을 분포 전체에 대해 평균 낸 것이 엔트로피입니다.",
      "id": "quiz-math-information-theory-loss-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "거의 확실한 일을 들으면 새로 얻는 정보가 작기 때문입니다.",
          "correct": true,
          "explanation_md": "\"내일도 해가 뜹니다\"는 확률이 1에 가까워 놀랍지 않습니다. $p=1.00$이면 $-\\ln 1 = 0$이라 정보량이 정확히 $0$입니다 — 이미 확실한 일은 알려 줘도 새 정보가 없습니다.",
          "id": "a"
        },
        {
          "body_md": "로그 함수가 항상 음수이기 때문입니다.",
          "correct": false,
          "explanation_md": "로그가 음수인 것은 $0<p<1$ 구간의 성질일 뿐, 정의의 **이유**가 아닙니다. 이유는 놀라움과 확률이 반대로 움직여야 한다는 요구에서 옵니다.",
          "id": "b"
        },
        {
          "body_md": "확률이 낮은 사건일수록 계산이 정확해지기 때문입니다.",
          "correct": false,
          "explanation_md": "정확도와는 무관합니다. 재려는 대상 자체가 \"이 사건을 알게 됐을 때 얼마나 놀라운가\"입니다.",
          "id": "c"
        },
        {
          "body_md": "단위를 bit로 맞추기 위해서입니다.",
          "correct": false,
          "explanation_md": "단위는 로그의 밑이 정합니다 — 밑이 2면 bit, 자연로그면 nat입니다. 중요한 것은 단위가 아니라 모양입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "정보량 $I(x) = -\\log p(x)$가 확률과 **반대로** 움직이도록 정의된 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "entropy",
      "concept_tags": [
        "math.entropy"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "그래서 엔트로피는 라벨링할 샘플 고르기나 낯선 입력 감지처럼 \"모델이 헷갈리는 지점\"을 찾는 데 쓰입니다 — 정답을 판정하는 도구가 아닙니다.",
      "id": "quiz-math-information-theory-loss-1-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "모델이 확신하고 있다는 것 — 정답 여부는 알 수 없습니다.",
          "correct": true,
          "explanation_md": "엔트로피는 분포가 뾰족한지 평평한지를 잽니다. 확신과 정답은 다른 축이라, 낮은 엔트로피는 확신을 말할 뿐 맞았는지는 말하지 않습니다.",
          "id": "a"
        },
        {
          "body_md": "모델의 예측이 정답일 확률이 높다는 것",
          "correct": false,
          "explanation_md": "본문이 명시적으로 선을 그은 부분입니다 — 값이 낮으면 확신, 높으면 혼란을 뜻할 뿐 **정답 여부를 말해 주지는 않습니다**. 자신 있게 틀릴 수 있습니다.",
          "id": "b"
        },
        {
          "body_md": "모델이 학습 데이터를 충분히 보지 못했다는 것",
          "correct": false,
          "explanation_md": "학습량과 직접 이어지지 않습니다. 오히려 과신하는 모델이 낮은 엔트로피를 낼 수도 있습니다.",
          "id": "c"
        },
        {
          "body_md": "출력 분포의 합이 1이 아니라는 것",
          "correct": false,
          "explanation_md": "합이 1인 것은 확률분포의 전제이고, 엔트로피는 그 전제 위에서 계산합니다. 합과 엔트로피 값은 별개입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "분류 모델의 출력 분포에서 엔트로피가 낮게 나왔습니다. 이 값이 말해 주는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "entropy",
      "concept_tags": [
        "math.entropy"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "단위보다 중요한 것은 모양입니다 — 확률이 작을수록 놀라움이 커진다는 성질은 어느 밑을 쓰든 같습니다.",
      "id": "quiz-math-information-theory-loss-1-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "맞습니다. 밑이 2면 bit, 자연로그면 nat입니다. 값의 절대 크기는 달라지지만 \"뾰족한가 평평한가\"라는 비교의 의미는 그대로입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "밑에 따라 단위가 정해집니다. 그래서 두 값을 비교할 때는 같은 밑으로 계산했는지 먼저 확인해야 합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "엔트로피의 단위가 bit인지 nat인지는 로그의 밑을 무엇으로 잡았는지에 따라 달라집니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "cross-entropy",
      "concept_tags": [
        "math.cross-entropy"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "계산이 매번 정답 항 하나로 좁혀지는 이유가 이것입니다. 그래서 분류 손실은 결국 \"정답 라벨에 얼마나 확률을 줬는가\" 하나로 정리됩니다.",
      "id": "quiz-math-information-theory-loss-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "정답이 아닌 클래스의 $p(x)$가 모두 0이라 그 항들이 사라지기 때문입니다.",
          "correct": true,
          "explanation_md": "$H(p,q)=-\\sum_x p(x)\\log q(x)$에서 각 항에 $p(x)$가 곱해집니다. 원-핫은 정답 하나에만 1을 주므로 나머지 항은 $0 \\times \\log q = 0$으로 지워집니다.",
          "id": "a"
        },
        {
          "body_md": "정답이 아닌 클래스의 $q(x)$가 0이기 때문입니다.",
          "correct": false,
          "explanation_md": "$q$는 모델의 예측이라 오답 클래스에도 0보다 큰 확률이 실립니다. 지워지는 것은 $q$가 아니라 **$p$가 0**이라서입니다.",
          "id": "b"
        },
        {
          "body_md": "로그가 정답 항만 남기는 성질을 갖기 때문입니다.",
          "correct": false,
          "explanation_md": "로그에는 그런 선택 기능이 없습니다. 항을 고르는 것은 곱해지는 $p(x)$입니다.",
          "id": "c"
        },
        {
          "body_md": "softmax가 정답 클래스에만 확률을 몰아주기 때문입니다.",
          "correct": false,
          "explanation_md": "softmax는 모든 클래스에 0보다 큰 몫을 남깁니다. 그리고 이 단순화는 예측 $q$가 아니라 정답 $p$의 모양에서 나옵니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "정답이 원-핫 분포일 때 교차 엔트로피가 $-\\log q(y)$ **한 항**으로 줄어드는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "cross-entropy",
      "concept_tags": [
        "math.cross-entropy"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "그래서 교차 엔트로피를 줄이는 일은 **정답 라벨이 나올 확률을 최대화하는 일**과 같습니다.",
      "id": "quiz-math-information-theory-loss-2-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "벌점은 정답에 준 확률이 작을수록 커집니다.",
          "correct": true,
          "explanation_md": "정답 class 2에 준 확률이 $0.80 \\to 0.40 \\to 0.10$으로 줄어드는 동안 벌점이 커집니다. 원-핫 정답에서 손실이 $-\\log q(y)$ 하나로 정해지기 때문입니다.",
          "id": "a"
        },
        {
          "body_md": "벌점은 오답 클래스에 준 확률의 합으로 정해집니다.",
          "correct": false,
          "explanation_md": "오답 항은 $p(x)=0$이라 계산에서 지워집니다. 값을 정하는 것은 오직 정답 항에 실린 확률입니다.",
          "id": "b"
        },
        {
          "body_md": "정답 분포가 바뀌어야 벌점이 달라집니다.",
          "correct": false,
          "explanation_md": "문두에서 정답 분포를 고정해 둔 이유가 이 오해를 막기 위해서입니다. 정답은 그대로인데 예측만 달라져도 벌점이 움직입니다.",
          "id": "c"
        },
        {
          "body_md": "예측 분포가 평평할수록 벌점이 작아집니다.",
          "correct": false,
          "explanation_md": "애매한 예측(unsure) 상태가 좋은 예측보다 벌점이 큽니다. 평평함 자체가 아니라 정답에 얼마를 실었는지가 기준입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "정답이 class 2인 원-핫 분포로 고정된 채, 예측이 class 2에 각각 $0.80$·$0.40$·$0.10$을 준 세 경우의 교차 엔트로피가 $0.2231$·$0.9163$·$2.3026$이었습니다. 이 관찰이 말하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "cross-entropy",
      "concept_tags": [
        "math.cross-entropy"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "두 값의 관계는 다음 절에서 정리됩니다 — 교차 엔트로피에서 정답 분포의 엔트로피를 빼면 KL 발산이 남습니다.",
      "id": "quiz-math-information-theory-loss-2-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "엔트로피는 **한 분포**의 불확실성을 재고, 교차 엔트로피는 **두 분포**를 비교해 벌점을 매깁니다. 재는 대상의 개수부터 다릅니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 학습에서는 \"모델 예측이 정답에서 얼마나 벗어났는가\"가 필요하고, 그 벌점을 만드는 것이 교차 엔트로피입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "엔트로피와 교차 엔트로피는 같은 값을 다르게 부르는 이름입니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "kl-divergence-and-mutual-information",
      "concept_tags": [
        "math.kl-divergence"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "\"정답에 맞추도록 학습한다\"는 말은 수학적으로 \"예측 분포 $q$를 정답 분포 $p$에 가깝게 만든다\"는 뜻입니다.",
      "id": "quiz-math-information-theory-loss-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "총 벌점에서 어쩔 수 없는 불확실성을 빼면 모델이 틀려서 생긴 초과 벌점만 남는다는 것",
          "correct": true,
          "explanation_md": "정답 분포가 애초에 애매하면 아무리 좋은 모델도 그 불확실성을 없앨 수 없습니다. 우리가 고칠 수 있는 부분만 떼어 낸 것이 KL입니다.",
          "id": "a"
        },
        {
          "body_md": "교차 엔트로피가 항상 엔트로피보다 작다는 것",
          "correct": false,
          "explanation_md": "반대입니다. KL이 항상 0 이상이므로 $H(p,q) \\ge H(p)$입니다 — 두 분포가 완전히 같을 때만 같아집니다.",
          "id": "b"
        },
        {
          "body_md": "$H(p)$를 줄이면 손실이 줄어든다는 것",
          "correct": false,
          "explanation_md": "$H(p)$는 정답 분포가 고정된 학습에서 **상수**입니다. 모델이 건드릴 수 있는 값이 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "KL 발산과 교차 엔트로피는 서로 다른 방향으로 움직인다는 것",
          "correct": false,
          "explanation_md": "$H(p)$가 상수이므로 둘은 같은 방향으로 움직입니다. 그래서 교차 엔트로피를 줄이는 일과 KL을 줄이는 일이 같은 학습이 됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "$D_{KL}(p\\|q) = H(p,q) - H(p)$라는 분해가 말해 주는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "kl-divergence-and-mutual-information",
      "concept_tags": [
        "math.kl-divergence"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "$D_{KL}(p\\|q)=H(p,q)-H(p)$라는 분해도 **첫 인자가 $p$일 때만** 성립합니다. 같은 $p,q$ 글자를 쓴다고 방향이 같지는 않습니다.",
      "id": "quiz-math-information-theory-loss-3-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "순서를 바꾸면 값이 달라지는 비대칭 측정값이기 때문입니다.",
          "correct": true,
          "explanation_md": "$D_{KL}(p\\|q)$와 $D_{KL}(q\\|p)$는 일반적으로 다릅니다. 그래서 증류는 흔히 $D_{KL}(p\\|q)$를, VAE·RLHF는 $D_{KL}(q\\|p)$를 쓰는 식으로 장면마다 방향이 갈립니다.",
          "id": "a"
        },
        {
          "body_md": "순서에 따라 값의 부호가 바뀌기 때문입니다.",
          "correct": false,
          "explanation_md": "KL은 어느 순서로 써도 항상 0 이상입니다. 달라지는 것은 부호가 아니라 크기와 그 값이 뜻하는 바입니다.",
          "id": "b"
        },
        {
          "body_md": "순서를 바꾸면 계산이 불가능해지기 때문입니다.",
          "correct": false,
          "explanation_md": "계산은 양쪽 다 됩니다. 문제는 계산 가능성이 아니라 **무엇을 무엇에 맞추려는가**가 달라진다는 점입니다.",
          "id": "c"
        },
        {
          "body_md": "첫 인자가 항상 모델의 예측이어야 하기 때문입니다.",
          "correct": false,
          "explanation_md": "고정된 규칙이 아닙니다. 분류에서는 정답이 첫 인자이고, VAE·RLHF에서는 움직이는 분포가 첫 인자입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "KL 발산을 쓸 때 **인자 순서**를 매번 확인해야 하는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "kl-divergence-and-mutual-information",
      "concept_tags": [
        "math.mutual-information"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "KL이 \"두 분포가 얼마나 다른가\"를 재는 도구라면, 상호정보량은 그 도구를 \"결합분포 대 독립 가정\"에 적용한 결과입니다.",
      "id": "quiz-math-information-theory-loss-3-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "실제 결합분포가 독립 가정에서 얼마나 벗어났는지를 KL로 잰 값",
          "correct": true,
          "explanation_md": "두 변수가 완전히 독립이면 결합분포가 주변분포의 곱과 같아 상호정보량이 0입니다. 결합표에서 주변분포와 독립 가정 표를 만들어 비교하는 이유입니다.",
          "id": "a"
        },
        {
          "body_md": "두 변수의 상관계수를 정보이론으로 다시 쓴 값",
          "correct": false,
          "explanation_md": "상관계수는 선형 관계만 잡습니다. 상호정보량은 분포 자체를 비교하므로 비선형 의존도 포착합니다.",
          "id": "b"
        },
        {
          "body_md": "두 분포의 엔트로피 차이",
          "correct": false,
          "explanation_md": "엔트로피 차이는 별개의 양입니다. 상호정보량은 결합분포와 독립 가정 분포 사이의 거리로 정의됩니다.",
          "id": "c"
        },
        {
          "body_md": "한 변수의 정보량이 다른 변수보다 얼마나 큰지",
          "correct": false,
          "explanation_md": "크기 비교가 아니라 **관계**의 세기입니다. 어느 쪽이 더 정보량이 큰지는 상호정보량이 답하는 질문이 아닙니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "상호정보량은 무엇을 재는 값일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "softmax-and-log-sum-exp",
      "concept_tags": [
        "math.softmax"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "로짓은 확률이 아닙니다 — 음수도 있고 합도 1이 아닙니다. 이 점수를 확률로 바꾸지 못하면 교차 엔트로피·샘플링·attention을 계산할 수 없습니다.",
      "id": "quiz-math-information-theory-loss-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "softmax는 순위를 유지한 채 점수를 확률로 번역합니다.",
          "correct": true,
          "explanation_md": "점수가 가장 컸던 class A가 확률에서도 가장 높은 0.62를 차지합니다. 바뀌는 것은 값의 형식(양수·합 1)이지 어느 후보가 앞서는가가 아닙니다.",
          "id": "a"
        },
        {
          "body_md": "softmax는 로짓의 값을 바꾸지 않습니다.",
          "correct": false,
          "explanation_md": "값은 크게 바뀝니다 — 음수였던 class D가 양수가 되고 합이 1로 맞춰집니다. 보존되는 것은 값이 아니라 순서입니다.",
          "id": "b"
        },
        {
          "body_md": "softmax는 가장 큰 로짓만 남깁니다.",
          "correct": false,
          "explanation_md": "모든 클래스에 0보다 큰 몫이 남습니다. 하나만 남기는 것은 argmax의 동작입니다.",
          "id": "c"
        },
        {
          "body_md": "softmax를 쓰면 로짓의 합이 원래대로 유지됩니다.",
          "correct": false,
          "explanation_md": "원래 합은 2.3이었지만 변환 후에는 정확히 1이 됩니다. 합을 1로 맞추는 것이 softmax의 목적 중 하나입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "로짓 `[2.0, 1.0, 0.3, -1.0]`이 softmax를 지나도 네 값의 **순서**는 그대로입니다. 이것이 뜻하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "softmax-and-log-sum-exp",
      "concept_tags": [
        "math.softmax",
        "math.floating-point"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "2장에서 본 부동소수점의 성질이 여기서 다시 등장합니다 — 같은 값이라도 계산 **순서**를 바꿔 오차가 폭발하지 않게 하는 것이 좋은 코드입니다.",
      "id": "quiz-math-information-theory-loss-4-002",
      "item_type": "code_reading",
      "options": [
        {
          "body_md": "결과는 그대로 두면서 지수 계산의 오버플로를 막기 위해서입니다.",
          "correct": true,
          "explanation_md": "분자와 분모에 같은 상수를 곱하는 것과 같아 값이 변하지 않습니다. 대신 지수의 입력이 0 이하로 내려가 $e^z$가 폭발하지 않습니다.",
          "id": "a"
        },
        {
          "body_md": "가장 큰 클래스를 계산에서 제외하기 위해서입니다.",
          "correct": false,
          "explanation_md": "제외하지 않습니다. 최댓값 클래스도 그대로 계산에 들어가며, 다만 그 자리의 지수 입력이 0이 됩니다.",
          "id": "b"
        },
        {
          "body_md": "확률의 합을 1로 만들기 위해서입니다.",
          "correct": false,
          "explanation_md": "합을 1로 만드는 것은 전체 합으로 나누는 단계가 담당합니다. 최댓값 빼기는 안정성만을 위한 처리입니다.",
          "id": "c"
        },
        {
          "body_md": "음수 로짓을 없애기 위해서입니다.",
          "correct": false,
          "explanation_md": "오히려 빼고 나면 대부분이 음수가 됩니다. 양수로 만드는 일은 지수함수가 알아서 합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "softmax를 계산하기 전에 로짓에서 **최댓값을 빼는** 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "softmax-and-log-sum-exp",
      "concept_tags": [
        "math.softmax"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "안정화 기법은 답을 바꾸지 않습니다. 답이 바뀐다면 그것은 근사이지 안정화가 아닙니다.",
      "id": "quiz-math-information-theory-loss-4-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "값이 달라지면 안정화가 아니라 왜곡입니다. 두 식의 결과가 같다는 점이 이 요령의 전제입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. **같은 값을 안전한 순서로** 계산하는 요령입니다. 수학적으로 동일하지만 부동소수점에서 폭발하지 않습니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "log-sum-exp의 최댓값 빼기 식은 원래 식과 **다른 값**을 주지만 더 안전합니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "calibration",
      "concept_tags": [
        "math.calibration"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "일기예보의 강수확률과 같습니다 — 80%라고 예보한 날들 중 실제로 약 80%에 비가 왔다면 정직한 예보입니다.",
      "id": "quiz-math-information-theory-loss-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "정확도는 얼마나 자주 맞히는가이고, calibration은 말한 확률과 실제 정답률이 맞는가입니다.",
          "correct": true,
          "explanation_md": "두 축은 독립적입니다. 정확도가 높아도 매번 0.99를 말하며 과신할 수 있고, 정확도가 비슷해도 확률이 실제 빈도와 잘 맞아 의사결정에 더 유용할 수 있습니다.",
          "id": "a"
        },
        {
          "body_md": "calibration이 높으면 정확도도 반드시 높습니다.",
          "correct": false,
          "explanation_md": "정확히 60%만 맞히면서 \"60%\"라고 말하는 모델은 잘 보정됐지만 정확하지는 않습니다. 두 축은 함께 움직이지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "정확도는 확률 출력에만, calibration은 라벨 출력에만 적용됩니다.",
          "correct": false,
          "explanation_md": "반대에 가깝습니다. calibration은 confidence라는 확률이 있어야 정의되고, 정확도는 최종 라벨만으로 계산됩니다.",
          "id": "c"
        },
        {
          "body_md": "둘 다 같은 값을 다른 방식으로 계산한 것입니다.",
          "correct": false,
          "explanation_md": "다른 질문에 답합니다. 그래서 정확도만 보고 배포하면 confidence 임곗값 판단이 흔들릴 수 있습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "정확도(accuracy)와 calibration의 차이로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "calibration",
      "concept_tags": [
        "math.calibration"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "지표가 답해 주는 범위를 넘겨 읽지 않는 것이 이 절의 핵심입니다. 의료·자율주행처럼 confidence로 다음 행동을 정하는 시스템에서는 특히 그렇습니다.",
      "hint_md": "ECE가 무엇을 대상으로 계산된 값인지 — 개별 예측인지 집계인지 — 부터 짚어 보세요.",
      "id": "quiz-math-information-theory-loss-5-002",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "이 평가 표본과 이 bin 정의에서 집계한 평균 gap이 작다는 것까지입니다.",
          "correct": true,
          "explanation_md": "ECE는 **집계 지표**입니다. 특정 환자 한 명, 작은 하위집단, 배포 후 달라진 데이터에서도 확률이 맞는다는 보증은 아닙니다.",
          "id": "a"
        },
        {
          "body_md": "모든 개별 예측의 확률이 정확하다는 것까지 주장할 수 있습니다.",
          "correct": false,
          "explanation_md": "평균이 작다는 것과 모든 개별 값이 맞는다는 것은 다릅니다. 구간 안에서 서로 반대 방향의 오차가 상쇄됐을 수도 있습니다.",
          "id": "b"
        },
        {
          "body_md": "이 모델의 정확도가 높다는 것까지 주장할 수 있습니다.",
          "correct": false,
          "explanation_md": "calibration과 정확도는 다른 축입니다. 낮은 정확도로도 잘 보정될 수 있습니다.",
          "id": "c"
        },
        {
          "body_md": "배포 환경에서도 같은 confidence가 유지된다는 것까지 주장할 수 있습니다.",
          "correct": false,
          "explanation_md": "배포 후 데이터가 달라지면 보정도 무너질 수 있습니다. 그래서 실무에서 reliability diagram과 하위집단 점검을 함께 봅니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "평가 데이터에서 ECE가 0.011로 매우 낮게 나왔습니다. 이 결과로 주장할 수 있는 범위는 어디까지일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "calibration",
      "concept_tags": [
        "math.calibration"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "대각선 $y=x$가 \"평균 confidence = 구간 정답률\"인 기준선입니다. 어느 쪽으로 벗어났는지가 과신인지 과소 확신인지를 가릅니다.",
      "id": "quiz-math-information-theory-loss-5-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "과신 — 말한 confidence보다 실제 정답률이 낮습니다.",
          "correct": true,
          "explanation_md": "예를 들어 평균 confidence가 0.949인 구간의 실제 정답률이 0.778인 경우입니다. 세로축(실제)이 가로축(주장)보다 낮으므로 점이 대각선 아래에 놓입니다.",
          "id": "a"
        },
        {
          "body_md": "과소 확신 — 말한 confidence보다 실제 정답률이 높습니다.",
          "correct": false,
          "explanation_md": "그 경우는 점이 대각선 **위로** 올라갑니다. 90%라고 말했는데 98개를 맞히는 상황입니다.",
          "id": "b"
        },
        {
          "body_md": "정확도가 낮습니다.",
          "correct": false,
          "explanation_md": "정확도는 reliability diagram이 직접 말해 주지 않습니다. 이 도표가 비교하는 것은 주장한 확률과 그 구간의 실제 빈도입니다.",
          "id": "c"
        },
        {
          "body_md": "bin을 너무 적게 나눴습니다.",
          "correct": false,
          "explanation_md": "두 상태 모두 폭 0.1의 같은 다섯 bin을 씁니다. 차이를 만든 것은 bin 개수가 아니라 모델의 confidence 성향입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "reliability diagram에서 점들이 대각선 **아래로** 처져 있다면 그 모델은 어떤 상태일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "ai-link-loss-family",
      "concept_tags": [
        "math.kl-divergence",
        "math.cross-entropy"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "공통 모양만 보고 $p,q$의 역할과 방향을 지우면 처음 보는 손실을 반대로 구현할 수 있습니다. 그래서 판단은 계산식 확인에서 시작합니다.",
      "id": "quiz-math-information-theory-loss-6-001",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "이 손실이 실제로 확률 분포를 다루는가",
          "correct": true,
          "explanation_md": "MSE·랭킹·거리 기반 contrastive loss는 이 장의 지도 밖입니다. 분포를 다루는지 확인한 뒤에야 기준·비교 분포와 방향을 읽는 단계로 넘어갑니다.",
          "id": "a"
        },
        {
          "body_md": "손실의 이름이 무엇인가",
          "correct": false,
          "explanation_md": "이름만으로는 갈 수 없습니다 — `contrastive`라는 같은 이름 아래에서도 거리 기반은 지도 밖, InfoNCE류는 지도 안입니다. 계산식을 봐야 합니다.",
          "id": "b"
        },
        {
          "body_md": "학습에 쓰는 옵티마이저가 무엇인가",
          "correct": false,
          "explanation_md": "옵티마이저는 손실을 어떻게 최소화할지의 문제이고, 손실이 무엇을 재는지와는 별개입니다.",
          "id": "c"
        },
        {
          "body_md": "calibration 점검이 가능한가",
          "correct": false,
          "explanation_md": "calibration은 지도의 오른쪽 끝, 정답 사건과 평가 모집단이 정의된 경우에만 이어지는 단계입니다. 첫 질문이 아닙니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "지도에서 손실을 판단할 때 **가장 먼저** 묻는 질문은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "ai-link-loss-family",
      "concept_tags": [
        "math.kl-divergence"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "VAE의 잠재공간 정규화, teacher-student 증류, RLHF의 정책 제한은 모두 \"한 분포를 다른 분포에 가깝게 맞춘다\"는 같은 목적을 공유하지만 방향이 다릅니다.",
      "id": "quiz-math-information-theory-loss-6-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "새 정책이 원본 정책에서 지나치게 멀어지지 않도록 붙잡아 두는 것",
          "correct": true,
          "explanation_md": "움직이는 정책 $q$와 기준이 되는 원본 정책 $p$ 사이의 $D_{KL}(q\\|p)$ 형태로 정규화합니다. 보상만 좇다가 원래 능력을 잃는 것을 막는 장치입니다.",
          "id": "a"
        },
        {
          "body_md": "보상 모델의 정확도를 높이는 것",
          "correct": false,
          "explanation_md": "보상 모델은 별도로 학습됩니다. KL penalty는 보상을 좇는 정책 쪽에 거는 제약입니다.",
          "id": "b"
        },
        {
          "body_md": "출력 분포의 엔트로피를 0으로 만드는 것",
          "correct": false,
          "explanation_md": "엔트로피를 0으로 만들면 다양성이 사라집니다. KL penalty의 기준은 엔트로피의 절대값이 아니라 원본 정책과의 거리입니다.",
          "id": "c"
        },
        {
          "body_md": "teacher 모델의 지식을 student로 옮기는 것",
          "correct": false,
          "explanation_md": "그것은 지식 증류이고, 흔히 $D_{KL}(p\\|q)$로 방향이 **반대**입니다. 같은 KL이라도 장면에 따라 인자 순서가 다릅니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "RLHF에서 KL penalty를 두는 목적으로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.information-theory-loss",
      "bound_section": "ai-link-loss-family",
      "concept_tags": [
        "math.calibration"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "손실이 분포를 다룬다는 사실만으로 모든 평가 도구가 따라오지는 않습니다. 각 도구가 요구하는 계약을 확인하는 것이 이 절의 결론입니다.",
      "id": "quiz-math-information-theory-loss-6-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문이 선을 그은 지점입니다. \"이 confidence의 예측이 맞았는가\"라는 **정답 사건과 평가 모집단**을 정의할 수 있을 때만 reliability diagram이나 ECE를 계산합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 생성 정책이나 잠재분포에서는 무엇을 confidence와 correctness로 셀지 별도의 평가 계약을 먼저 세워야 합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "calibration 점검은 확률 분포를 출력하는 모든 모델의 마지막 단계로 자동으로 붙습니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.linear-algebra-numerics": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "matmul-transpose",
      "concept_tags": [
        "math.matmul"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"행과 열이 만나 곱해서 더한다\" — 이 한 문장이 전부입니다. 칸 하나에서 행 하나로, 다시 전체로 넓어져도 규칙은 같습니다.",
      "id": "quiz-math-linear-algebra-numerics-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "$A$의 1행과 $B$의 1열",
          "correct": true,
          "explanation_md": "행렬곱의 각 칸은 왼쪽 행렬의 한 **행**과 오른쪽 행렬의 한 **열**을 짝지어 곱한 뒤 모두 더한 값입니다. 왼쪽의 한 행과 오른쪽의 한 열이 결과 칸에서 만나는 구조입니다.",
          "id": "a"
        },
        {
          "body_md": "$A$의 1행과 $B$의 1행",
          "correct": false,
          "explanation_md": "양쪽 모두 행을 쓰면 안쪽 차원이 맞물리지 않습니다. 오른쪽 행렬에서는 **열**을 가져와야 왼쪽 행의 각 성분과 하나씩 짝지어집니다.",
          "id": "b"
        },
        {
          "body_md": "$A$의 1열과 $B$의 1열",
          "correct": false,
          "explanation_md": "왼쪽 행렬에서 열을 쓰면 '무엇을 얼마나 반영할지'를 담은 한 줄이 아니라 다른 축을 집게 됩니다. 정의는 왼쪽은 행, 오른쪽은 열입니다.",
          "id": "c"
        },
        {
          "body_md": "$A$와 $B$의 같은 자리 칸끼리",
          "correct": false,
          "explanation_md": "같은 자리끼리 곱하는 것은 성분별 곱(요소별 연산)이고 행렬곱이 아닙니다. 행렬곱은 한쪽의 규칙으로 다른 쪽 데이터를 변환하는 연산이라 행과 열이 교차합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "$C = AB$를 계산할 때 결과 $C$의 1행 1열 칸 하나를 만드는 데 쓰이는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "matmul-transpose",
      "concept_tags": [
        "math.matmul",
        "math.transpose"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "shape은 계산이 **가능한지**를 말하고, 축의 의미는 계산이 **맞는지**를 말합니다. 에러가 사라졌다는 것이 정답의 근거가 되지 못합니다.",
      "id": "quiz-math-linear-algebra-numerics-1-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "전치는 값을 바꾸므로 계산 결과가 손상되기 때문입니다.",
          "correct": false,
          "explanation_md": "전치는 값을 보존합니다. $(A^T)_{ij}=A_{ji}$로 자리만 바뀔 뿐이며, 위험은 값이 아니라 **축의 의미**에서 옵니다.",
          "id": "a"
        },
        {
          "body_md": "차원이 맞는다는 사실이 계산의 의미가 맞는다는 뜻은 아니기 때문입니다.",
          "correct": true,
          "explanation_md": "본문이 그대로 짚은 지점입니다. 차원만 맞추면 코드는 돌지만 샘플 축과 특성 축이 뒤바뀐 **조용한 오류**가 생길 수 있습니다. 어텐션이 $K^T$를 쓰는 것도 우연이 아니라 축 설계의 결과입니다.",
          "id": "b"
        },
        {
          "body_md": "전치한 행렬은 다시 전치할 수 없기 때문입니다.",
          "correct": false,
          "explanation_md": "다시 전치할 수 있고 원래대로 돌아옵니다. 문제는 되돌릴 수 있는지가 아니라 그 상태로 계산을 진행해 버리는 것입니다.",
          "id": "c"
        },
        {
          "body_md": "전치하면 행렬곱의 안쪽 차원이 항상 어긋나기 때문입니다.",
          "correct": false,
          "explanation_md": "오히려 전치로 차원이 맞아떨어지는 경우가 많아서 위험합니다. 에러가 사라지니 맞았다고 착각하게 됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "shape 오류가 났을 때 \"일단 전치해서 차원을 맞추자\"는 접근이 위험한 이유로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "matmul-transpose",
      "concept_tags": [
        "math.transpose"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "값이 보존되기 때문에 전치는 안전해 보이지만, 축의 의미가 바뀌므로 그 뒤에 오는 계산의 해석이 달라집니다.",
      "id": "quiz-math-linear-algebra-numerics-1-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "전치는 값을 보존합니다. 학생×과목 표가 과목×학생 표가 될 뿐이고, 각 점수는 그대로 자리만 옮깁니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 전치는 값은 그대로 두고 행·열 축의 **역할**을 바꾸는 연산입니다. 그래서 바뀌는 것은 '무엇을 행으로 읽을 것인가'뿐입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "학생×과목 성적표를 전치하면 표에 들어 있던 점수 값도 함께 바뀝니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "rank-inverse",
      "concept_tags": [
        "math.rank"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "rank는 변환 뒤에 살아 있는 독립 방향의 수입니다. 방향이 사라지면 서로 다른 입력이 겹치고, 겹치는 순간 되돌리기는 불가능해집니다.",
      "hint_md": "이 변환이 어떤 방향의 정보를 버렸는지 보세요.",
      "id": "quiz-math-linear-algebra-numerics-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "두 점이 원래 같은 점이었다는 것",
          "correct": false,
          "explanation_md": "$z$가 $1.5$만큼 달라 명백히 다른 입력입니다. 요점은 서로 **다른** 입력이 같은 출력이 되어 버린다는 사실입니다.",
          "id": "a"
        },
        {
          "body_md": "깊이 방향이 사라져 출력만으로는 원래 입력을 복원할 수 없다는 것",
          "correct": true,
          "explanation_md": "$(x,y,z)\\mapsto(x,y)$ 투영은 $z$를 버립니다. 입력은 3차원인데 살아남은 독립 방향은 2개뿐이라, $S$만 보고는 $A$인지 $B$인지 결정할 수 없습니다.",
          "id": "b"
        },
        {
          "body_md": "이 변환의 rank가 3이라는 것",
          "correct": false,
          "explanation_md": "출력이 차지하는 독립 방향이 가로·세로 2개이므로 rank는 2입니다. rank가 3이었다면 세 방향이 모두 살아남아 겹침이 생기지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "그림자의 좌표 계산에 반올림 오차가 있었다는 것",
          "correct": false,
          "explanation_md": "오차 문제가 아니라 정확히 계산해도 같은 결과가 나옵니다. 변환 자체가 한 방향을 통째로 버리기 때문입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "3차원의 두 점 $A=(1,1,3)$과 $B=(1,1,1.5)$를 $(x,y,z) \\mapsto (x,y)$ 변환에 넣으면 둘 다 $(1,1)$이 됩니다. 이 상황이 말해 주는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "rank-inverse",
      "concept_tags": [
        "math.rank",
        "math.inverse"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "역행렬의 존재는 '되돌릴 수 있는가'의 다른 표현이고, 되돌릴 수 있으려면 정보가 겹치지 않아야 합니다. rank가 그 조건을 숫자로 말해 줍니다.",
      "id": "quiz-math-linear-algebra-numerics-2-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "rank가 $n$일 때, 즉 서로 다른 입력이 서로 다른 출력으로 남을 때",
          "correct": true,
          "explanation_md": "되돌리는 기계가 존재하려면 출력만 보고 입력을 특정할 수 있어야 합니다. 그러려면 눌린 방향이 없어야 하고, 그것이 rank가 $n$으로 꽉 찬 상태입니다.",
          "id": "a"
        },
        {
          "body_md": "rank가 1 이상이기만 하면 됩니다.",
          "correct": false,
          "explanation_md": "본문의 $B=\\begin{pmatrix}1&2\\\\2&4\\end{pmatrix}$가 반례입니다. rank가 1이지만 2차원 입력을 1차원으로 눌러 $p_1=(1,0)$과 $p_2=(0,0.5)$가 같은 출력이 되므로 역행렬이 없습니다.",
          "id": "b"
        },
        {
          "body_md": "행렬의 모든 성분이 0이 아니면 됩니다.",
          "correct": false,
          "explanation_md": "$B$는 성분이 모두 0이 아니지만 역행렬이 없습니다. 조건은 성분의 값이 아니라 **행(또는 열)들이 서로 독립인가**입니다 — $B$는 둘째 행이 첫째 행의 2배입니다.",
          "id": "c"
        },
        {
          "body_md": "직사각형이어도 full rank이면 역행렬을 갖습니다.",
          "correct": false,
          "explanation_md": "본문이 범위를 못 박은 지점입니다. rank가 꽉 찬 것과 보통의 역행렬이 있는 것이 같은 말이 되는 것은 **정방행렬에서만**이고, 직사각형은 full rank여도 이런 역행렬을 갖지 않습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "$n \\times n$ 정방행렬이 (양쪽에서 곱해 $I$가 되는) 보통의 역행렬을 가질 조건으로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "rank-inverse",
      "concept_tags": [
        "math.rank"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "rank는 좋고 나쁨의 라벨이 아니라 '독립 방향이 몇 개 살아 있는가'라는 사실입니다. 그 사실을 어디에 쓸지는 목적이 정합니다.",
      "id": "quiz-math-linear-algebra-numerics-2-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문의 AI 연결 문단이 반례를 듭니다 — LoRA는 **일부러** 낮은 rank를 써서 모델을 가볍게 만듭니다. 낮은 rank는 정보 손실이기도 하지만 동시에 절약의 수단이기도 합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. rank가 낮으면 되돌릴 수 없다는 손실이 있지만, 그 손실을 감수하고 표현을 가볍게 만드는 선택이 실제로 쓰입니다. 진단 도구이자 설계 수단인 셈입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "AI에서 낮은 rank는 언제나 피해야 할 결함입니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "broadcasting",
      "concept_tags": [
        "math.broadcasting"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "broadcasting의 핵심은 '복사한 것처럼 계산하되 실제로 복사하지는 않는다'입니다. 그래서 큰 배열에 작은 배열을 더해도 메모리가 배로 늘지 않습니다.",
      "id": "quiz-math-linear-algebra-numerics-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "메모리에 실제로 복사된 사본입니다.",
          "correct": false,
          "explanation_md": "점선인 이유가 바로 그것이 아니기 때문입니다. broadcasting은 실제 복사 명령이 아니라 **어느 값을 반복해서 읽을지 정하는 가상 확장 규칙**입니다.",
          "id": "a"
        },
        {
          "body_md": "같은 한 줄을 여러 행에서 반복해 읽는다는 표시입니다.",
          "correct": true,
          "explanation_md": "$v$의 값 하나가 여러 행의 같은 열에 반복해서 쓰입니다. 도장 하나가 각 행의 같은 자리에 찍히는 것과 같고, 메모리에는 원본 한 줄만 있습니다.",
          "id": "b"
        },
        {
          "body_md": "계산에서 무시되는 자리입니다.",
          "correct": false,
          "explanation_md": "무시되기는커녕 실제 결과에 그대로 반영됩니다. $1+10=11$, $4+10=14$처럼 같은 $v$ 성분이 두 행에 모두 더해집니다.",
          "id": "c"
        },
        {
          "body_md": "shape이 맞지 않아 에러가 날 자리입니다.",
          "correct": false,
          "explanation_md": "끝 축이 $3=3$으로 맞아 통과한 상태입니다. 에러는 끝 축이 서로 다르고 어느 쪽도 1이 아닐 때 납니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "$2 \\times 3$ 행렬 $X$에 길이 3짜리 벡터 $v$를 더하면, $v$ 한 줄이 $X$의 두 행 모두에 더해집니다. 이때 numpy가 실제로 하는 일은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "broadcasting",
      "concept_tags": [
        "math.broadcasting",
        "math.shape"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "규칙 하나만 기억하면 됩니다 — 끝 축부터, 같거나 1이면 통과. 이 규칙이 $XW+b$의 편향 더하기와 특성별 평균 빼기를 모두 설명합니다.",
      "id": "quiz-math-linear-algebra-numerics-3-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "앞쪽 축부터 비교해 모두 같아야 합니다.",
          "correct": false,
          "explanation_md": "비교는 **끝(오른쪽) 축부터** 시작합니다. 그리고 모두 같을 필요도 없어서, 한쪽이 1이거나 축이 아예 없으면 상대에 맞춰 늘어납니다.",
          "id": "a"
        },
        {
          "body_md": "끝 축부터 비교해 각 자리가 같거나 한쪽이 1이면 통과합니다.",
          "correct": true,
          "explanation_md": "규칙은 이 하나뿐입니다. $(100,3)$과 $(3,)$은 끝자리가 $3=3$이라 통과하고, $(2,3)$과 $(4,)$는 끝자리가 $3 \\ne 4$라 그 자리에서 바로 막힙니다.",
          "id": "b"
        },
        {
          "body_md": "두 배열의 원소 총 개수가 같으면 통과합니다.",
          "correct": false,
          "explanation_md": "총 개수는 reshape의 조건이지 broadcasting의 조건이 아닙니다. broadcasting은 축을 자리별로 맞춰 보는 규칙입니다.",
          "id": "c"
        },
        {
          "body_md": "축의 개수가 같으면 언제나 통과합니다.",
          "correct": false,
          "explanation_md": "축 개수가 같아도 자리마다 값이 어긋나면 막힙니다. 반대로 축 개수가 달라도 앞쪽 축이 없는 쪽이 늘어나 통과할 수 있습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "broadcasting이 가능한지 판단하는 규칙으로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "broadcasting",
      "concept_tags": [
        "math.broadcasting"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "그래서 이 규칙은 수학책이 아니라 라이브러리 문서에서 배웁니다. 수학의 정의와 코드의 문법을 구분해 두어야 '왜 되지?'와 '왜 안 되지?'를 같은 기준으로 설명할 수 있습니다.",
      "id": "quiz-math-linear-algebra-numerics-3-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "고전적인 정의에서 행렬과 벡터의 덧셈은 **모양이 완전히 같을 때만** 정의됩니다. 수학적으로 $2\\times3$과 길이 3짜리 벡터의 덧셈은 정의되지 않은 연산입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. broadcasting은 numpy 같은 배열 언어가 손수 도입한 **코드 편의 문법**입니다. 수학에서 하려면 사람이 $v$를 두 번 쌓아 $2\\times3$ 행렬을 명시적으로 만든 뒤에 더해야 합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "수학 교과서의 선형대수에도 broadcasting 규칙이 있어서, $2\\times3$ 행렬과 길이 3짜리 벡터의 덧셈이 정의됩니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "floating-point-stability",
      "concept_tags": [
        "math.floating-point"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "눈금 간격은 수가 커질수록 넓어집니다. 그래서 큰 수 옆의 작은 수는 조용히 사라지고, 이것이 합계를 누적하는 코드에서 오차가 쌓이는 방식입니다.",
      "id": "quiz-math-linear-algebra-numerics-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "덧셈이 큰 수에서 더 부정확하게 구현돼 있기 때문입니다.",
          "correct": false,
          "explanation_md": "덧셈 자체는 같습니다. 문제는 연산이 아니라 **결과를 담을 눈금**이 그 크기 대역에서 촘촘하지 않다는 데 있습니다.",
          "id": "a"
        },
        {
          "body_md": "표현 가능한 값의 눈금 간격이 수가 커질수록 넓어지기 때문입니다.",
          "correct": true,
          "explanation_md": "$10^{16}$ 부근에서는 이웃한 float64 값의 간격이 2입니다. 그래서 정확한 결과 $10^{16}+1$이 두 저장 후보의 한가운데에 놓이고, 반올림 규칙에 따라 한쪽으로 흡수됩니다.",
          "id": "b"
        },
        {
          "body_md": "모든 float 값이 근사값이라 정확한 저장은 애초에 불가능하기 때문입니다.",
          "correct": false,
          "explanation_md": "\"모든 float가 근사\"는 지나칩니다. 작은 정수와 $0.5$처럼 이진법으로 유한하게 적히는 값은 정확히 표현됩니다. 반올림되는 것은 눈금 사이의 값과 일부 연산 결과입니다.",
          "id": "c"
        },
        {
          "body_md": "$10^{16}$이 float64가 담을 수 있는 최대값을 넘기 때문입니다.",
          "correct": false,
          "explanation_md": "$10^{16}$은 float64 범위 안에 충분히 들어갑니다. 넘치는(overflow) 문제가 아니라 그 대역의 **해상도**가 1을 구분하지 못하는 문제입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "`3 + 1`은 정확히 4가 되는데 $10^{16}+1$은 다시 $10^{16}$으로 저장됩니다. 이 차이를 만드는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "floating-point-stability",
      "concept_tags": [
        "math.floating-point"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "수학의 등호 $=$는 무한히 정밀한 세계의 약속이고, 코드의 `==`는 유한한 칸에 담긴 근사값 두 개를 비교합니다. 이 둘을 같은 것으로 믿으면 안 됩니다.",
      "id": "quiz-math-linear-algebra-numerics-4-002",
      "item_type": "code_reading",
      "options": [
        {
          "body_md": "`np.isclose`가 더 빠르기 때문입니다.",
          "correct": false,
          "explanation_md": "속도의 문제가 아닙니다. 오히려 허용 오차를 계산하는 만큼 일이 더 많습니다. 이유는 정확성 쪽에 있습니다.",
          "id": "a"
        },
        {
          "body_md": "양쪽의 반올림 오차가 서로 달라 수학적으로 참인 등식도 `==`에서 거짓이 될 수 있기 때문입니다.",
          "correct": true,
          "explanation_md": "`0.1 + 0.2 == 0.3`이 `False`인 이유가 정확히 이것입니다. 왼쪽과 오른쪽이 각각 다르게 반올림돼 마지막 자리에서 어긋납니다. 그래서 \"같은가\" 대신 \"충분히 가까운가\"를 묻습니다.",
          "id": "b"
        },
        {
          "body_md": "`==`는 정수에만 쓸 수 있기 때문입니다.",
          "correct": false,
          "explanation_md": "문법적으로는 실수에도 쓸 수 있고 에러도 나지 않습니다. 그래서 더 위험합니다 — 조용히 `False`를 돌려줍니다.",
          "id": "c"
        },
        {
          "body_md": "`np.isclose`가 값을 정확한 실수로 바꿔 주기 때문입니다.",
          "correct": false,
          "explanation_md": "값을 바꾸지 않습니다. 저장된 근사값은 그대로 두고 **비교 기준**만 '충분히 가까운가'로 바꿉니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "실수 두 값이 같은지 확인할 때 `==` 대신 `np.isclose`를 쓰라고 하는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "floating-point-stability",
      "concept_tags": [
        "math.floating-point"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "작은 오차가 문제가 되는 이유는 크기가 아니라 증폭입니다. 다음 절의 condition number가 그 증폭 폭을 숫자로 말해 줍니다.",
      "id": "quiz-math-linear-algebra-numerics-4-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문의 AI 연결이 반대를 말합니다. softmax·cross-entropy·attention은 지수·로그 계산을 포함해 오버플로에 취약하고, 혼합 정밀도(fp16) 학습에서는 underflow가 나타납니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 그래서 좋은 코드란 같은 식이라도 **오차가 폭발하지 않도록 계산 순서를 설계한** 코드입니다. `nan`의 원인을 추적하려면 이 오차의 정체를 알아야 합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "부동소수점 오차는 아주 작으므로, 딥러닝처럼 값이 큰 계산에서는 신경 쓰지 않아도 됩니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "condition-number",
      "concept_tags": [
        "math.condition-number"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "입력의 작은 상대오차가 해에서 얼마나 커질 수 있는지, 그 상한을 주는 숫자가 condition number입니다. 크다는 것은 계산이 틀렸다는 뜻이 아니라 문제가 민감하다는 뜻입니다.",
      "id": "quiz-math-linear-algebra-numerics-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "두 직선이 서로 거의 평행할 때",
          "correct": true,
          "explanation_md": "두 직선이 크게 벌어져 있으면 조금 흔들어도 교점은 조금만 움직입니다. 거의 평행하면 작은 흔들림에도 교점이 직선을 따라 멀리 미끄러집니다.",
          "id": "a"
        },
        {
          "body_md": "두 직선이 서로 수직일 때",
          "correct": false,
          "explanation_md": "수직에 가까울수록 오히려 안정적입니다. 교점이 뚜렷하게 결정되므로 입력이 조금 흔들려도 답이 크게 움직이지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "계수에 반올림 오차가 있을 때",
          "correct": false,
          "explanation_md": "반올림 오차는 흔들림을 **만드는** 원인이고, 이 문항이 묻는 것은 같은 흔들림이 왜 크게 증폭되는가입니다. 증폭 폭은 문제 자체의 성질이 정합니다.",
          "id": "c"
        },
        {
          "body_md": "사용한 알고리즘이 나쁠 때",
          "correct": false,
          "explanation_md": "condition number는 알고리즘이 아니라 **문제 자체의 민감도**를 말합니다. 그래서 알고리즘 문제와 입력 문제를 구분하는 기준이 됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "어떤 연립방정식에서 한 식의 우변만 $2.0001$에서 $2.0002$로 바꿨을 뿐인데 해가 $(1,1)$에서 $(0,2)$로 크게 이동했습니다. 이런 일이 생기는 상황은 언제일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "condition-number",
      "concept_tags": [
        "math.condition-number"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "$\\kappa = \\sigma_{\\max}/\\sigma_{\\min}$는 \"어떤 방향은 크게 확대되는데 어떤 방향은 거의 뭉개진다\"는 상태를 하나의 숫자로 요약합니다.",
      "id": "quiz-math-linear-algebra-numerics-5-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "원에 가깝게 둥근 모양",
          "correct": false,
          "explanation_md": "둥글다는 것은 모든 방향을 비슷한 배율로 늘렸다는 뜻이라 $\\kappa$가 1에 가깝습니다. $\\sigma_{\\max}$와 $\\sigma_{\\min}$이 비슷한 변환이 이쪽입니다.",
          "id": "a"
        },
        {
          "body_md": "한쪽으로 길쭉한 모양",
          "correct": true,
          "explanation_md": "$\\kappa$는 가장 크게 늘리는 배율 $\\sigma_{\\max}$와 가장 세게 누르는 배율 $\\sigma_{\\min}$의 격차입니다. 격차가 크면 타원이 길쭉해지고, 눌린 방향의 정보를 되살리려는 순간 그 방향의 티끌만 한 오차까지 함께 뻥튀기됩니다.",
          "id": "b"
        },
        {
          "body_md": "원점에서 멀리 떨어진 모양",
          "correct": false,
          "explanation_md": "위치가 아니라 **형태**의 문제입니다. $\\kappa$는 타원이 어디 있는지가 아니라 두 반축 길이의 비를 봅니다.",
          "id": "c"
        },
        {
          "body_md": "면적이 큰 모양",
          "correct": false,
          "explanation_md": "전체적으로 크게 늘리는 변환이어도 모든 방향을 고르게 늘리면 $\\kappa$는 작습니다. 중요한 것은 크기가 아니라 방향 간 **격차**입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "행렬 $A$를 곱하면 모든 방향의 단위 입력이 이루는 원이 타원으로 바뀝니다. $\\kappa(A)$가 크다는 것은 이 타원이 어떤 모양이라는 뜻일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "condition-number",
      "concept_tags": [
        "math.condition-number"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "condition number가 크다고 무조건 같은 처방을 쓰지 않습니다. 축척 문제면 스케일링·normalization, 문제 자체가 민감하면 regularization입니다.",
      "id": "quiz-math-linear-algebra-numerics-5-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "앞의 둘은 입력 축척을 맞추고, regularization은 문제 자체를 바꾸기 때문입니다.",
          "correct": true,
          "explanation_md": "본문이 두 처방을 나눈 그대로입니다. 축척이 어긋나 민감해진 것인지, 문제 자체가 민감한 것인지에 따라 손대야 할 곳이 다릅니다.",
          "id": "a"
        },
        {
          "body_md": "앞의 둘은 학습 중에, regularization은 학습 전에 적용하기 때문입니다.",
          "correct": false,
          "explanation_md": "적용 시점으로 나눈 구분이 아닙니다. 이 절의 기준은 **무엇을 바꾸는가** — 입력의 축척인가, 문제의 정의인가입니다.",
          "id": "b"
        },
        {
          "body_md": "앞의 둘만 condition number를 낮추고 regularization은 높이기 때문입니다.",
          "correct": false,
          "explanation_md": "regularization도 불안정성을 줄이는 쪽으로 작용합니다. 차이는 방향이 아니라 손대는 대상입니다.",
          "id": "c"
        },
        {
          "body_md": "앞의 둘은 수학적 처방이고 regularization은 코드상의 요령이기 때문입니다.",
          "correct": false,
          "explanation_md": "둘 다 수학적 근거를 가진 처방입니다. 이 절은 어느 쪽이 더 '진짜'인지를 가르지 않고, 어떤 원인에 어떤 처방이 맞는지를 가릅니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "이 절이 특성 스케일링·normalization과 regularization을 **다른 처방**이라고 구분하는 근거는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "ai-tensor-gpu",
      "concept_tags": [
        "math.matmul",
        "math.gpu"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "물감총 비유는 성능비가 아니라 구조의 비유입니다 — 총구는 실행 유닛, 픽셀 묶음은 행렬곱 타일입니다. 한 발에 전체 계산이 끝나는 마법은 없습니다.",
      "id": "quiz-math-linear-algebra-numerics-6-001",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "결과 행렬의 여러 칸이 서로 다른 행·열 쌍에서 시작해 많은 부분을 병렬로 나눌 수 있기 때문입니다.",
          "correct": true,
          "explanation_md": "칸마다 쓰는 행·열이 달라 서로를 기다리지 않습니다. GPU는 큰 동일 연산을 더 많은 실행 유닛에 나눠 높은 처리량을 내도록 설계돼 있어 이 구조와 맞물립니다.",
          "id": "a"
        },
        {
          "body_md": "GPU는 순차 계산을 하지 않기 때문입니다.",
          "correct": false,
          "explanation_md": "각 칸 안에는 곱한 값을 더하는 reduction이 있고, 실제 실행은 타일·메모리 이동·동기화를 거칩니다. 순차 부분이 사라지는 것이 아닙니다.",
          "id": "b"
        },
        {
          "body_md": "CPU는 완전히 순차라서 행렬곱을 한 칸씩만 계산하기 때문입니다.",
          "correct": false,
          "explanation_md": "본문이 명시적으로 부정한 오해입니다. CPU도 멀티코어와 SIMD로 여러 픽셀(칸)을 병렬 처리합니다. GPU의 장점은 병렬 **폭**이 넓다는 데 있습니다.",
          "id": "c"
        },
        {
          "body_md": "GPU가 언제나 CPU보다 빠르기 때문입니다.",
          "correct": false,
          "explanation_md": "작업이 작거나 데이터 이동이 크면 GPU가 항상 빠르지도 않습니다. 이점은 '충분히 큰 동일 연산'이라는 조건 아래에서 나옵니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "행렬곱이 GPU에 잘 맞는 이유로 이 절이 드는 근거는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "ai-tensor-gpu",
      "concept_tags": [
        "math.matmul",
        "math.broadcasting"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "$Y = XW + b$ 한 줄 안에 이 장의 조각이 모두 들어 있습니다 — 배치로 쌓아 곱하고($XW$), 편향은 broadcasting으로 얹고, rank로 가볍게 만들고, 수치 안정성으로 지켜 냅니다.",
      "id": "quiz-math-linear-algebra-numerics-6-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "배치의 여러 샘플을 한 번에 변환합니다.",
          "correct": false,
          "explanation_md": "그것은 행렬곱 $XW$의 몫입니다. 입력을 행으로 쌓아 곱하면 수백 개의 샘플이 동시에 다음 표현으로 바뀝니다.",
          "id": "a"
        },
        {
          "body_md": "하나뿐인 편향 $b$를 배치의 모든 행에 얹어 줍니다.",
          "correct": true,
          "explanation_md": "$b$는 출력 차원 길이의 한 줄이고, 이것이 배치의 각 행에 반복해 더해집니다. 이 장에서 배운 '작은 배열을 큰 배열의 축에 맞춰 반복해 읽는' 규칙이 그대로 쓰이는 자리입니다.",
          "id": "b"
        },
        {
          "body_md": "출력 $Y$의 수치 안정성을 지켜 줍니다.",
          "correct": false,
          "explanation_md": "안정성은 계산 순서 설계와 정밀도 선택이 담당합니다. broadcasting은 모양을 맞춰 주는 규칙이지 오차를 다루지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "가중치 $W$의 rank를 낮춰 계산을 가볍게 합니다.",
          "correct": false,
          "explanation_md": "rank를 낮추는 것은 LoRA 같은 별개의 설계 선택입니다. broadcasting은 rank에 관여하지 않습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "신경망 한 층의 계산 $Y = XW + b$에서 **broadcasting**이 하는 일은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.linear-algebra-numerics",
      "bound_section": "ai-tensor-gpu",
      "concept_tags": [
        "math.matmul"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "모델 크기가 곧 행렬의 크기이고, 추론 한 번이 곧 그 행렬들과의 곱셈 연쇄입니다. \"딥러닝은 행렬곱 기계\"라는 말이 비유가 아닌 이유입니다.",
      "id": "quiz-math-linear-algebra-numerics-6-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "맞습니다. 수천 × 수천짜리 행렬 하나에 수백만~수천만 개의 숫자가 들어가고, 그런 행렬이 층마다 여러 개씩 수십 개 층에 쌓입니다. 문장 하나를 처리한다는 것은 그 행렬들과의 곱셈을 끝까지 통과시킨다는 뜻입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "이 절이 규모의 감각을 잡기 위해 든 설명이 정확히 그것입니다. 파라미터 수는 곧 가중치 행렬의 칸 수이고, 그래서 딥러닝의 계산량이 행렬곱의 양으로 환산됩니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "\"파라미터 70억 개\"라고 할 때 그 파라미터는 대부분 가중치 행렬의 칸을 채운 숫자입니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.optimization": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "gradient-descent",
      "concept_tags": [
        "math.gradient-descent"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"어떤 파라미터 값을 골라야 손실이 작아질까\"가 학습의 질문입니다. 위치를 옮겨 높이를 낮추는 일이 곧 그 질문에 답하는 과정입니다.",
      "id": "quiz-math-optimization-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "파라미터는 가로축 위의 위치, 손실은 그 위치에서 곡선의 높이",
          "correct": true,
          "explanation_md": "가로축의 $w$가 위치이고, 세로축의 $L$이 그 위치에서의 높이입니다. 학습은 이 점을 낮은 쪽으로 옮기는 일입니다.",
          "id": "a"
        },
        {
          "body_md": "파라미터는 곡선의 높이, 손실은 가로축 위의 위치",
          "correct": false,
          "explanation_md": "뒤집혔습니다. 바꿀 수 있는 것이 파라미터이고, 그 결과로 정해지는 것이 손실입니다. 손실을 직접 옮길 수는 없습니다.",
          "id": "b"
        },
        {
          "body_md": "둘 다 세로축 위의 값이고 부호만 다릅니다.",
          "correct": false,
          "explanation_md": "두 값은 서로 다른 축에 있습니다. 파라미터가 바뀌면 예측이 바뀌고, 예측이 바뀌면 손실이 바뀌는 인과 순서가 두 축의 관계입니다.",
          "id": "c"
        },
        {
          "body_md": "파라미터는 곡선의 기울기, 손실은 곡선의 높이",
          "correct": false,
          "explanation_md": "기울기는 gradient이지 파라미터가 아닙니다. 파라미터는 지금 서 있는 위치이고, 기울기는 그 위치에서 어느 쪽이 오르막인지를 말합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "손실 곡선 $L(w) = w^2$ 위에서 **파라미터**와 **손실**은 각각 무엇에 해당할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "gradient-descent",
      "concept_tags": [
        "math.gradient-descent",
        "math.gradient"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "산에서 발밑의 가장 가파른 오르막을 느낀 뒤 그 정반대로 내려가는 것과 같습니다. 높이는 손실, 내 위치는 파라미터, 발밑 경사는 gradient, 한 걸음은 갱신입니다.",
      "id": "quiz-math-optimization-1-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "gradient가 내려가는 방향을 가리키므로 부호를 맞추기 위해서입니다.",
          "correct": false,
          "explanation_md": "gradient는 **올라가는** 방향입니다. 본문이 특별히 강조한 지점이고, 그래서 빼기가 필요합니다.",
          "id": "a"
        },
        {
          "body_md": "gradient가 올라가는 방향이므로 그 반대로 이동하기 위해서입니다.",
          "correct": true,
          "explanation_md": "$L(w)=w^2$에서 $w=5$일 때 기울기는 $10$으로 양수이고, 이는 $w$를 키우면 손실이 커진다는 뜻입니다. 손실을 낮추려면 반대로 줄여야 하므로 빼기가 붙습니다.",
          "id": "b"
        },
        {
          "body_md": "학습률 $\\eta$가 음수이기 때문입니다.",
          "correct": false,
          "explanation_md": "학습률은 양수인 보폭입니다. 방향을 뒤집는 일은 학습률이 아니라 빼기 기호가 담당합니다.",
          "id": "c"
        },
        {
          "body_md": "손실이 항상 음수이기 때문입니다.",
          "correct": false,
          "explanation_md": "손실은 보통 0 이상입니다. 그리고 부호가 결정하는 것은 손실의 값이 아니라 이동 **방향**입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "경사하강법 식 $w_{\\text{new}} = w_{\\text{old}} - \\eta \\nabla L(w)$에 **빼기 기호**가 붙는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "gradient-descent",
      "concept_tags": [
        "math.learning-rate"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "보폭이 너무 크면 지나치고, 너무 작으면 한없이 느립니다. 학습률이 딥러닝에서 가장 먼저 조정하는 값이 되는 이유입니다.",
      "id": "quiz-math-optimization-1-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "최저점을 지나쳐 오히려 멀어질 수 있습니다.",
          "correct": true,
          "explanation_md": "보폭이 크면 골짜기를 건너뛰어 반대편 더 높은 곳에 착지합니다. 이것이 반복되면 값이 점점 커지는 발산이 됩니다.",
          "id": "a"
        },
        {
          "body_md": "항상 더 빨리 최저점에 도착합니다.",
          "correct": false,
          "explanation_md": "적당한 범위에서는 빨라지지만, 넘어서면 진동하거나 발산합니다. 그래서 학습률은 크기만 키운다고 좋아지는 값이 아닙니다.",
          "id": "b"
        },
        {
          "body_md": "gradient의 방향이 반대로 바뀝니다.",
          "correct": false,
          "explanation_md": "방향은 gradient가 정하고 학습률은 **보폭**만 정합니다. 학습률은 얼마나 갈지에만 관여합니다.",
          "id": "c"
        },
        {
          "body_md": "손실 함수의 모양이 바뀝니다.",
          "correct": false,
          "explanation_md": "손실 지형은 그대로입니다. 바뀌는 것은 그 위를 걷는 걸음의 크기뿐입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "같은 시작점에서 학습률만 0.1 / 0.3 / 1.1로 바꾸면 경로가 갈립니다. 학습률이 너무 클 때 생기는 일은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "sgd-and-mini-batch",
      "concept_tags": [
        "math.sgd",
        "math.mini-batch"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "\"정확한 한 걸음\"보다 \"조금 부정확해도 훨씬 싼 여러 걸음\"이 실용적입니다. 딥러닝 학습은 한두 걸음이 아니라 수만 걸음이 필요하기 때문입니다.",
      "id": "quiz-math-optimization-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "매번 조금씩 흔들리지만 평균적으로는 옳은 방향을 가리킵니다.",
          "correct": true,
          "explanation_md": "무작위로 뽑은 표본의 평균이므로 한 번의 값은 정확한 gradient와 다를 수 있지만, 방향의 기대값은 전체 평균 gradient와 같습니다. 그래서 흔들리면서도 내려갑니다.",
          "id": "a"
        },
        {
          "body_md": "전체 데이터로 구한 gradient와 항상 같습니다.",
          "correct": false,
          "explanation_md": "같다면 굳이 트레이드오프를 말할 이유가 없습니다. 일부만 보므로 매 걸음의 값은 어긋나고, 그 흔들림이 mini-batch의 대가입니다.",
          "id": "b"
        },
        {
          "body_md": "항상 전체 gradient보다 작습니다.",
          "correct": false,
          "explanation_md": "크기가 체계적으로 작아지는 것이 아니라 **무작위로 흩어집니다**. 어떤 배치에서는 크고 어떤 배치에서는 작습니다.",
          "id": "c"
        },
        {
          "body_md": "배치 크기와 무관하게 흔들림의 정도가 같습니다.",
          "correct": false,
          "explanation_md": "표본이 적을수록 어림이 거칠어집니다. 배치 크기는 흔들림과 계산량 사이의 다이얼입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "mini-batch로 어림한 gradient의 성질로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "sgd-and-mini-batch",
      "concept_tags": [
        "math.mini-batch"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "이 숫자를 성능 주장으로 확대하지 않는 것이 이 절의 태도입니다. 표본 수는 계산으로 알 수 있지만 처리량과 벽시계 시간은 하드웨어에서 재야 합니다.",
      "hint_md": "이 숫자가 세는 것이 '표본 수'인지 '시간'인지 구분해 보세요.",
      "id": "quiz-math-optimization-2-002",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "한 갱신이 읽는 표본 수가 그만큼 다르다는 뜻입니다.",
          "correct": true,
          "explanation_md": "이 비율은 표본 수의 비일 뿐입니다. 본문이 못 박은 대로 이것을 실제 갱신 빈도나 벽시계 속도로 바꿔 읽으면 안 됩니다.",
          "id": "a"
        },
        {
          "body_md": "mini-batch가 그만큼 빠르다는 뜻입니다.",
          "correct": false,
          "explanation_md": "GPU의 배치 병렬성, 메모리 이동, 커널 호출 같은 고정 오버헤드 때문에 속도는 이 비율대로 움직이지 않습니다. `examples/sec`, `steps/sec`를 실측해야 합니다.",
          "id": "b"
        },
        {
          "body_md": "mini-batch의 gradient가 그만큼 부정확하다는 뜻입니다.",
          "correct": false,
          "explanation_md": "정확도의 비가 아닙니다. 흔들림은 표본 수에 따라 달라지지만 이 숫자가 오차 배율을 말해 주지는 않습니다.",
          "id": "c"
        },
        {
          "body_md": "메모리 사용량이 그만큼 줄어든다는 뜻입니다.",
          "correct": false,
          "explanation_md": "메모리도 함께 실측해야 하는 항목입니다. 표본 수의 비가 곧 메모리 비는 아닙니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "전체 배치는 한 번 갱신하는 데 1,000,000개를 읽고, 미니배치는 128개를 읽습니다. 이 1,000,000 대 128이라는 비율을 옳게 읽은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.optimization",
      "bound_section": "sgd-and-mini-batch",
      "concept_tags": [
        "math.mini-batch"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"batch size 128로 10 epoch 학습했다\" 같은 실무 문장이 이 선택 위에 서 있습니다.",
      "id": "quiz-math-optimization-2-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "전자는 full-batch의 이야기이고, mini-batch SGD가 바로 그 제약을 벗어나는 방법입니다. 갱신 횟수를 줄이는 것이 아니라 **한 갱신을 싸게 만들어 더 많이** 하는 쪽으로 갑니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 100만 장을 한 번 훑고 겨우 한 걸음 움직인다면 수만 걸음이 필요한 학습은 성립하지 않습니다. 그래서 작은 묶음으로 어림해 같은 예산 안에서 더 많은 갱신을 만듭니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "전체 훈련 데이터를 모두 통과시켜야 파라미터를 한 번 갱신할 수 있으므로, 대규모 학습에서는 갱신 횟수를 줄이는 것이 정석입니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "momentum-and-adam",
      "concept_tags": [
        "math.momentum"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "학습률 하나만 조절해서는 풀기 어렵습니다 — 크게 하면 좌우 튐이 심해지고 작게 하면 너무 느립니다. 그래서 같은 gradient를 더 똑똑하게 쓰는 방법이 필요합니다.",
      "id": "quiz-math-optimization-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "가장 가파른 방향이 계곡 바닥 쪽이 아니라 옆벽 쪽이기 때문입니다.",
          "correct": true,
          "explanation_md": "$L(x,y)=x^2+25y^2$의 gradient는 $(2x, 50y)$로 $y$ 방향이 훨씬 큽니다. 현재 위치의 가장 가파른 방향만 보면 매번 옆벽으로 튀고, 정작 바닥을 따라 나아가는 성분은 작습니다.",
          "id": "a"
        },
        {
          "body_md": "학습률이 매 걸음 무작위로 바뀌기 때문입니다.",
          "correct": false,
          "explanation_md": "학습률은 고정입니다. 지그재그는 학습률의 변동이 아니라 지형의 비대칭에서 나옵니다.",
          "id": "b"
        },
        {
          "body_md": "gradient가 매번 반대 부호로 계산되는 버그 때문입니다.",
          "correct": false,
          "explanation_md": "버그가 아니라 정상 계산의 결과입니다. 옆벽을 넘어가면 그쪽 성분의 부호가 실제로 바뀝니다.",
          "id": "c"
        },
        {
          "body_md": "손실 지형이 둥근 그릇 모양이기 때문입니다.",
          "correct": false,
          "explanation_md": "둥근 그릇이면 오히려 지그재그가 생기지 않습니다. 문제는 지형이 한쪽으로 훨씬 가파른 **좁고 긴 계곡**이라는 데 있습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "좁고 긴 계곡에서 순수 경사하강법이 지그재그를 그리는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "momentum-and-adam",
      "concept_tags": [
        "math.momentum"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "물리의 관성과 대응이 정확합니다 — 속도는 optimizer가 들고 있는 $v_t$, 매 순간의 경사는 gradient, 번갈아 받는 힘은 부호가 바뀌는 성분입니다.",
      "id": "quiz-math-optimization-3-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "방향이 자주 바뀌는 성분은 서로 상쇄되고, 계속 같은 방향인 성분은 누적되기 때문입니다.",
          "correct": true,
          "explanation_md": "이전 속도에 이번 gradient를 더하므로, 좌우로 번갈아 튀는 성분은 부호가 엇갈려 줄고 계곡 바닥을 향하는 성분은 매번 같은 방향이라 쌓입니다.",
          "id": "a"
        },
        {
          "body_md": "가장 큰 gradient 성분만 남기고 나머지를 버리기 때문입니다.",
          "controls": null,
          "correct": false,
          "explanation_md": "버리는 것이 없습니다. 모든 성분이 속도에 더해지고, 다만 부호가 엇갈리는 성분이 자연히 작아질 뿐입니다.",
          "id": "b"
        },
        {
          "body_md": "학습률을 자동으로 키워 주기 때문입니다.",
          "correct": false,
          "explanation_md": "학습률 $\\eta$는 그대로입니다. 바뀌는 것은 곱해지는 대상이 이번 gradient가 아니라 **누적된 속도** $v_t$라는 점입니다.",
          "id": "c"
        },
        {
          "body_md": "손실 지형을 둥글게 바꿔 주기 때문입니다.",
          "correct": false,
          "explanation_md": "지형은 그대로입니다. 같은 지형 위에서 걷는 방식만 달라집니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "Momentum이 지그재그를 줄이면서 앞으로 나아가는 방향은 강화하는 원리는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.optimization",
      "bound_section": "momentum-and-adam",
      "concept_tags": [
        "math.adam"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "옵티마이저 선택은 외우는 목록이 아니라 지형과 과제에 대한 판단입니다.",
      "id": "quiz-math-optimization-3-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문이 여지를 남긴 부분입니다 — 모델과 데이터에 따라 Momentum SGD 같은 다른 선택도 가능합니다. 자주 만난다는 것과 유일하다는 것은 다릅니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. AdamW가 흔한 기본값인 것은 사실이지만 절대적 정답은 아닙니다. 파라미터마다 요동친 정도에 맞춰 보폭을 따로 준다는 성질이 어떤 문제에 유리한지가 판단 기준입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "Transformer·diffusion·fine-tuning에서 AdamW를 자주 쓰므로, 다른 옵티마이저는 사실상 쓰이지 않습니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "lr-schedule-and-clipping",
      "concept_tags": [
        "math.lr-schedule"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "학습 초반·중반·후반은 서로 다른 상황입니다. 그래서 학습률은 한 번 정하고 끝나는 상수가 아니라 **시간표**로 봅니다.",
      "id": "quiz-math-optimization-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "최저점 근처에서도 보폭이 그대로라 좌우로 넘나들기 때문입니다.",
          "correct": true,
          "explanation_md": "끝점이 $w \\approx 1.32$로 바닥에서 떨어져 있는 이유입니다. 이미 좋은 지점 근처에 왔다면 보폭을 줄여야 정착합니다.",
          "id": "a"
        },
        {
          "body_md": "학습률이 0이 되어 더 이상 움직이지 못하기 때문입니다.",
          "correct": false,
          "explanation_md": "일정한 보폭은 0이 되지 않습니다. 오히려 계속 같은 크기로 움직여서 문제입니다.",
          "id": "b"
        },
        {
          "body_md": "gradient가 최저점 근처에서 커지기 때문입니다.",
          "correct": false,
          "explanation_md": "최저점 근처에서 gradient는 작아집니다. 문제는 gradient가 아니라 곱해지는 보폭이 줄지 않는다는 데 있습니다.",
          "id": "c"
        },
        {
          "body_md": "warmup 구간이 너무 길기 때문입니다.",
          "correct": false,
          "explanation_md": "이 상태에는 warmup 자체가 없습니다. warmup은 다른 상태에서 초반 폭주를 막는 역할로 등장합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "학습률을 처음부터 끝까지 같은 값으로 두고 $L(w) = w^2$를 최적화했더니, 마지막까지 $w \\approx 1.32$에 머물며 골짜기 바닥에 안착하지 못했습니다. 그 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "lr-schedule-and-clipping",
      "concept_tags": [
        "math.gradient-clipping"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "스케줄은 보폭의 시간표이고 clipping은 갑작스러운 큰 걸음을 막는 안전장치입니다. 역할이 다르므로 둘 다 씁니다.",
      "id": "quiz-math-optimization-4-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "방향은 그대로 두고 길이만 잘라 냅니다.",
          "correct": true,
          "explanation_md": "돌발적으로 큰 걸음을 막는 안전장치입니다. 방향까지 바꾸면 어디로 가야 할지에 대한 정보가 손상되므로, 크기만 제한합니다.",
          "id": "a"
        },
        {
          "body_md": "gradient의 부호를 뒤집습니다.",
          "correct": false,
          "explanation_md": "부호를 뒤집으면 손실이 커지는 쪽으로 갑니다. clipping은 방향에 손대지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "gradient를 0으로 만들어 그 스텝을 건너뜁니다.",
          "correct": false,
          "explanation_md": "스텝을 버리는 것이 아니라 **줄여서** 진행합니다. 큰 gradient에도 정보가 들어 있으므로 방향은 살립니다.",
          "id": "c"
        },
        {
          "body_md": "학습률을 자동으로 낮춥니다.",
          "correct": false,
          "explanation_md": "학습률은 스케줄이 담당합니다. clipping은 학습률과 별개로 gradient 자체의 크기에 상한을 겁니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "gradient clipping이 gradient에 하는 일은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "lr-schedule-and-clipping",
      "concept_tags": [
        "math.lr-schedule"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "운동 전에 몸을 푸는 것과 같은 대응입니다 — 몸이 덜 풀린 상태가 무작위 초기 파라미터, 서서히 속도를 올리는 과정이 학습률을 키우는 구간입니다.",
      "id": "quiz-math-optimization-4-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "초기 파라미터가 거의 무작위라 gradient가 크게 흔들릴 수 있기 때문입니다.",
          "correct": true,
          "explanation_md": "손실 지형에서 어디에 서 있는지도 불안정한 상태입니다. 이때 큰 학습률을 쓰면 이상한 방향으로 크게 튀며 학습이 망가질 수 있습니다.",
          "id": "a"
        },
        {
          "body_md": "초반에는 데이터가 부족하기 때문입니다.",
          "correct": false,
          "explanation_md": "데이터 양은 학습 내내 같습니다. 달라지는 것은 파라미터가 얼마나 안정된 상태인가입니다.",
          "id": "b"
        },
        {
          "body_md": "초반에는 손실 함수가 아직 정의되지 않기 때문입니다.",
          "correct": false,
          "explanation_md": "손실 함수는 처음부터 정해져 있습니다. 불안정한 것은 함수가 아니라 지금 서 있는 위치입니다.",
          "id": "c"
        },
        {
          "body_md": "optimizer가 아직 초기화되지 않았기 때문입니다.",
          "correct": false,
          "explanation_md": "optimizer는 학습 시작 전에 준비됩니다. warmup의 근거는 초기 파라미터와 gradient의 불안정성입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "학습 초반에 warmup으로 학습률을 작게 시작하는 이유로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "regularization",
      "concept_tags": [
        "math.regularization",
        "math.overfitting"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"훈련 손실이 더 낮은 쪽이 항상 좋은 모델\"이 아니라는 것이 이 비교의 요점입니다. 좋은 모델은 새 데이터에도 통하는 규칙을 잡는 모델입니다.",
      "id": "quiz-math-optimization-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "점과 점 사이에서 심하게 요동쳐 새 입력에서 크게 빗나갈 수 있기 때문입니다.",
          "correct": true,
          "explanation_md": "훈련 데이터에는 진짜 규칙뿐 아니라 우연한 흔들림과 측정 오차가 섞여 있습니다. 그것까지 외우면 처음 보는 데이터에서 성능이 떨어집니다.",
          "id": "a"
        },
        {
          "body_md": "훈련 오차가 0이면 계산에 오류가 있다는 뜻이기 때문입니다.",
          "correct": false,
          "explanation_md": "오류가 아니라 실제로 가능한 결과입니다. 충분히 복잡한 곡선은 점 10개를 모두 지나가도록 구불거릴 수 있습니다.",
          "id": "b"
        },
        {
          "body_md": "관측점이 10개뿐이라 어떤 곡선도 의미가 없기 때문입니다.",
          "correct": false,
          "explanation_md": "같은 10개로 그린 **[완만한 추세]** 곡선은 쓸 만한 예측을 내놓습니다. 문제는 점의 개수가 아니라 그 점들을 대하는 방식입니다.",
          "id": "c"
        },
        {
          "body_md": "훈련 오차가 0이면 검증 데이터를 만들 수 없기 때문입니다.",
          "correct": false,
          "explanation_md": "검증 데이터는 별개로 나눠 둡니다. 훈련 오차가 0인 것과 검증 데이터의 존재는 무관합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "관측점 10개를 하나도 빠짐없이 정확히 지나가는 곡선을 맞췄습니다. 훈련 오차는 정확히 $0$입니다. 그런데도 좋은 모델이라 하기 어려운 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "regularization",
      "concept_tags": [
        "math.regularization"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "regularization은 하나의 기법이 아니라 묶음입니다. L2 penalty·weight decay·dropout·early stopping·데이터 증강이 각자 다른 자리에서 일반화를 돕습니다.",
      "id": "quiz-math-optimization-5-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "예측 오차만 보던 손실에 가중치 크기 항을 직접 더합니다.",
          "correct": true,
          "explanation_md": "\"틀림을 줄여라\" 옆에 \"너무 복잡해지지 마라\"를 함께 적어 두는 셈입니다. 그래서 큰 계수로 굴곡을 만드는 해가 불리해집니다.",
          "id": "a"
        },
        {
          "body_md": "학습률을 가중치 크기에 따라 조절합니다.",
          "correct": false,
          "explanation_md": "학습률에 손대지 않습니다. L2 penalty는 최적화의 **목표 함수 자체**를 바꾸는 방식입니다.",
          "id": "b"
        },
        {
          "body_md": "훈련 데이터에서 이상치를 제거합니다.",
          "correct": false,
          "explanation_md": "데이터를 건드리지 않습니다. 같은 데이터를 두고 어떤 해를 선호할지를 바꿉니다.",
          "id": "c"
        },
        {
          "body_md": "AdamW의 decoupled weight decay와 완전히 같은 계산입니다.",
          "correct": false,
          "explanation_md": "본문이 구분한 지점입니다 — 손실에 더하는 L2 penalty와 AdamW 갱신 단계의 decoupled weight decay는 **서로 다른 두 계산**입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "L2 penalty가 손실 함수에 하는 일은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "regularization",
      "concept_tags": [
        "math.regularization",
        "math.overfitting"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "두 곡선이 갈라지는 지점이 과적합의 신호입니다. 그래서 실무에서 훈련 손실만 보지 않고 검증 손실을 함께 봅니다.",
      "id": "quiz-math-optimization-5-003",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "weight decay·dropout·early stopping 같은 regularization 설정",
          "correct": true,
          "explanation_md": "본문이 지목한 신호가 정확히 이 상황입니다. 훈련은 잘되는데 검증이 나빠진다면 모델이 훈련 데이터를 과하게 외우고 있다는 뜻입니다.",
          "id": "a"
        },
        {
          "body_md": "학습률이 너무 작은지",
          "correct": false,
          "explanation_md": "학습률이 작으면 훈련 손실도 잘 내려가지 않습니다. 훈련 손실이 계속 내려간다는 사실이 이 가설과 어긋납니다.",
          "id": "b"
        },
        {
          "body_md": "gradient clipping 임계값이 너무 큰지",
          "correct": false,
          "explanation_md": "clipping은 돌발적으로 큰 걸음을 막는 장치라 loss spike나 `nan`과 관련이 깊습니다. 지금 증상은 안정적으로 진행되는 과적합입니다.",
          "id": "c"
        },
        {
          "body_md": "배치 크기가 너무 큰지",
          "correct": false,
          "explanation_md": "배치 크기는 gradient의 흔들림과 계산 비용에 관여합니다. 훈련·검증 손실이 갈라지는 현상의 첫 번째 용의자는 아닙니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "훈련 손실은 계속 내려가는데 검증 손실이 오르기 시작했습니다. 이 절의 내용에 비추어 먼저 확인할 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "ai-connections",
      "concept_tags": [
        "math.training-loop"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "그래서 설정표의 숫자들은 외울 목록이 아니라, 그 루프의 각 위험에 대응하는 다이얼로 읽힙니다.",
      "id": "quiz-math-optimization-6-001",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "예측 또는 행동 → 손실 또는 보상 → gradient → 파라미터 갱신이라는 네 박자가 같기 때문입니다.",
          "correct": true,
          "explanation_md": "무엇을 예측하는지는 달라도 학습 루프의 뼈대는 같습니다. 그래서 이 장에서 배운 조각들이 어느 모델에서든 같은 자리에 꽂힙니다.",
          "id": "a"
        },
        {
          "body_md": "모두 같은 손실 함수를 사용하기 때문입니다.",
          "correct": false,
          "explanation_md": "손실은 과제마다 다릅니다 — 다음 토큰 예측, 노이즈 예측, 보상 최대화가 모두 다른 형태입니다. 같은 것은 손실의 종류가 아니라 루프의 구조입니다.",
          "id": "b"
        },
        {
          "body_md": "모두 같은 데이터셋으로 학습하기 때문입니다.",
          "correct": false,
          "explanation_md": "데이터는 과제마다 전혀 다릅니다. 공통점은 데이터가 아니라 학습이 진행되는 방식입니다.",
          "id": "c"
        },
        {
          "body_md": "모두 같은 신경망 구조를 쓰기 때문입니다.",
          "correct": false,
          "explanation_md": "구조도 다릅니다. 이 절의 요점은 구조가 달라도 **학습 루프**는 공유한다는 것입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "언어 모델·diffusion·추천·강화학습이 겉모습은 다른데도 같은 구조를 공유한다고 말하는 근거는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.optimization",
      "bound_section": "ai-connections",
      "concept_tags": [
        "math.training-loop",
        "math.gradient-clipping"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "루프의 각 기법은 아무 데나 붙지 않고 정해진 자리가 있습니다. 그 자리를 알면 설정표를 코드 위치로 바로 옮길 수 있습니다.",
      "id": "quiz-math-optimization-6-002",
      "item_type": "code_reading",
      "options": [
        {
          "body_md": "`loss.backward()` 뒤, `optimizer.step()` 전",
          "correct": true,
          "explanation_md": "gradient가 만들어진 뒤라야 자를 대상이 생기고, 갱신 전이라야 잘린 값이 반영됩니다. 이 순서가 어긋나면 clipping이 아무 일도 하지 않습니다.",
          "id": "a"
        },
        {
          "body_md": "`optimizer.step()` 뒤",
          "correct": false,
          "explanation_md": "이미 갱신이 끝난 뒤라 자를 이유가 없습니다. 큰 걸음이 그대로 반영된 다음입니다.",
          "id": "b"
        },
        {
          "body_md": "`loss.backward()` 전",
          "correct": false,
          "explanation_md": "아직 gradient가 계산되지 않은 시점이라 자를 대상이 없습니다.",
          "id": "c"
        },
        {
          "body_md": "`scheduler.step()`과 같은 자리",
          "correct": false,
          "explanation_md": "scheduler는 다음 학습률을 정하는 별도 호출입니다. 본문이 강조한 대로 두 객체의 상태와 호출을 한 칸으로 합치면 안 됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "학습 루프에서 gradient clipping이 들어가는 자리는 어디일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.optimization",
      "bound_section": "ai-connections",
      "concept_tags": [
        "math.training-loop"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "둘을 섞으면 학습률이 언제 바뀌는지 추적할 수 없게 됩니다. 자리와 책임을 나눠 두는 것이 설정을 읽는 첫걸음입니다.",
      "id": "quiz-math-optimization-6-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문이 \"두 객체의 상태와 호출을 한 칸으로 합치지 않는 것이 핵심\"이라고 못 박은 부분입니다. AdamW는 `optimizer.step()`에서 갱신하고, 다음 학습률은 별도 `scheduler.step()`이 정합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 파라미터를 갱신하는 일과 다음 보폭을 정하는 일은 서로 다른 책임이고, 코드에서도 별개의 호출입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "optimizer와 scheduler는 같은 일을 하는 객체이므로 `optimizer.step()` 하나로 학습률 변경까지 함께 처리됩니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.probability-statistics": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "random-variables-and-distributions",
      "concept_tags": [
        "math.random-variable"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "행사장 입구에서 이름을 번호표로 바꾸는 접수대와 같습니다. 이름 자체는 번호가 아니지만, 그 규칙을 지나면 계산할 수 있는 값이 됩니다.",
      "id": "quiz-math-probability-statistics-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "어떤 결과가 나오든 그것을 숫자로 읽어 주는 규칙",
          "correct": true,
          "explanation_md": "확률변수는 \"랜덤한 숫자 그 자체\"가 아니라 결과를 숫자로 바꾸는 **함수**입니다. 주사위 눈도, 동전 앞뒤도, cat·dog·bird 라벨도 같은 화살표를 지나 계산 가능한 값이 됩니다.",
          "id": "a"
        },
        {
          "body_md": "각 결과가 나올 확률",
          "correct": false,
          "explanation_md": "확률을 배분하는 것은 **분포**의 일입니다. 확률변수는 그보다 앞 단계에서 \"무엇을 숫자로 볼 것인가\"를 정합니다.",
          "id": "b"
        },
        {
          "body_md": "무작위로 값을 하나 뽑는 동작",
          "correct": false,
          "explanation_md": "값을 실제로 꺼내는 것은 샘플링이고 이 장의 뒤쪽 절에서 다룹니다. 여기서는 아직 규칙을 정하는 단계입니다.",
          "id": "c"
        },
        {
          "body_md": "결과들의 평균을 계산하는 절차",
          "correct": false,
          "explanation_md": "평균은 분포를 요약하는 숫자이고 다음 절의 기대값입니다. 화살표는 계산이 아니라 **읽는 규칙**을 나타냅니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "주사위 눈을 $1$~$6$으로, 동전 앞뒤를 $1$과 $0$으로, 라벨 cat·dog·bird를 인덱스 $0,1,2$로 바꿉니다. 이 세 대응이 공통으로 뜻하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "random-variables-and-distributions",
      "concept_tags": [
        "math.distribution"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "분포는 값들 위에 가능성을 배분한 것입니다. 값이 띄엄띄엄한가 이어져 있는가에 따라 그 가능성을 읽는 방식이 갈립니다.",
      "id": "quiz-math-probability-statistics-1-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "이산형은 막대의 높이를, 연속형은 곡선 아래 넓이를 확률로 읽습니다.",
          "correct": true,
          "explanation_md": "PMF에서는 각 값에 확률이 직접 붙지만, PDF에서는 한 점의 높이가 아니라 **구간의 넓이**가 확률입니다. 그래서 연속형에서는 \"정확히 이 값일 확률\"을 묻지 않습니다.",
          "id": "a"
        },
        {
          "body_md": "둘 다 곡선의 높이를 확률로 읽습니다.",
          "correct": false,
          "explanation_md": "연속형에서 높이는 밀도이지 확률이 아닙니다. 높이를 확률로 읽으면 1을 넘는 값이 나오는 상황을 설명할 수 없습니다.",
          "id": "b"
        },
        {
          "body_md": "둘 다 넓이를 확률로 읽습니다.",
          "correct": false,
          "explanation_md": "이산형은 값이 띄엄띄엄 놓여 있어 넓이라는 개념이 필요하지 않습니다. 막대 하나의 높이가 그대로 확률입니다.",
          "id": "c"
        },
        {
          "body_md": "이산형은 넓이를, 연속형은 높이를 확률로 읽습니다.",
          "correct": false,
          "explanation_md": "정확히 뒤집혔습니다. 값이 떨어져 있으면 높이, 이어져 있으면 넓이입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "이산형과 연속형에서 확률을 읽는 방식의 차이로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "random-variables-and-distributions",
      "concept_tags": [
        "math.distribution"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "신경망 가중치 초기화(정규분포)나 드롭아웃(베르누이)처럼, 분포는 모델의 출력뿐 아니라 내부 곳곳에서 쓰입니다.",
      "id": "quiz-math-probability-statistics-1-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "맞습니다. 각 라벨에 가능성이 배분돼 있고 합이 1입니다. 언어모델이 다음 토큰을 고를 때 보는 것도 어휘 전체에 놓인 같은 형태의 분포입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "이 절이 든 대표 사례가 정확히 이것입니다. 불확실한 상황을 \"모르겠습니다\"로 끝내지 않고 숫자로 다루는 형태가 바로 이 출력입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "이미지 분류기의 출력 \"고양이 0.92, 개 0.05, 새 0.03\"은 라벨 위의 확률분포입니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "expectation-and-variance",
      "concept_tags": [
        "math.expectation",
        "math.variance"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "분포를 얇은 판 위의 모래로 보면, 기대값은 판이 균형을 잡는 받침점이고 분산은 모래가 그 주변에 얼마나 넓게 흩어졌는지입니다.",
      "id": "quiz-math-probability-statistics-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "중심이 같아도 퍼짐이 다르면 다른 데이터이므로 분산이 필요합니다.",
          "correct": true,
          "explanation_md": "평균 하나만 알면 분포를 충분히 안다고 생각하기 쉽지만, $\\sigma=0.7$과 $\\sigma=2.1$은 $\\pm1\\sigma$ 폭이 3배 차이입니다. 그래서 두 번째 요약 숫자가 반드시 필요합니다.",
          "id": "a"
        },
        {
          "body_md": "평균이 같으면 두 분포는 사실상 같은 분포입니다.",
          "correct": false,
          "explanation_md": "이 문항이 반박하려는 오해가 정확히 이것입니다. 평균이 같다는 사실만으로는 아무것도 결정되지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "분산이 크면 평균도 함께 커집니다.",
          "correct": false,
          "explanation_md": "두 분포의 평균은 $0$으로 고정입니다 — 달라진 것은 $\\sigma$뿐입니다.",
          "id": "c"
        },
        {
          "body_md": "정규분포는 분산을 계산할 수 없습니다.",
          "correct": false,
          "explanation_md": "정규분포는 평균과 분산 두 숫자로 완전히 결정되는 대표적인 분포입니다. 문두의 $\\sigma$가 바로 그 값입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "두 정규분포가 평균은 $\\mu = 0$으로 같고 표준편차만 $\\sigma = 0.7$과 $\\sigma = 2.1$로 다릅니다. 이 비교가 말하려는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "expectation-and-variance",
      "concept_tags": [
        "math.variance"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "퍼짐을 재려면 \"중심에서 얼마나 떨어졌는가\"만 남기고 \"어느 쪽으로 떨어졌는가\"는 지워야 합니다. 제곱이 그 역할을 합니다.",
      "id": "quiz-math-probability-statistics-2-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "그냥 더하면 양수 편차와 음수 편차가 상쇄되어 퍼짐이 사라지기 때문입니다.",
          "correct": true,
          "explanation_md": "평균을 중심으로 잰 편차는 위아래로 갈리므로 그대로 더하면 서로 지워집니다. 제곱은 부호를 없애 퍼짐이 남게 합니다.",
          "id": "a"
        },
        {
          "body_md": "제곱하면 계산이 더 빨라지기 때문입니다.",
          "correct": false,
          "explanation_md": "속도 때문이 아닙니다. 절댓값을 쓰는 방법도 있지만, 제곱을 고르는 이유는 상쇄를 막으면서 큰 편차에 더 큰 비중을 주기 때문입니다.",
          "id": "b"
        },
        {
          "body_md": "분산이 항상 1이 되도록 맞추기 위해서입니다.",
          "correct": false,
          "explanation_md": "분산은 데이터에 따라 정해지는 값이고 1로 고정되지 않습니다. 1로 맞추는 것은 표준화라는 별개의 작업입니다.",
          "id": "c"
        },
        {
          "body_md": "평균을 계산하지 않고도 퍼짐을 재기 위해서입니다.",
          "correct": false,
          "explanation_md": "편차 자체가 평균을 기준으로 정의되므로 평균이 먼저 필요합니다. 제곱은 그 뒤에 오는 처리입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "분산을 계산할 때 편차를 그냥 더하지 않고 **제곱**해서 더하는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "expectation-and-variance",
      "concept_tags": [
        "math.variance"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "요약 숫자는 판단의 재료이지 결론이 아닙니다. 분산이 답해 주는 질문의 범위를 넘겨 읽지 않는 것이 이 절의 태도입니다.",
      "id": "quiz-math-probability-statistics-2-003",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문이 분명히 선을 그은 지점입니다 — **작은 분산이 정답이나 안전을 보증하지는 않습니다**. 모델이 일관되게 틀릴 수도 있습니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 예측의 분산은 \"그 방법 안에서 예측이 얼마나 흔들리는지\"를 보여 주는 신호일 뿐입니다. 흔들리지 않는다는 것과 맞는다는 것은 다른 이야기입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "같은 입력에 대한 여러 번의 예측이 거의 흔들리지 않는다면, 그 예측은 정답일 가능성이 높다고 결론지어도 됩니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "conditional-probability-and-bayes",
      "concept_tags": [
        "math.conditional-probability"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "조건은 단순한 추가 설명이 아니라 확률을 계산하는 **기준 집합**을 바꿉니다. 이것이 조건부확률의 핵심입니다.",
      "id": "quiz-math-probability-statistics-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "확률을 계산하는 기준 집합이 1000통에서 360통으로 좁아졌기 때문입니다.",
          "correct": true,
          "explanation_md": "조건이 붙으면 전체를 보지 않고 그 조건이 성립한 경우만 남깁니다. 남은 360통 안에서 스팸이 300통이므로 비율이 올라갑니다.",
          "id": "a"
        },
        {
          "body_md": "스팸 메일의 개수가 400통에서 300통으로 줄었기 때문입니다.",
          "correct": false,
          "explanation_md": "스팸의 총수는 400통 그대로입니다. 그중 단어를 포함한 300통만 남은 것이지 스팸이 사라진 것이 아닙니다.",
          "id": "b"
        },
        {
          "body_md": "\"무료\"라는 단어가 정상 메일에는 전혀 없기 때문입니다.",
          "correct": false,
          "explanation_md": "정상 600통 중 60통에도 들어 있습니다. 그 60통이 분모에 함께 들어가기 때문에 확률이 1이 아니라 0.83이 됩니다.",
          "id": "c"
        },
        {
          "body_md": "사전확률 0.40이 잘못 계산된 값이었기 때문입니다.",
          "correct": false,
          "explanation_md": "0.40은 증거를 보기 전의 올바른 기본 믿음입니다. 갱신은 이전 값이 틀려서가 아니라 새 정보가 들어와서 일어납니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "이메일 1000통 중 스팸이 400통입니다. \"무료\"가 들어 있는 메일은 360통이고 그중 300통이 스팸입니다. 이 단어를 발견한 뒤 스팸일 확률이 $0.40$에서 $0.83$으로 바뀝니다. 이 갱신이 일어난 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "conditional-probability-and-bayes",
      "concept_tags": [
        "math.bayes"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "새 정보를 얻으면 확률은 바뀝니다. 나이브 베이즈 스팸 필터부터 베이지안 추론·A/B 테스트까지 \"증거를 보고 믿음을 갱신한다\"는 같은 원리가 쓰입니다.",
      "id": "quiz-math-probability-statistics-3-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "세기 쉬운 방향의 확률과 기본 발생률을 결합해, 알고 싶은 반대 방향의 확률을 구합니다.",
          "correct": true,
          "explanation_md": "\"스팸 중에 무료가 든 비율\"은 세기 쉽고, 정작 알고 싶은 것은 \"무료가 들었을 때 스팸일 확률\"입니다. Bayes 정리가 이 방향을 뒤집어 줍니다.",
          "id": "a"
        },
        {
          "body_md": "두 사건이 독립인지 판정합니다.",
          "correct": false,
          "explanation_md": "독립성 판정은 별개의 문제입니다. Bayes 정리는 독립 여부와 무관하게 방향을 바꾸는 계산입니다.",
          "id": "b"
        },
        {
          "body_md": "사전확률을 무시하고 증거만으로 확률을 다시 계산합니다.",
          "correct": false,
          "explanation_md": "사전확률(기본 발생률)이 반드시 들어갑니다. 그것을 빼면 드문 질병 검사처럼 결과가 크게 어긋나는 대표적 오류가 생깁니다.",
          "id": "c"
        },
        {
          "body_md": "표본을 많이 모아 참값을 추정합니다.",
          "correct": false,
          "explanation_md": "표본을 모아 수렴시키는 것은 이 장 뒤쪽 샘플링 절의 이야기입니다. Bayes 정리는 이미 가진 확률들을 결합하는 규칙입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "Bayes 정리가 하는 일을 가장 정확히 설명한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "conditional-probability-and-bayes",
      "concept_tags": [
        "math.conditional-probability"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "두 조건부확률을 혼동하는 것이 확률에서 가장 흔한 오류입니다. 세로 막대 오른쪽에 무엇이 있는지가 분모를 정합니다.",
      "id": "quiz-math-probability-statistics-3-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "기준 집합이 다릅니다. \"스팸 중 무료가 든 비율\"은 스팸 400통을 분모로 삼고, \"무료가 든 것 중 스팸 비율\"은 360통을 분모로 삼습니다 — 각각 $0.75$와 $0.83$으로 다른 값입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 조건이 무엇인지에 따라 남기는 세계가 달라지므로 두 값은 일반적으로 다릅니다. 이 둘을 잇는 다리가 Bayes 정리입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "$P(A \\mid B)$와 $P(B \\mid A)$는 같은 값을 가리키는 다른 표기입니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "mle-and-map",
      "concept_tags": [
        "math.mle"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "MLE는 \"관찰한 데이터가 가장 그럴듯해지는 파라미터\"를 고릅니다. 그래서 7앞·3뒤 데이터에서 봉우리가 관찰 비율 $0.70$에 놓입니다.",
      "id": "quiz-math-probability-statistics-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "확률은 파라미터를 고정하고 데이터를 보고, 가능도는 데이터를 고정하고 파라미터를 바꿔 봅니다.",
          "correct": true,
          "explanation_md": "같은 계산식을 쓰지만 바라보는 방향이 다릅니다. 가능도 곡선의 가로축이 $\\theta$인 이유도 데이터를 고정한 채 파라미터를 훑기 때문입니다.",
          "id": "a"
        },
        {
          "body_md": "가능도는 항상 0과 1 사이의 값입니다.",
          "correct": false,
          "explanation_md": "가능도는 확률처럼 정규화되어 있지 않아 1을 넘거나 아주 작을 수 있습니다. 중요한 것은 절대값이 아니라 어느 $\\theta$에서 가장 큰가입니다.",
          "id": "b"
        },
        {
          "body_md": "확률은 이산형에, 가능도는 연속형에 씁니다.",
          "correct": false,
          "explanation_md": "둘 다 이산·연속 모두에서 쓰입니다. 구분의 기준은 자료형이 아니라 무엇을 고정하고 무엇을 움직이는가입니다.",
          "id": "c"
        },
        {
          "body_md": "가능도는 사전 믿음을 포함한 확률입니다.",
          "correct": false,
          "explanation_md": "사전 믿음을 곱한 것은 posterior이고 MAP이 보는 대상입니다. 가능도 자체에는 prior가 들어 있지 않습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "확률과 **가능도(likelihood)**의 차이로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "mle-and-map",
      "concept_tags": [
        "math.mle",
        "math.map"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "MLE와 MAP은 평균을 고르는 문제가 아니라 **목적함수 곡선의 봉우리 위치를 고르는 문제**입니다. prior는 그 곡선의 모양을 바꿉니다.",
      "id": "quiz-math-probability-statistics-4-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "\"동전은 아마 공정할 것\"이라는 사전 믿음이 곱해졌기 때문입니다.",
          "correct": true,
          "explanation_md": "$\\mathrm{Beta}(2,2)$ prior가 $0.5$ 쪽에 무게를 실어 주므로 봉우리가 그쪽으로 끌립니다. 데이터만 보는 MLE와 사전 믿음을 함께 보는 MAP의 차이가 이 이동입니다.",
          "id": "a"
        },
        {
          "body_md": "데이터가 7앞·3뒤에서 다른 값으로 바뀌었기 때문입니다.",
          "correct": false,
          "explanation_md": "데이터는 그대로입니다. 회색 점선으로 원래 likelihood를 함께 그려 둔 이유도 데이터가 같음을 보이기 위해서입니다.",
          "id": "b"
        },
        {
          "body_md": "가능도 계산에 로그를 취했기 때문입니다.",
          "correct": false,
          "explanation_md": "로그는 봉우리의 **위치**를 바꾸지 않습니다. 곱을 합으로 바꿔 계산을 안정시킬 뿐입니다.",
          "id": "c"
        },
        {
          "body_md": "표본 수가 10개로 적기 때문입니다.",
          "correct": false,
          "explanation_md": "표본이 적으면 prior의 영향이 상대적으로 커지는 것은 맞지만, 이동을 **만든** 것은 prior 자체입니다. prior가 없으면 표본이 적어도 봉우리는 움직이지 않습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "동전을 10번 던져 앞면이 7번 나온 데이터에서 MLE는 $\\theta = 0.70$입니다. 여기에 $\\mathrm{Beta}(2,2)$ 사전분포를 두고 MAP을 구하면 봉우리가 $0.667$로 당겨집니다. 이 이동을 만든 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "mle-and-map",
      "concept_tags": [
        "math.mle",
        "math.cross-entropy"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "\"가장 그럴듯한 파라미터를 고른다\"와 \"손실을 최소화한다\"가 같은 말이 되는 지점입니다. 여기에 0 중심 가우시안 prior를 두면 손실에 L2 벌점을 더한 MAP이 됩니다.",
      "id": "quiz-math-probability-statistics-4-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "cross-entropy 손실이 됩니다 — 즉 분류 학습이 곧 MLE입니다.",
          "correct": true,
          "explanation_md": "곱을 로그로 펴서 합으로 만들고 부호를 뒤집으면 최대화 문제가 최소화 문제가 됩니다. 그래서 cross-entropy로 분류 모델을 학습하는 일이 정답 라벨의 확률을 크게 만드는 MLE와 같습니다.",
          "id": "a"
        },
        {
          "body_md": "L2 벌점이 됩니다.",
          "correct": false,
          "explanation_md": "L2 벌점은 여기에 **가우시안 prior를 더했을 때** 나타나는 항입니다. 로그와 부호만으로는 나오지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "softmax 함수가 됩니다.",
          "correct": false,
          "explanation_md": "softmax는 점수를 확률로 바꾸는 함수이고, 손실은 그 확률을 받아 계산합니다. 둘은 파이프라인의 다른 자리에 있습니다.",
          "id": "c"
        },
        {
          "body_md": "사후분포가 됩니다.",
          "correct": false,
          "explanation_md": "사후분포는 가능도에 prior를 곱해 얻습니다. 로그와 음수 부호는 분포를 만드는 연산이 아니라 목적함수의 형태를 바꾸는 변환입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "가능도에 로그를 취하고 음수 부호를 붙이면 무엇이 될까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "sampling",
      "concept_tags": [
        "math.sampling"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "분포는 규칙이고 샘플은 실제 결과입니다. 규칙을 안다는 것과 값을 하나 얻는 것은 다른 일입니다.",
      "id": "quiz-math-probability-statistics-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "값 하나하나는 여전히 무작위지만, 많이 모으면 모임의 모양이 원래 분포로 수렴합니다.",
          "correct": true,
          "explanation_md": "표본평균도 $-0.202 \\to -0.173 \\to -0.072$로 참값 $0$에 다가섭니다. 개별 결과의 무작위성과 집단의 규칙성이 동시에 성립한다는 것이 요점입니다.",
          "id": "a"
        },
        {
          "body_md": "표본을 많이 뽑으면 각 표본이 평균값에 가까워집니다.",
          "correct": false,
          "explanation_md": "개별 값은 계속 넓게 흩어집니다. 가까워지는 것은 표본 하나가 아니라 **표본들의 평균**과 히스토그램의 모양입니다.",
          "id": "b"
        },
        {
          "body_md": "표본이 많아지면 분포 자체가 좁아집니다.",
          "correct": false,
          "explanation_md": "원래 분포는 $N(0,1)$로 고정입니다. 검은 곡선이 세 상태에서 그대로인 이유입니다.",
          "id": "c"
        },
        {
          "body_md": "10개만 뽑아도 분포를 충분히 파악할 수 있습니다.",
          "correct": false,
          "explanation_md": "표본 10개에서는 히스토그램이 들쭉날쭉해 원래 곡선과 잘 맞지 않습니다. 세 단계를 나란히 비교하는 이유가 이 차이입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "표준정규분포 $N(0,1)$에서 표본을 10개 → 100개 → 1000개로 늘리며 히스토그램을 그렸습니다. 모양이 점점 원래 곡선에 포개졌고, 표본평균도 $-0.202 \\to -0.173 \\to -0.072$로 참값 $0$에 다가섰습니다. 이 관찰이 말하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "sampling",
      "concept_tags": [
        "math.sampling"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "디퓨전은 시작 노이즈를 뽑고, 강화학습 에이전트는 행동 분포에서 행동을 뽑아 탐색합니다. 모두 같은 자리에 샘플링이 있습니다.",
      "id": "quiz-math-probability-statistics-5-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "아직 결과가 만들어진 것이 아니고, 분포에서 토큰을 골라야 문장이 이어집니다.",
          "correct": true,
          "explanation_md": "분포는 \"후보들의 가능성\"까지만 말합니다. 가장 확률이 높은 토큰을 고를 수도, 확률에 따라 무작위로 뽑을 수도 있으며 두 방식은 결과의 다양성을 크게 바꿉니다.",
          "id": "a"
        },
        {
          "body_md": "분포가 계산되면 다음 토큰은 이미 정해진 것입니다.",
          "correct": false,
          "explanation_md": "정해지지 않았습니다. 같은 분포에서도 뽑기 방식에 따라 다른 토큰이 나옵니다 — 그래서 같은 프롬프트가 매번 같은 답을 주지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "분포에서 값을 뽑는 일은 모델 학습 중에만 일어납니다.",
          "correct": false,
          "explanation_md": "생성할 때마다 일어납니다. 샘플링이 없으면 생성 자체가 시작되지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "temperature는 분포를 계산하기 전 단계에서만 쓰입니다.",
          "correct": false,
          "explanation_md": "temperature·top-k·top-p는 **뽑기 방식을 조절하는 손잡이**입니다. 분포가 있고 나서 어떻게 꺼낼지를 정합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "언어모델이 다음 토큰 분포를 계산한 시점에 대해 옳은 설명은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "sampling",
      "concept_tags": [
        "math.sampling"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "모델이 확률분포를 출력하는 순간까지는 아직 결과가 만들어진 것이 아닙니다.",
      "id": "quiz-math-probability-statistics-5-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "공정한 주사위의 분포를 안다고 해서 \"이번에 4가 나왔다\"는 결과가 생기지는 않습니다. 값을 얻으려면 굴려야 하고, 그 굴리는 행위가 샘플링입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 분포는 규칙일 뿐이고 실제 값은 샘플링이 만듭니다. 이 구분이 생성형 AI에서 특히 중요합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "분포를 정확히 알고 있다면 샘플링 없이도 구체적인 값 하나를 얻을 수 있습니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "ai-link-probability-everywhere",
      "concept_tags": [
        "math.softmax"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "logit은 아직 확률이 아닙니다 — 음수일 수도 있고 합이 1도 아닙니다. 지수로 양수화하고 합으로 나누는 두 단계를 거쳐야 라벨 위의 분포가 됩니다.",
      "id": "quiz-math-probability-statistics-6-001",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "모두 양수로 만들면서 순서는 지키고 간격은 벌립니다.",
          "correct": true,
          "explanation_md": "$4.5$ 대 $1.5$였던 차이가 $90$ 대 $4.5$로 크게 벌어집니다. 지수는 순서를 뒤집지 않으면서 격차를 증폭하고, 음수 logit도 양수로 만듭니다.",
          "id": "a"
        },
        {
          "body_md": "합을 1로 맞춰 확률로 만듭니다.",
          "correct": false,
          "explanation_md": "합을 1로 맞추는 것은 다음 단계, 즉 전체 합으로 나누는 과정입니다. 지수 변환 직후의 합은 아직 1이 아닙니다.",
          "id": "b"
        },
        {
          "body_md": "가장 큰 값만 남기고 나머지를 0으로 만듭니다.",
          "correct": false,
          "explanation_md": "그것은 argmax의 동작입니다. softmax는 이름과 달리 모든 후보에 0보다 큰 몫을 남깁니다.",
          "id": "c"
        },
        {
          "body_md": "logit의 순서를 확률 크기 순으로 재정렬합니다.",
          "correct": false,
          "explanation_md": "재정렬하지 않습니다. 위치는 그대로이고 값만 바뀌며, 원래 순서가 그대로 보존됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "logit $[4.5,\\ 1.5,\\ 1.0]$에 지수를 취하면 $[90.02,\\ 4.48,\\ 2.72]$가 됩니다. 이 단계가 하는 일은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "ai-link-probability-everywhere",
      "concept_tags": [
        "math.cross-entropy"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "5장의 도구는 **확률 모델의 대표 경로**를 읽는 지도이지 모든 AI 시스템의 필수 순서는 아닙니다. 어디에 적용되고 어디에 적용되지 않는지를 함께 아는 것이 이 절의 목적입니다.",
      "id": "quiz-math-probability-statistics-6-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "셋 다 가능한 선택지 위에 확률분포를 만들기 때문입니다.",
          "correct": true,
          "explanation_md": "라벨·어휘·행동으로 겉모습은 다르지만 출력은 모두 선택지 위의 분포입니다. 그래서 logit→softmax→손실 또는 sampling이라는 같은 경로를 지납니다.",
          "id": "a"
        },
        {
          "body_md": "셋 다 같은 신경망 구조를 쓰기 때문입니다.",
          "correct": false,
          "explanation_md": "구조는 전혀 다릅니다. 공통점은 구조가 아니라 출력의 형태입니다.",
          "id": "b"
        },
        {
          "body_md": "셋 다 같은 데이터로 학습하기 때문입니다.",
          "correct": false,
          "explanation_md": "데이터도 다릅니다. 이미지·문장·상호작용 경험은 서로 다른 종류의 데이터입니다.",
          "id": "c"
        },
        {
          "body_md": "모든 AI 모델이 확률분포를 출력하기 때문입니다.",
          "correct": false,
          "explanation_md": "본문이 선을 그은 지점입니다 — 점수만 내는 랭킹 모델, 점추정 회귀, 결정론적 정책처럼 이 경로를 따르지 않는 모델도 있습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "이미지 분류기·언어모델·확률적 강화학습 정책이 수학적으로 같은 형태의 출력을 낸다고 말하는 근거는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.probability-statistics",
      "bound_section": "ai-link-probability-everywhere",
      "concept_tags": [
        "math.softmax"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "logit과 확률을 구분하지 않으면 임계값 설정이나 보정(calibration) 논의가 통째로 어긋납니다.",
      "id": "quiz-math-probability-statistics-6-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "logit은 원점수라 음수일 수도 있고 모두 더해 1이 되지도 않습니다. 확률이 되려면 softmax를 거쳐야 합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 사람에게 \"고양이일 가능성이 얼마인가요?\"라고 답하려면 점수를 확률분포로 바꾸는 단계가 필요합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "모델이 내부에서 계산한 logit은 그 자체로 각 라벨의 확률입니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.rl-preference-optimization": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "mdp-state-action-reward",
      "concept_tags": [
        "math.mdp"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "게임의 화면과 버튼, 로봇의 센서와 모터, 언어모델의 대화 기록과 다음 토큰 선택이 모두 같은 다섯 칸으로 적힙니다.",
      "id": "quiz-math-rl-preference-optimization-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "무엇을 보고, 무엇을 선택하고, 무엇을 잘했다고 볼지를 정해야 학습이 성립하기 때문입니다.",
          "correct": true,
          "explanation_md": "지도학습과 달리 정답 행동이 주어지지 않습니다. 상태·행동·보상을 분리해 두어야 \"해 보고 결과로 배운다\"는 구조가 만들어집니다.",
          "id": "a"
        },
        {
          "body_md": "알고리즘 이름을 먼저 고르면 다섯 조각이 자동으로 정해지기 때문입니다.",
          "correct": false,
          "explanation_md": "순서가 반대입니다. 본문이 강조한 대로 알고리즘을 고르기 **전에** 다섯 칸을 채우는 것이 순서입니다.",
          "id": "b"
        },
        {
          "body_md": "상태 공간이 작아야만 강화학습을 쓸 수 있기 때문입니다.",
          "correct": false,
          "explanation_md": "크기 제약이 아닙니다. 상태가 너무 많아 표로 적을 수 없을 때는 신경망이 대신 학습합니다.",
          "id": "c"
        },
        {
          "body_md": "보상 함수만 정하면 나머지는 필요 없기 때문입니다.",
          "correct": false,
          "explanation_md": "보상만으로는 부족합니다. 무엇을 관찰하고($S$) 무엇을 고를 수 있으며($A$) 결과가 어떻게 정해지는지($P$)까지 있어야 문제가 정의됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "강화학습 문제를 풀기 전에 MDP의 다섯 조각을 먼저 채우라고 하는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "mdp-state-action-reward",
      "concept_tags": [
        "math.mdp"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "한 스텝은 $s \\to a \\to r \\to s'$로 순환합니다. 상태는 그 출발점이고, 무엇을 상태로 볼지가 곧 문제 설계입니다.",
      "id": "quiz-math-rl-preference-optimization-1-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "에이전트가 결정을 내릴 만큼 충분히 담긴 관측 정보이면 됩니다.",
          "correct": true,
          "explanation_md": "본문이 짚은 지점입니다 — 상태가 \"세상의 모든 진짜 정보\"일 필요는 없습니다. 결정에 필요한 만큼이면 됩니다.",
          "id": "a"
        },
        {
          "body_md": "환경의 모든 진짜 정보를 빠짐없이 담아야 합니다.",
          "correct": false,
          "explanation_md": "현실에서 그런 상태는 만들 수 없습니다. 바둑판이나 대화 기록처럼 결정에 쓰이는 정보를 상태로 삼습니다.",
          "id": "b"
        },
        {
          "body_md": "에이전트가 받은 보상의 누적값입니다.",
          "correct": false,
          "explanation_md": "누적 보상은 가치 함수가 다루는 양이고, 상태는 결정을 내릴 때 참고하는 현재 정보입니다.",
          "id": "c"
        },
        {
          "body_md": "에이전트가 고를 수 있는 행동의 목록입니다.",
          "correct": false,
          "explanation_md": "행동 목록은 $A$입니다. 상태 $s$와 행동 $a$는 서로 다른 조각입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "MDP에서 \"상태\"에 대한 설명으로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "mdp-state-action-reward",
      "concept_tags": [
        "math.mdp"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "정답표가 없다는 제약이 value function·policy gradient 같은 도구가 필요해지는 출발점입니다.",
      "id": "quiz-math-rl-preference-optimization-1-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "정답 행동을 직접 받지 않습니다. 어떤 행동을 해 본 뒤 보상을 받고, 그 행동이 좋았는지는 시간이 지난 뒤에야 드러날 수도 있습니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 이 차이가 강화학습을 지도학습과 갈라놓습니다 — 그래서 \"무엇을 잘했다고 볼 것인가\"를 보상으로 먼저 정의해야 합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "강화학습에서는 지도학습처럼 각 행동의 정답이 매번 주어집니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "value-function-and-bellman-equation",
      "concept_tags": [
        "math.value-function"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"지금 보상이 얼마인가\"가 아니라 \"이 상태에서 시작하면 앞으로 얼마나 받을 것인가\"로 질문을 바꾸는 것이 이 절의 전환입니다.",
      "id": "quiz-math-rl-preference-optimization-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "이 상태에서 시작하면 앞으로 보상을 평균적으로 얼마나 받을지를 재는 값",
          "correct": true,
          "explanation_md": "value function이 정확히 그 값입니다. 즉시 보상만 보면 같아 보이지만 미래까지 보면 전혀 다른 두 상태를 갈라 줍니다.",
          "id": "a"
        },
        {
          "body_md": "두 상태에서 고를 수 있는 행동의 개수",
          "correct": false,
          "explanation_md": "선택지 수는 좋고 나쁨을 말해 주지 않습니다. 막다른 길에서도 네 방향을 고를 수는 있습니다.",
          "id": "b"
        },
        {
          "body_md": "지금까지 받은 보상의 합",
          "correct": false,
          "explanation_md": "과거는 이미 받은 것이라 앞으로의 판단을 바꾸지 않습니다. 필요한 것은 미래에 대한 전망입니다.",
          "id": "c"
        },
        {
          "body_md": "환경의 전이확률만 있으면 충분합니다.",
          "correct": false,
          "explanation_md": "전이확률은 다음 상태가 어떻게 정해지는지 말할 뿐, 그 상태가 좋은지는 말하지 않습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "출구 바로 앞 칸과 막다른 길 입구는 즉시 보상이 둘 다 $0$입니다. 두 상태를 구분하려면 무엇이 필요할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "value-function-and-bellman-equation",
      "concept_tags": [
        "math.bellman"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "상태가 너무 많아 표로 적을 수 없을 때 이 한 걸음 관계를 신경망 critic이 대신 학습합니다.",
      "id": "quiz-math-rl-preference-optimization-2-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "미래를 끝까지 세지 않고 \"즉시 보상 + 할인된 다음 상태 가치\"라는 한 걸음 관계로 접습니다.",
          "correct": true,
          "explanation_md": "무한히 이어지는 미래를 한 스텝과 나머지로 나눕니다. 그래서 표를 반복 갱신하거나 신경망이 그 관계를 학습할 수 있습니다.",
          "id": "a"
        },
        {
          "body_md": "모든 가능한 경로를 끝까지 열거해 평균을 냅니다.",
          "correct": false,
          "explanation_md": "그렇게 하면 계산이 폭발합니다. Bellman 관계가 필요한 이유가 바로 그 열거를 피하는 것입니다.",
          "id": "b"
        },
        {
          "body_md": "할인율을 1로 두어 미래를 모두 같게 취급합니다.",
          "correct": false,
          "explanation_md": "할인율은 미래를 얼마나 중시할지 정하는 값이고, 방정식이 성립하는 이유와는 다릅니다.",
          "id": "c"
        },
        {
          "body_md": "보상을 모두 0 또는 1로 정규화합니다.",
          "correct": false,
          "explanation_md": "보상의 범위와 무관합니다. 관계식 자체가 재귀 구조를 제공합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "Bellman 방정식이 계산을 가능하게 만드는 핵심 아이디어는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "value-function-and-bellman-equation",
      "concept_tags": [
        "math.value-function"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "바둑 AI의 국면 평가, 로봇의 위험 자세 회피, PPO의 critic이 모두 이 학습 구조를 씁니다.",
      "id": "quiz-math-rl-preference-optimization-2-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "즉시 보상과 할인된 다음 상태 가치를 합친 Bellman 목표",
          "correct": true,
          "explanation_md": "정답 가치표가 없으므로 Bellman 관계가 목표를 만들어 줍니다. critic의 예측과 이 목표의 차이를 줄이는 것이 학습입니다.",
          "id": "a"
        },
        {
          "body_md": "사람이 각 상태에 매긴 점수",
          "correct": false,
          "explanation_md": "그런 라벨은 없습니다. 강화학습에 정답표가 없다는 전제가 여기서도 유지됩니다.",
          "id": "b"
        },
        {
          "body_md": "정책이 고른 행동의 확률",
          "correct": false,
          "explanation_md": "행동 확률은 actor가 다루는 값입니다. critic은 상태의 가치를 예측합니다.",
          "id": "c"
        },
        {
          "body_md": "에피소드가 끝날 때까지의 실제 보상 합만 사용합니다.",
          "correct": false,
          "explanation_md": "그 방식도 있지만 이 절이 강조하는 것은 **한 걸음 관계**로 목표를 만드는 Bellman 방식입니다. 끝까지 기다리지 않아도 됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "critic 신경망을 학습할 때 \"목표값\"으로 쓰는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "policy-gradient",
      "concept_tags": [
        "math.policy-gradient"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "대가도 분명합니다 — 기대값을 표본으로 근사하므로 기울기가 크게 흔들립니다. 다음 절의 baseline과 clipping이 그 흔들림을 다룹니다.",
      "hint_md": "미분하는 대상이 보상 자체인지, 아니면 다른 무엇인지 짚어 보세요.",
      "id": "quiz-math-rl-preference-optimization-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "보상이 붙은 행동의 **log-확률**을 미분하기 때문입니다.",
          "correct": true,
          "explanation_md": "이 자리 바꾸기 하나로 게임 점수처럼 미분 불가능한 신호까지 학습에 쓸 수 있습니다. 미분되는 것은 보상이 아니라 정책이 그 행동에 준 확률입니다.",
          "id": "a"
        },
        {
          "body_md": "보상 함수를 신경망으로 근사해 미분 가능하게 만들기 때문입니다.",
          "correct": false,
          "explanation_md": "그것은 reward model의 이야기이고 5절에서 다룹니다. policy gradient 자체는 보상을 그대로 **가중치**로 씁니다.",
          "id": "b"
        },
        {
          "body_md": "보상을 확률로 정규화하기 때문입니다.",
          "correct": false,
          "explanation_md": "보상을 확률로 바꾸지 않습니다. 확률인 것은 정책의 출력이고, 보상은 그 확률을 밀어 올릴지 내릴지 정하는 계수입니다.",
          "id": "c"
        },
        {
          "body_md": "환경의 전이확률이 미분 가능하기 때문입니다.",
          "correct": false,
          "explanation_md": "환경은 보통 미분할 수 없는 블랙박스입니다. 그 사실에도 불구하고 학습이 되는 것이 이 방법의 요점입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "보상은 미분되지 않는데도 policy gradient가 성립하는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "policy-gradient",
      "concept_tags": [
        "math.policy-gradient"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "policy gradient의 질문은 \"내 정책이 만든 행동들이 평균적으로 보상을 많이 받도록 정책을 어느 방향으로 바꿀까\"입니다.",
      "id": "quiz-math-rl-preference-optimization-3-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "A의 확률이 오르고 B의 확률이 내려갑니다.",
          "correct": true,
          "explanation_md": "학습은 좋은 행동의 확률을 올리고 나쁜 행동의 확률을 내리는 과정입니다. 시작은 $0.50$/$0.50$이었습니다.",
          "id": "a"
        },
        {
          "body_md": "두 확률이 모두 오릅니다.",
          "correct": false,
          "explanation_md": "확률의 합은 1로 고정입니다. 한쪽이 오르면 다른 쪽은 반드시 내려갑니다.",
          "id": "b"
        },
        {
          "body_md": "B의 확률이 0이 되어 A만 남습니다.",
          "correct": false,
          "explanation_md": "확률적 정책에서는 보통 0으로 완전히 떨어지지 않습니다. 탐색을 위해 작은 확률이 남는 것이 오히려 자연스럽습니다.",
          "id": "c"
        },
        {
          "body_md": "두 확률이 그대로 유지됩니다.",
          "correct": false,
          "explanation_md": "보상 차이가 있으면 정책이 움직입니다. 움직이지 않는다면 학습이 일어나지 않은 것입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "행동 A는 보상 $+1$, 행동 B는 보상 $-1$을 받습니다. 두 행동의 확률이 처음에 $0.50$/$0.50$인 상태에서 반복 학습하면 확률 분포는 어떻게 움직일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "policy-gradient",
      "concept_tags": [
        "math.policy-gradient",
        "math.value-function"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "상태를 평가하는 일과 행동을 고르는 일은 별개의 역할입니다. 이 구분이 Actor-Critic 구조의 근거입니다.",
      "id": "quiz-math-rl-preference-optimization-3-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "질문이 다릅니다. value function은 \"이 상태가 얼마나 좋은가\"를 묻고, policy는 \"그래서 무엇을 고를까\"를 정합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 그래서 다음 절의 Actor-Critic이 두 모델을 함께 씁니다 — 평가하는 쪽과 행동하는 쪽이 나뉩니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "value function과 policy는 같은 질문에 답하므로 둘 중 하나만 있으면 됩니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "actor-critic-and-ppo",
      "concept_tags": [
        "math.advantage"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "같은 8점도 기대가 5였는지 9였는지에 따라 의미가 뒤집힙니다. 그 뒤집힘을 반영하는 값이 advantage입니다.",
      "id": "quiz-math-rl-preference-optimization-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "\"그 상태에서 원래 기대하던 정도와 비교해 실제 결과가 얼마나 좋았는가\"를 재기 위해서입니다.",
          "correct": true,
          "explanation_md": "전체 상황이 쉬워서 보상이 높았던 경우와 그 행동이 정말 좋았던 경우를 구분해 줍니다. critic이 세운 기준선이 그 비교의 근거입니다.",
          "id": "a"
        },
        {
          "body_md": "보상의 절대 크기를 키우기 위해서입니다.",
          "correct": false,
          "explanation_md": "크기를 키우는 것이 아니라 기준선을 빼서 **흔들림을 줄이는** 것이 목적입니다.",
          "id": "b"
        },
        {
          "body_md": "보상이 음수가 되지 않게 하기 위해서입니다.",
          "correct": false,
          "explanation_md": "advantage는 오히려 음수가 될 수 있습니다 — 기대보다 못했다는 뜻이고, 그 정보가 중요합니다.",
          "id": "c"
        },
        {
          "body_md": "critic 없이도 학습할 수 있게 하기 위해서입니다.",
          "correct": false,
          "explanation_md": "반대입니다. advantage를 만들려면 기준선을 세울 critic이 필요합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "총 보상 대신 advantage를 쓰는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "actor-critic-and-ppo",
      "concept_tags": [
        "math.ppo"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "baseline과 clipping은 성능을 올리는 기술이라기보다 **학습이 무너지지 않게 하는 조건**입니다.",
      "id": "quiz-math-rl-preference-optimization-4-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "확률비가 정해진 범위를 넘으면 더 이상 목적함수 이득을 주지 않아, 한 번의 업데이트가 너무 멀리 가지 못하게 막습니다.",
          "correct": true,
          "explanation_md": "확률비가 1.2를 넘어서면 목적값이 평평해집니다. 더 밀어도 이득이 없으니 과한 업데이트의 유인이 사라집니다.",
          "id": "a"
        },
        {
          "body_md": "gradient의 크기를 직접 잘라 냅니다.",
          "correct": false,
          "explanation_md": "그것은 gradient clipping이고 별개의 장치입니다. PPO는 **목적함수** 쪽에서 확률비를 제한합니다.",
          "id": "b"
        },
        {
          "body_md": "보상을 정해진 범위로 정규화합니다.",
          "correct": false,
          "explanation_md": "보상 정규화는 다른 전처리입니다. 클리핑의 대상은 새 정책과 옛 정책의 확률비입니다.",
          "id": "c"
        },
        {
          "body_md": "학습률을 자동으로 낮춥니다.",
          "correct": false,
          "explanation_md": "학습률은 그대로입니다. 제한되는 것은 목적함수가 보상하는 변화의 폭입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "PPO의 클리핑이 하는 일은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "actor-critic-and-ppo",
      "concept_tags": [
        "math.actor-critic"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "공유 encoder에서 갈라지되 업데이트 신호가 다르다는 점이 Actor-Critic의 구조적 특징입니다.",
      "id": "quiz-math-rl-preference-optimization-4-003",
      "item_type": "code_reading",
      "options": [
        {
          "body_md": "actor는 행동 logits, critic은 상태 가치",
          "correct": true,
          "explanation_md": "공유 state encoder에서 갈라져 actor head는 `[B, T, A]` 행동 logits을, critic head는 `[B, T, 1]` 가치를 냅니다. 역할이 다르므로 출력의 shape도 다릅니다.",
          "id": "a"
        },
        {
          "body_md": "actor는 상태 가치, critic은 행동 logits",
          "correct": false,
          "explanation_md": "뒤집혔습니다. 행동하는 쪽이 actor, 평가하는 쪽이 critic입니다.",
          "id": "b"
        },
        {
          "body_md": "둘 다 행동 logits을 내고 평균을 냅니다.",
          "correct": false,
          "explanation_md": "두 head의 출력은 종류가 다릅니다. 평균을 낼 수 있는 같은 양이 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "actor는 보상, critic은 다음 상태",
          "correct": false,
          "explanation_md": "보상과 다음 상태는 환경이 돌려주는 값입니다. 두 head는 모델의 출력입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "Actor–Critic 구조에서 공유 state encoder 뒤로 갈라지는 actor head와 critic head는 각각 무엇을 내놓을까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "reward-model-and-rlhf-dpo",
      "concept_tags": [
        "math.reward-model"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "어디에도 절대 점수는 없습니다 — 남는 것은 비교뿐이고, 그 비교가 reward model과 DPO의 재료가 됩니다.",
      "id": "quiz-math-rl-preference-optimization-5-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "\"8.3점\" 같은 절대 평가는 사람마다, 날마다 흔들리지만 둘 중 낫은 쪽 고르기는 안정적이기 때문입니다.",
          "correct": true,
          "explanation_md": "같은 답변에 어떤 사람은 7점, 다른 사람은 9점을 줍니다. 비교 판단이 훨씬 일관적이라 chosen/rejected 쌍을 모읍니다.",
          "id": "a"
        },
        {
          "body_md": "쌍 비교가 절대 점수보다 데이터 수집이 저렴하기 때문입니다.",
          "correct": false,
          "explanation_md": "비용이 아니라 **일관성**이 이유입니다. 흔들리는 라벨로는 안정적인 보상을 만들 수 없습니다.",
          "id": "b"
        },
        {
          "body_md": "쌍 비교에서는 사람의 판단이 필요 없기 때문입니다.",
          "correct": false,
          "explanation_md": "사람이 직접 고릅니다. 흐름도의 human judge가 그 단계입니다.",
          "id": "c"
        },
        {
          "body_md": "언어모델이 절대 점수를 이해하지 못하기 때문입니다.",
          "correct": false,
          "explanation_md": "모델의 이해 문제가 아니라 라벨 품질의 문제입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "언어모델 정렬에서 절대 점수 대신 **쌍 비교** 데이터를 모으는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "reward-model-and-rlhf-dpo",
      "concept_tags": [
        "math.reward-model"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "\"좋은 답변\"에는 자연스러운 점수판이 없습니다. 시그모이드 모델이 비교를 점수로 환원해 강화학습이 쓸 수 있는 보상을 만들어 줍니다.",
      "id": "quiz-math-rl-preference-optimization-5-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "보상 차이를 선호 확률로 바꾸는 시그모이드 모델",
          "correct": true,
          "explanation_md": "두 답변의 점수 차이가 클수록 사람이 한쪽을 고를 확률이 1에 가까워집니다. 이 관계를 뒤집어 관측된 선택에서 점수를 학습합니다.",
          "id": "a"
        },
        {
          "body_md": "softmax를 통한 전체 답변 순위 매기기",
          "correct": false,
          "explanation_md": "전체 순위가 아니라 **두 개의 비교**입니다. 시그모이드가 두 값의 차이를 확률로 옮깁니다.",
          "id": "b"
        },
        {
          "body_md": "사람이 매긴 절대 점수의 평균",
          "correct": false,
          "explanation_md": "절대 점수는 애초에 수집하지 않습니다. 그것이 쌍 비교를 쓰는 이유였습니다.",
          "id": "c"
        },
        {
          "body_md": "critic이 예측한 상태 가치",
          "correct": false,
          "explanation_md": "critic은 상태 가치를 다루고, reward model은 답변의 점수를 다룹니다. 서로 다른 모델입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "쌍 비교 데이터에서 답변의 \"숨은 점수\"를 끌어내는 다리 역할을 하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "reward-model-and-rlhf-dpo",
      "concept_tags": [
        "math.rlhf",
        "math.dpo"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "이름이 다르다고 목표가 다른 것이 아닙니다 — 같은 선호를 어떤 경로로 정책에 반영할지가 다릅니다.",
      "id": "quiz-math-rl-preference-optimization-5-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "RLHF는 선호를 reward model 점수로 바꿔 PPO를 돌리고, DPO는 선호 데이터를 손실 하나로 직접 씁니다.",
          "correct": true,
          "explanation_md": "같은 선호 데이터에서 출발하지만 업데이트 경로가 갈립니다. DPO에는 명시적 reward model이나 critic이 없습니다.",
          "id": "a"
        },
        {
          "body_md": "RLHF는 쌍 비교를, DPO는 절대 점수를 씁니다.",
          "correct": false,
          "explanation_md": "둘 다 쌍 비교 데이터를 씁니다. 차이는 데이터가 아니라 그 데이터를 쓰는 방식입니다.",
          "id": "b"
        },
        {
          "body_md": "DPO는 critic을 두 개 사용합니다.",
          "correct": false,
          "explanation_md": "DPO는 critic을 쓰지 않습니다. 명시적 보상 점수 없이 선호 쌍의 직접 손실을 최적화합니다.",
          "id": "c"
        },
        {
          "body_md": "RLHF는 후학습 단계가 아니고 DPO만 후학습입니다.",
          "correct": false,
          "explanation_md": "둘 다 후학습(post-training) 단계의 방법입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "RLHF와 DPO의 차이로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "ai-link-game-to-llm-alignment",
      "concept_tags": [
        "math.rlhf",
        "math.value-function"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "지도는 하나의 고정 파이프라인이 아니라 \"공통 질문에서 서로 다른 학습 경로가 갈라지는 지도\"입니다.",
      "id": "quiz-math-rl-preference-optimization-6-001",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "\"가치망 = reward model\", \"DPO = actor-critic\"처럼 이름이 비슷한 역할을 같다고 묶는 것",
          "correct": true,
          "explanation_md": "본문이 직접 든 예시입니다. 공통 용어를 쓰지만 AlphaGo류의 정책망·가치망·탐색과 LLM의 RLHF·DPO는 서로 다른 방식으로 구현됩니다.",
          "id": "a"
        },
        {
          "body_md": "게임 AI와 LLM 정렬이 같은 목표를 공유한다고 보는 것",
          "correct": false,
          "explanation_md": "목표 공유는 맞습니다 — \"정책이 더 나은 선택을 배우게 한다\"는 공통 뼈대입니다. 문제는 구현까지 같다고 보는 것입니다.",
          "id": "b"
        },
        {
          "body_md": "MDP로 문제를 적는 것",
          "correct": false,
          "explanation_md": "MDP로 적는 것은 이 장 전체의 출발점이고 권장되는 순서입니다.",
          "id": "c"
        },
        {
          "body_md": "보상 신호를 정의하는 것",
          "correct": false,
          "explanation_md": "보상 정의는 필수 단계입니다. 경계 대상은 서로 다른 구현을 같은 것으로 뭉뚱그리는 일입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "이 절이 특별히 경계하는 잘못된 대응은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "ai-link-game-to-llm-alignment",
      "concept_tags": [
        "math.mdp",
        "math.rlhf"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "같은 네 자리(상태·행동·보상·전이)를 도메인별로 채워 보면 게임 AI와 LLM 정렬이 왜 같은 언어로 설명되는지 보입니다.",
      "id": "quiz-math-rl-preference-optimization-6-002",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "다음 토큰 선택",
          "correct": true,
          "explanation_md": "지금까지의 대화 기록이 상태이고, 다음에 어떤 토큰을 낼지가 행동입니다. 게임의 버튼, 로봇의 모터와 같은 자리입니다.",
          "id": "a"
        },
        {
          "body_md": "사람의 선호 판단",
          "correct": false,
          "explanation_md": "사람의 판단은 보상 신호를 만드는 재료이지 에이전트의 행동이 아닙니다.",
          "id": "b"
        },
        {
          "body_md": "모델의 가중치 갱신",
          "correct": false,
          "explanation_md": "가중치 갱신은 학습 과정이고, MDP의 행동은 환경 안에서의 선택입니다.",
          "id": "c"
        },
        {
          "body_md": "프롬프트 입력",
          "correct": false,
          "explanation_md": "프롬프트는 상태의 일부입니다. 에이전트가 고르는 것이 아니라 주어지는 정보입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "LLM 정렬을 MDP로 읽을 때 \"행동\"에 해당하는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.rl-preference-optimization",
      "bound_section": "ai-link-game-to-llm-alignment",
      "concept_tags": [
        "math.rlhf"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "어디까지 같고 어디서 갈라지는지를 함께 아는 것이 이 절의 목적입니다.",
      "id": "quiz-math-rl-preference-optimization-6-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "본문이 분명히 갈라 둔 지점입니다. 목표(정책이 더 나은 선택을 배우게 한다)는 공유하지만 **같은 학습 알고리즘은 아닙니다**.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. AlphaGo류는 정책망·가치망·탐색을 조합하고, LLM 정렬은 RLHF 또는 DPO를 씁니다. 공통 용어를 서로 다르게 구현합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "게임 AI와 LLM 정렬은 같은 학습 알고리즘을 사용합니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "math.transformer-math": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "attention-from-rnn-to-transformer",
      "concept_tags": [
        "math.attention",
        "math.rnn"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "어텐션은 이 두 문제에 대한 답입니다 — 마지막 벡터를 거치지 않고 필요한 토큰을 직접 보게 하면 병목과 거리 문제가 함께 풀립니다.",
      "id": "quiz-math-transformer-math-1-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "문장 전체가 마지막 고정 길이 벡터 하나에 모이고, 먼 토큰일수록 전달 경로가 길어집니다.",
          "correct": true,
          "explanation_md": "**[마지막 벡터에 압축]**이 정보 병목이고, **[멀수록 긴 전달 경로]**가 거리 문제입니다. 첫 토큰의 정보는 여러 중간 상태를 거쳐야 해서 약해지기 쉽습니다.",
          "id": "a"
        },
        {
          "body_md": "단어 순서를 반영할 수 없습니다.",
          "correct": false,
          "explanation_md": "순서를 따라가는 것은 오히려 RNN의 장점입니다. 한 토큰씩 순서대로 읽으며 기억을 갱신하는 구조 자체가 순서를 담습니다.",
          "id": "b"
        },
        {
          "body_md": "은닉 상태를 여러 개 만들 수 없습니다.",
          "correct": false,
          "explanation_md": "상태는 시점마다 만들어집니다. 문제는 개수가 아니라 마지막 하나에 모든 것이 압축된다는 점입니다.",
          "id": "c"
        },
        {
          "body_md": "긴 문장에서는 계산 자체가 불가능합니다.",
          "correct": false,
          "explanation_md": "계산은 됩니다. 다만 1번→2번→3번 순서를 지켜야 해서 GPU에서 한꺼번에 병렬 처리하기 어렵습니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "RNN이 문장을 한 토큰씩 순서대로 읽으며 은닉 상태를 갱신하는 구조에서 생기는 한계로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "attention-from-rnn-to-transformer",
      "concept_tags": [
        "math.attention"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "이 연결을 놓치면 Q·K·V와 attention 공식이 외워야 할 기호로만 남습니다. 복잡한 마법이 아니라 유사도 계산과 가중합입니다.",
      "id": "quiz-math-transformer-math-1-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "벡터끼리 닮은 정도를 재고, 그 점수대로 정보를 섞습니다.",
          "correct": true,
          "explanation_md": "query와 key의 유사도로 가중치를 만들고 value를 가중합합니다. 1장에서 배운 내적·유사도가 여기서 그대로 쓰입니다.",
          "id": "a"
        },
        {
          "body_md": "미리 정해 둔 중요 단어 사전을 참조합니다.",
          "correct": false,
          "explanation_md": "사전이 없습니다. 무엇이 중요한지는 그때그때 벡터 사이의 유사도가 정합니다.",
          "id": "b"
        },
        {
          "body_md": "문장에서 가장 자주 나오는 단어를 고릅니다.",
          "correct": false,
          "explanation_md": "빈도와 무관합니다. 지금 query와 관련이 있는지가 기준입니다.",
          "id": "c"
        },
        {
          "body_md": "가장 앞에 있는 토큰에 항상 큰 가중치를 줍니다.",
          "correct": false,
          "explanation_md": "위치가 고정된 규칙이 아닙니다. 위치 정보는 별도의 positional encoding으로 더해집니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "attention이 \"문장에서 중요한 단어를 고르는\" 원리를 이 절은 어떻게 설명할까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.transformer-math",
      "bound_section": "attention-from-rnn-to-transformer",
      "concept_tags": [
        "math.positional-encoding"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "병렬 계산을 얻은 대가로 순서를 잃었고, positional encoding이 그 자리를 메웁니다.",
      "id": "quiz-math-transformer-math-1-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "맞습니다. attention은 query와 key의 유사도만 보므로, 같은 토큰이 어디에 있든 점수가 같습니다. RNN이 순차 처리로 자연히 얻던 순서 정보를 따로 넣어 줘야 합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "유사도 계산에는 위치가 들어가지 않습니다. 그래서 순서를 구분하려면 위치 정보를 표현에 더해야 합니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "attention만으로는 토큰의 **순서**를 알 수 없어 positional encoding이 필요합니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "multi-head-attention",
      "concept_tags": [
        "math.multi-head-attention"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "\"기회를 만든다\"와 \"역할이 생긴다\"는 다른 주장입니다. 여러 head가 서로 다른 패턴을 보이는 것은 관찰이지 설계된 역할 분담이 아닙니다.",
      "id": "quiz-math-transformer-math-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "여러 표현 부분공간에서 관계를 탐색할 **기회**를 만듭니다.",
          "correct": true,
          "explanation_md": "본문이 신중하게 고른 표현입니다. 여러 투영을 두면 모델이 동일 입력의 서로 다른 성분 조합으로 여러 가중치 패턴을 만들 수 있다는 뜻입니다.",
          "id": "a"
        },
        {
          "body_md": "head마다 사람이 이름 붙일 수 있는 역할이 반드시 생깁니다.",
          "correct": false,
          "explanation_md": "본문이 명시적으로 부정한 오해입니다. 해석 가능한 역할이 생길 수도 있지만 보장되지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "attention 하나는 관계를 하나만 학습할 수 있기 때문입니다.",
          "correct": false,
          "explanation_md": "이것도 본문이 부정한 표현입니다. 하나의 attention이 하나의 관계만 담는다는 뜻이 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "계산량을 줄이기 위해서입니다.",
          "correct": false,
          "explanation_md": "$d_{model}$을 나눠 쓰므로 총 계산량은 비슷합니다. 목적은 절약이 아니라 표현의 다양성입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "multi-head attention을 두는 이유를 이 절의 표현대로 옳게 옮긴 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "multi-head-attention",
      "concept_tags": [
        "math.multi-head-attention",
        "math.shape"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "각 단계에서 토큰 수 `seq`는 유지되고 마지막 차원만 head별로 작아졌다가 Concat과 $W^O$로 복원됩니다 — shape 추적의 기준선입니다.",
      "id": "quiz-math-transformer-math-2-002",
      "item_type": "code_reading",
      "options": [
        {
          "body_md": "서로 다른 단계입니다 — 먼저 $W_i^Q, W_i^K, W_i^V$로 투영하고, 그 결과를 head 축으로 모읍니다.",
          "correct": true,
          "explanation_md": "본문이 특별히 구분한 지점입니다. 투영은 학습되는 변환이고, head 축 reshape는 그 결과를 병렬 계산하기 좋게 재배치하는 일입니다.",
          "id": "a"
        },
        {
          "body_md": "같은 연산의 다른 이름입니다.",
          "correct": false,
          "explanation_md": "섞으면 코드에서 어디가 학습되는 부분인지 놓칩니다. reshape에는 학습 파라미터가 없습니다.",
          "id": "b"
        },
        {
          "body_md": "reshape가 먼저이고 투영은 그 뒤에 head마다 따로 일어납니다.",
          "correct": false,
          "explanation_md": "순서가 반대입니다. $X$에 head별 행렬을 곱해 $d_{head}$차원 Q·K·V를 만든 뒤 head 축으로 모읍니다.",
          "id": "c"
        },
        {
          "body_md": "투영은 추론에서만, reshape는 학습에서만 일어납니다.",
          "correct": false,
          "explanation_md": "둘 다 항상 일어납니다. 학습·추론에 따라 갈리는 단계가 아닙니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "multi-head attention에서 **학습 투영**과 **head 축 reshape**의 관계로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.transformer-math",
      "bound_section": "multi-head-attention",
      "concept_tags": [
        "math.multi-head-attention"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "수식을 코드로 옮길 때 나열을 루프로 직역하면 GPU의 병렬성을 버리게 됩니다.",
      "id": "quiz-math-transformer-math-2-003",
      "item_type": "code_reading",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "실제 구현은 여러 head의 Q·K·V 점수표를 **배치 행렬곱**으로 함께 계산합니다. 수식의 나열은 표기이고 코드의 병렬 텐서는 실행 방식입니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 수식의 head 나열과 코드의 `(batch, heads, seq, d_head)` 텐서는 같은 계산의 다른 표현입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "수식에서 head를 하나씩 나열해 적는다는 것은, 코드에서도 head를 for 루프로 순서대로 계산한다는 뜻입니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "masking-and-autoregression",
      "concept_tags": [
        "math.masking"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "같은 회색 칸이라도 근거가 다릅니다 — 하나는 데이터를 맞추려고 붙인 값이고, 다른 하나는 시간 순서입니다.",
      "id": "quiz-math-transformer-math-3-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "padding mask는 의미 없는 채움 key를, causal mask는 아직 볼 수 없는 미래 key를 제외합니다.",
          "correct": true,
          "explanation_md": "둘 다 회색 칸을 만들지만 **제외하는 이유와 모양**이 다릅니다. padding은 모든 query 행에서 같은 열을, causal은 $j>i$인 삼각형을 가립니다.",
          "id": "a"
        },
        {
          "body_md": "둘은 같은 규칙이라 하나만 적용하면 됩니다.",
          "correct": false,
          "explanation_md": "실제 batch에서는 둘을 동시에 적용합니다. causal이 미래를 제외하고, padding이 채움 key를 추가로 제외합니다.",
          "id": "b"
        },
        {
          "body_md": "causal mask는 현재 위치 $j=i$도 가립니다.",
          "correct": false,
          "explanation_md": "현재 위치는 남겨 둡니다. 가리는 것은 $j>i$인 대각선 **위쪽**뿐입니다.",
          "id": "c"
        },
        {
          "body_md": "padding mask는 학습에만, causal mask는 추론에만 쓰입니다.",
          "correct": false,
          "explanation_md": "둘 다 학습·추론 양쪽에서 필요할 수 있습니다. 구분 기준은 시점이 아니라 무엇을 왜 가리는가입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "padding mask와 causal mask의 차이로 옳은 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "masking-and-autoregression",
      "concept_tags": [
        "math.masking",
        "math.softmax"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "attention 점수만 계산하면 문장 뒤쪽의 정답까지 미리 볼 수 있습니다. $-\\infty$는 그 통로를 점수 단계에서 끊습니다.",
      "id": "quiz-math-transformer-math-3-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "softmax를 지나면 그 자리의 확률이 0이 되기 때문입니다.",
          "correct": true,
          "explanation_md": "$e^{-\\infty}=0$이므로 분자가 0이 되고, 그 key는 가중합에 전혀 기여하지 못합니다. 점수 단계에서 막아 두면 정규화 이후 자연히 배제됩니다.",
          "id": "a"
        },
        {
          "body_md": "그 자리의 확률을 음수로 만들기 위해서입니다.",
          "correct": false,
          "explanation_md": "softmax 출력은 항상 0 이상입니다. 음수 확률은 나오지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "계산 속도를 높이기 위해서입니다.",
          "correct": false,
          "explanation_md": "속도가 아니라 정확성의 문제입니다. 미래 정보가 새면 학습이 정직한 다음 토큰 예측이 아니게 됩니다.",
          "id": "c"
        },
        {
          "body_md": "그 자리의 key 벡터를 0으로 만들기 위해서입니다.",
          "correct": false,
          "explanation_md": "key 벡터는 그대로입니다. 바뀌는 것은 그 key에 매겨지는 **점수**입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "마스킹된 자리에 $-\\infty$를 넣는 이유는 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "masking-and-autoregression",
      "concept_tags": [
        "math.autoregression"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "제약이 오히려 효율을 만듭니다 — 미래를 가렸기 때문에 학습에서 모든 위치를 한꺼번에 계산할 수 있습니다.",
      "id": "quiz-math-transformer-math-3-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "학습에서 여러 위치를 병렬로 계산하면서도, 추론에서는 한 개씩 생성하는 것",
          "correct": true,
          "explanation_md": "미래가 가려져 있으므로 모든 위치의 예측을 한 번에 계산해도 정답을 미리 본 것이 되지 않습니다. 그래서 학습은 병렬, 생성은 순차라는 조합이 성립합니다.",
          "id": "a"
        },
        {
          "body_md": "추론에서도 모든 토큰을 한 번에 생성하는 것",
          "correct": false,
          "explanation_md": "생성은 여전히 한 개씩입니다. 아직 만들어지지 않은 토큰을 입력으로 쓸 수 없기 때문입니다.",
          "id": "b"
        },
        {
          "body_md": "학습에서 문장을 뒤에서부터 읽는 것",
          "correct": false,
          "explanation_md": "방향을 바꾸는 장치가 아닙니다. causal mask는 앞에서 뒤로 가는 순서를 지키게 합니다.",
          "id": "c"
        },
        {
          "body_md": "padding 없이 길이가 다른 문장을 묶는 것",
          "correct": false,
          "explanation_md": "그것은 padding mask가 담당하는 별개의 문제입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "causal mask 덕분에 가능해지는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "residual-and-layer-norm",
      "concept_tags": [
        "math.residual"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "sublayer가 전체 표현을 새로 만드는 대신 \"입력에 더할 변화\"를 학습하게 된다는 것이 residual의 또 다른 효과입니다.",
      "id": "quiz-math-transformer-math-4-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "gradient가 sublayer를 반드시 통과하지 않아도 되는 우회로를 만듭니다.",
          "correct": true,
          "explanation_md": "더하기에서 생긴 직접항입니다. sublayer 경로만 통과해야 하는 구조보다 앞쪽 층까지 학습 신호를 보내기 유리합니다.",
          "id": "a"
        },
        {
          "body_md": "gradient 소실과 폭발을 완전히 없앱니다.",
          "correct": false,
          "explanation_md": "본문이 분명히 선을 그은 부분입니다. 두 항이 함께 작용하고, 실제 안정성은 가중치·깊이·정규화·최적화 설정에도 달려 있습니다.",
          "id": "b"
        },
        {
          "body_md": "입력 정보를 손실 없이 보존합니다.",
          "correct": false,
          "explanation_md": "skip path가 입력을 더하지만 최종 표현이 원본과 완전히 같다는 뜻은 아닙니다. 이것도 본문이 부정한 과장입니다.",
          "id": "c"
        },
        {
          "body_md": "각 토큰의 feature를 정규화합니다.",
          "correct": false,
          "explanation_md": "정규화는 layer norm의 일입니다. residual과 layer norm은 서로 다른 일을 하는 두 장치입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "residual 연결 $y = x + F(x)$를 미분하면 $\\partial y/\\partial x = I + \\partial F/\\partial x$입니다. 여기서 $I$가 하는 일은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "residual-and-layer-norm",
      "concept_tags": [
        "math.layer-norm"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "residual은 경로를 만들고 layer norm은 크기를 다듬습니다. 두 장치의 인과를 섞으면 코드에서 norm 위치를 잘못 읽게 됩니다.",
      "id": "quiz-math-transformer-math-4-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "한 토큰 벡터 안의 feature들",
          "correct": true,
          "explanation_md": "토큰마다 자기 feature 축에서 평균과 분산을 구해 정규화합니다. 그래서 배치 크기나 다른 토큰의 값에 영향을 받지 않습니다.",
          "id": "a"
        },
        {
          "body_md": "배치 안의 여러 샘플에 걸친 같은 feature",
          "correct": false,
          "explanation_md": "그것은 batch norm의 방식입니다. layer norm은 배치 축을 건드리지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "시퀀스 안의 모든 토큰을 합친 전체",
          "correct": false,
          "explanation_md": "토큰을 가로질러 섞지 않습니다. 각 토큰이 독립적으로 정규화됩니다.",
          "id": "c"
        },
        {
          "body_md": "attention 가중치 행렬",
          "correct": false,
          "explanation_md": "attention 가중치는 softmax가 이미 합 1로 정규화합니다. layer norm은 표현 벡터를 다룹니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "layer norm이 정규화하는 대상은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.transformer-math",
      "bound_section": "residual-and-layer-norm",
      "concept_tags": [
        "math.residual",
        "math.layer-norm"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "두 장치를 하나로 뭉뚱그리면 pre-LN·post-LN처럼 norm의 위치가 달라지는 설계 차이를 읽을 수 없게 됩니다.",
      "id": "quiz-math-transformer-math-4-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "참",
          "correct": false,
          "explanation_md": "서로 다른 일을 합니다 — residual은 입력과 gradient가 지나는 **덧셈 경로**를 만들고, layer norm은 각 토큰 벡터의 feature를 **정규화**합니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": true,
          "explanation_md": "맞습니다. 그래서 Transformer 블록은 둘을 **함께** 씁니다. 하나로 다른 하나를 대신할 수 없습니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "residual과 layer norm은 같은 문제를 해결하는 두 가지 방법이므로 둘 중 하나만 써도 됩니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "transformer-block-flow",
      "concept_tags": [
        "math.transformer-block",
        "math.residual"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "두 sublayer 모두 마지막 차원을 $d_{model}$로 되돌리므로 블록 입출력 shape은 `(batch, seq, d_model)`로 같습니다.",
      "hint_md": "첫 번째 묶음이 끝났을 때 손에 남는 값이 무엇인지 먼저 짚어 보세요.",
      "id": "quiz-math-transformer-math-5-001",
      "item_type": "code_reading",
      "options": [
        {
          "body_md": "첫 묶음의 출력 $r = x + \\mathrm{MHA}(\\mathrm{LN}(x))$",
          "correct": true,
          "explanation_md": "두 번째 sublayer는 $r$을 새 기준 입력으로 삼아 $y = r + \\mathrm{FFN}(\\mathrm{LN}(r))$를 만듭니다. 기준이 첫 묶음에서는 $x$, 둘째에서는 $r$입니다.",
          "id": "a"
        },
        {
          "body_md": "원래 입력 $x$",
          "correct": false,
          "explanation_md": "이것이 본문이 경고한 오해입니다. 코드의 `x = x + ...` 두 줄이 같은 값을 재사용한다고 읽으면 안 됩니다 — 첫 줄에서 `x`가 이미 갱신됩니다.",
          "id": "b"
        },
        {
          "body_md": "$\\mathrm{LN}(x)$",
          "correct": false,
          "explanation_md": "정규화된 값은 sublayer의 **입력**으로만 쓰이고 residual의 기준이 되지 않습니다. 그것이 pre-LN의 요점입니다.",
          "id": "c"
        },
        {
          "body_md": "FFN의 출력 자체",
          "correct": false,
          "explanation_md": "FFN 출력은 더해지는 쪽이지 기준이 아닙니다. 기준은 그 앞까지 누적된 표현입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "pre-LN decoder 블록에서 **두 번째** residual이 더하는 기준 입력은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "transformer-block-flow",
      "concept_tags": [
        "math.ffn"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "attention은 토큰 사이를 잇고 FFN은 토큰 안을 바꿉니다. 이 분업이 Transformer 블록의 뼈대입니다.",
      "id": "quiz-math-transformer-math-5-002",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "토큰끼리 정보를 섞지 않고, 같은 MLP를 각 토큰에 독립적으로 적용합니다.",
          "correct": true,
          "explanation_md": "정보를 섞는 일은 attention이 담당하고, FFN은 각 토큰의 표현을 그 자리에서 변환합니다. 두 sublayer의 역할이 이렇게 나뉩니다.",
          "id": "a"
        },
        {
          "body_md": "토큰마다 다른 가중치를 사용합니다.",
          "correct": false,
          "explanation_md": "가중치는 모든 토큰이 공유합니다. 독립적인 것은 가중치가 아니라 적용 대상입니다.",
          "id": "b"
        },
        {
          "body_md": "출력 차원이 $d_{model}$과 달라집니다.",
          "correct": false,
          "explanation_md": "내부에서 $d_{ff}$로 넓어졌다가 다시 $d_{model}$로 돌아옵니다. 블록 경계에서는 shape이 유지됩니다.",
          "id": "c"
        },
        {
          "body_md": "residual 연결이 붙지 않습니다.",
          "correct": false,
          "explanation_md": "FFN 주위에도 residual이 붙습니다 — 그것이 블록의 두 번째 residual 묶음입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "Transformer 블록의 FFN이 attention과 다른 점은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "transformer-block-flow",
      "concept_tags": [
        "math.transformer-block"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "블록 하나를 정확히 읽으면 세 계열의 차이는 \"누가 누구를 보는가\"로 정리됩니다.",
      "id": "quiz-math-transformer-math-5-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "같은 연산들을 서로 다른 attention 연결로 조합한다는 점",
          "correct": true,
          "explanation_md": "attention·residual·layer norm·FFN이라는 부품은 공유하고, 무엇이 무엇을 볼 수 있는지가 갈립니다. 그래서 세 계열을 attention 연결로 비교합니다.",
          "id": "a"
        },
        {
          "body_md": "서로 다른 손실 함수를 쓴다는 점",
          "correct": false,
          "explanation_md": "학습 목표가 다르기는 하지만, 이 절이 비교의 기준으로 삼은 것은 attention 연결 구조입니다.",
          "id": "b"
        },
        {
          "body_md": "layer norm의 유무",
          "correct": false,
          "explanation_md": "세 계열 모두 layer norm을 씁니다. 위치 차이(pre/post)는 있어도 계열을 가르는 기준은 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "블록의 개수",
          "correct": false,
          "explanation_md": "깊이는 모델마다 다르지만 계열을 정의하지 않습니다. 같은 계열 안에서도 층 수는 제각각입니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "decoder-only LLM·encoder-only 표현 모델·encoder-decoder 번역 모델의 차이를 만드는 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "ai-link-llm-vit-recsys-graph",
      "concept_tags": [
        "math.attention"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "8.5에서 조립한 블록은 입력 단위와 attention 연결을 바꾸어 네 분야의 구성 요소로 재사용됩니다.",
      "id": "quiz-math-transformer-math-6-001",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "query가 허용된 후보에 점수를 매기고, 정규화한 뒤, 후보 value를 가중합합니다.",
          "correct": true,
          "explanation_md": "공유하는 것은 수식 한 줄이 아니라 이 계산 골격입니다. 점수 함수와 허용 후보 집합은 도메인·모델에 따라 달라질 수 있습니다.",
          "id": "a"
        },
        {
          "body_md": "네 분야 모두 $QK^T/\\sqrt{d_k}$를 한 글자도 다르지 않게 씁니다.",
          "correct": false,
          "explanation_md": "본문이 부정한 부분입니다. graph attention은 additive score, edge feature, 관계별 파라미터를 쓸 수 있습니다.",
          "id": "b"
        },
        {
          "body_md": "네 분야 모두 causal mask를 사용합니다.",
          "correct": false,
          "explanation_md": "허용 후보 집합이 도메인마다 다릅니다. 그래프에서는 연결된 이웃이, ViT에서는 다른 patch가 후보입니다.",
          "id": "c"
        },
        {
          "body_md": "네 분야 모두 token이 단어입니다.",
          "correct": false,
          "explanation_md": "token의 정체가 갈립니다 — text token, image patch, item, node입니다. 이 대응을 놓치면 수식 모양만 외우게 됩니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "LLM·ViT·순차 추천·그래프가 공유하는 **골격**을 옳게 서술한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "math.transformer-math",
      "bound_section": "ai-link-llm-vit-recsys-graph",
      "concept_tags": [
        "math.attention"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "attention 가중치는 해석의 실마리이지 증거가 아닙니다. 관찰의 범위를 넘겨 읽지 않는 태도가 이 절 전체에 깔려 있습니다.",
      "id": "quiz-math-transformer-math-6-002",
      "item_type": "data_eval_judgment",
      "options": [
        {
          "body_md": "이 fixture에서 한 query 행을 어떻게 읽는지 보여 주는 예시까지입니다.",
          "correct": true,
          "explanation_md": "본문이 못 박은 범위입니다. LLM의 문맥 처리는 여러 head와 여러 층의 표현 변환이 함께 만든 결과이므로, 한 head의 큰 가중치 하나를 모델의 \"이해\"라고 단정할 수 없습니다.",
          "id": "a"
        },
        {
          "body_md": "모델이 그 대명사의 지시 대상을 이해했다는 것까지입니다.",
          "correct": false,
          "explanation_md": "가중치 하나가 이해의 증거가 되지는 않습니다. 이런 예시는 대개 학습된 실제 모델이 아니라 읽는 법을 보여 주는 고정 fixture입니다.",
          "id": "b"
        },
        {
          "body_md": "그 head가 대명사 해결 전담 head라는 것까지입니다.",
          "correct": false,
          "explanation_md": "head마다 사람이 이름 붙일 수 있는 역할이 반드시 생기지는 않습니다(8.2). 한 사례에서 전담 역할을 결론지을 수 없습니다.",
          "id": "c"
        },
        {
          "body_md": "다른 문장에서도 같은 패턴이 나타난다는 것까지입니다.",
          "correct": false,
          "explanation_md": "한 fixture의 관찰을 일반화하려면 여러 입력에서의 체계적 검증이 필요합니다.",
          "id": "d"
        }
      ],
      "status": "published",
      "stem_md": "어떤 head에서 대명사가 특정 명사에 큰 attention 가중치를 준 것을 발견했습니다. 이 관찰로 주장할 수 있는 범위는 어디까지일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "math.transformer-math",
      "bound_section": "ai-link-llm-vit-recsys-graph",
      "concept_tags": [
        "math.attention"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "무엇이 token인가를 바꾸면 같은 골격이 다른 분야로 옮겨 갑니다 — text token, image patch, item, node가 그 자리에 들어갑니다.",
      "id": "quiz-math-transformer-math-6-003",
      "item_type": "math_model_link",
      "options": [
        {
          "body_md": "참",
          "correct": true,
          "explanation_md": "맞습니다. 이미지를 격자로 잘라 각 패치를 하나의 token처럼 다루고, 2D 위치 정보를 붙여 패치 사이 관계를 attention으로 읽습니다.",
          "id": "o"
        },
        {
          "body_md": "거짓",
          "correct": false,
          "explanation_md": "픽셀 하나하나를 token으로 쓰면 시퀀스가 지나치게 길어집니다. 패치 단위로 묶는 것이 ViT의 출발점입니다.",
          "id": "x"
        }
      ],
      "status": "published",
      "stem_md": "ViT에서 attention의 \"token\"에 해당하는 것은 이미지의 **패치**입니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "mlops.capstone-full-cycle": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "mlops.capstone-full-cycle",
      "bound_section": "full-cycle",
      "concept_tags": [
        "mlops.offline-online-gap",
        "mlops.training-serving-skew",
        "mlops.online-evaluation"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "풀 사이클의 마지막 판단은 대개 이 형태입니다 — **오프라인은 좋은데 온라인은 나쁘다.** 격차를 만드는 원인은 앞 장들에 흩어져 있습니다. 학습 때 쓴 전처리를 서빙에서 재사용하지 않았거나(4장), 예측 시점에는 존재하지 않는 값을 피처로 썼거나, 평가 분할이 시간 순서를 무시해 미래 정보가 새어 들어갔거나, 온라인 트래픽이 평가 데이터와 다른 분포일 수 있습니다. 그래서 다음 행동은 재학습이 아니라 **경로를 단계로 나눠 어디서 갈라졌는지 특정하는 절차**입니다.",
      "id": "quiz-mlops-capstone-full-cycle-1-020",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "오프라인과 온라인이 갈린 지점을 학습→서빙 경로 순서로 좁히고 싶어. 전처리 재사용·피처의 시점 존재성·분할 순서를 무엇으로 확인할지 정리해줘.",
          "correct": true,
          "explanation_md": "오프라인·온라인 격차는 **한 원인의 이름이 아니라 여러 원인이 모이는 증상**입니다. 학습에서 서빙까지의 경로를 단계로 나누고 단계마다 확인할 데이터를 정하면, 코드를 고치기 전에 어느 단계에서 갈라졌는지를 특정할 수 있습니다.",
          "id": "a"
        },
        {
          "body_md": "성능이 부족하니 학습 데이터를 더 모아 재학습하는 계획과, 수집 항목·라벨링 기준·재학습 주기를 포함한 실행 로드맵을 짜줘.",
          "correct": false,
          "explanation_md": "오프라인에서 $0.91$이 나왔다는 사실이 **모델은 배울 것을 배웠다**고 말하고 있습니다. 데이터를 더 모아도 학습과 서빙 사이에서 벌어진 어긋남은 그대로 남아, 새 모델도 같은 격차를 보입니다.",
          "id": "b"
        },
        {
          "body_md": "온라인 지표가 오프라인과 비슷해 보이도록 판정 임계값을 어디로 옮길지, 그 근거와 영향 범위를 함께 정리해줘.",
          "correct": false,
          "explanation_md": "숫자를 맞추는 요청이지 원인을 찾는 요청이 아닙니다. 임계값 조정은 정밀도와 재현율의 균형을 옮길 뿐이라, 순위 자체가 무너진 상황이라면 지표만 가려지고 사용자가 겪는 품질은 그대로입니다.",
          "id": "c"
        },
        {
          "body_md": "서빙 코드에 응답 캐시와 배치 처리를 붙여 처리량을 더 올리고, 캐시 만료 정책과 부하 테스트 계획, 모니터링 항목까지 포함한 수정안을 만들어줘.",
          "correct": false,
          "explanation_md": "지연은 이미 목표 안이라고 했으므로 **문제와 무관한 개선**입니다. 게다가 캐시는 오래된 예측을 재사용해 성능 문제를 더 흐리게 만들어, 원인 추적을 어렵게 합니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "학습 → 실험 추적 → 서빙 → 관측까지 한 바퀴를 돌렸습니다. 오프라인 평가에서 AUC $0.91$이던 모델이 **서빙 후 실측 성능은 눈에 띄게 낮습니다**. 컨테이너는 정상이고 에러 로그도 없으며 지연도 목표 안입니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "mlops.docker-reproducibility": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "mlops.docker-reproducibility",
      "bound_section": "container-packaging",
      "concept_tags": [
        "mlops.containerization",
        "mlops.model-loading"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "**입력을 바꿔도 출력이 변하지 않는다**는 증상은 성능 문제가 아니라 **연결 끊김**의 신호입니다. 컨테이너에서 흔한 원인은 이미지에 초기 가중치나 더미 파일이 들어간 경우, 전처리기가 서빙에서 새로 만들어져 한 건짜리 입력을 상수로 만드는 경우, 요청 스키마가 정의되지 않은 필드를 조용히 버리는 경우입니다. 셋 다 에러를 남기지 않으므로 로그를 더 보는 대신 **경로를 나눠 값을 직접 확인**하는 절차가 필요합니다.",
      "id": "quiz-mlops-docker-reproducibility-1-008",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "예측이 이상하니 최신 데이터로 다시 학습하고, 검증 지표가 회복되면 새 이미지를 굽고 배포까지 도는 재학습·재배포 파이프라인을 짜줘.",
          "correct": false,
          "explanation_md": "같은 모델이 학습 환경에서는 다양한 값을 냈다면 문제는 모델이 아니라 **컨테이너 안에서 벌어지는 일**입니다. 가장 비싼 대응이면서 원인은 그대로 남아, 새로 구운 이미지도 똑같이 0.5를 낼 가능성이 높습니다.",
          "id": "a"
        },
        {
          "body_md": "컨테이너 CPU·메모리 한도를 올리고 워커 수를 늘린 뒤, 부하 테스트로 응답이 정상으로 돌아오는지 확인하는 설정 변경안을 만들어줘.",
          "correct": false,
          "explanation_md": "자원 부족은 지연 증가나 OOM 종료로 나타나지 **모든 응답이 같은 값이 되는** 증상을 만들지 않습니다. 증상과 가설이 인과로 이어지지 않아, 설정을 바꿔도 관측이 달라지지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "입력이 모델에 닿기까지 요청 파싱·전처리·모델 세 지점에서 각각 무슨 값이 흐르는지 확인하고 싶어. 지점별로 찍어 볼 값과 판정 기준을 정해줘.",
          "correct": true,
          "explanation_md": "출력이 입력에 반응하지 않는다는 것은 **어딘가에서 입력이 끊겼다**는 뜻입니다. 경로를 세 지점으로 나누고 각 지점의 값을 확인하면, 코드를 고치기 전에 끊긴 지점 하나를 특정할 수 있습니다.",
          "id": "c"
        },
        {
          "body_md": "같은 값이 나오는 건 응답 캐시가 재사용되기 때문이니, 캐시 설정에서 확인할 항목과 끄고 검증하는 순서, 이후 적용할 만료 정책까지 정해줘.",
          "correct": false,
          "explanation_md": "정답과 같은 \"정해줘\" 형태이지만 **원인을 미리 단정하고 그 단정 안에서만 절차를 세웠습니다**. 캐시가 원인인지는 서로 다른 입력 두 건을 보내 보면 한 번에 확인되는데, 그 확인을 건너뛰면 캐시가 원인이 아닐 때 증상은 그대로 남고 다음 가설로 넘어갈 근거도 사라집니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "추론 컨테이너가 정상적으로 뜨고 헬스 체크도 통과합니다. 그런데 **어떤 입력을 넣어도 응답 점수가 0.5로 똑같이** 나옵니다. 로그에는 에러가 하나도 없습니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "mlops.docker-reproducibility",
      "block_placement": {
        "block_split": {
          "blocks": [
            "x = bundle[\"scaler\"].transform([features])"
          ]
        },
        "distractors": [
          "x = StandardScaler().fit_transform([features])",
          "x = bundle[\"scaler\"].fit_transform([features])"
        ],
        "full_solution": "x = bundle[\"scaler\"].transform([features])\nscore = bundle[\"model\"].predict_proba(x)[0][1]",
        "slots": [
          {
            "answer": "x = bundle[\"scaler\"].transform([features])",
            "id": "s1"
          }
        ]
      },
      "bound_section": "training-serving-gap",
      "concept_tags": [
        "mlops.training-serving-skew",
        "mlops.reproducibility"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "`fit_transform`은 **주어진 데이터로 기준을 새로 만든 뒤** 변환합니다. 서빙에는 요청 한 건뿐이므로 그 한 건이 평균이 되어 변환 결과가 전부 0으로 뭉개지고, 모델은 학습 때 본 적 없는 입력을 받습니다. 학습·서빙 스큐는 이렇게 **에러 없이 성능만 깎아 먹는** 형태라 컨테이너 로그로는 잡히지 않습니다. 서빙에서는 학습 때 `fit`한 전처리기를 파일에서 불러와 `transform`만 호출해야 하며, 번들에서 꺼낸 전처리기에 다시 `fit_transform`을 부르는 두 번째 오답 블록도 결과는 똑같이 망가집니다.",
      "hint_md": "학습 때 정해진 기준과 서빙에서 새로 만든 기준 중, 모델이 본 적 있는 쪽은 어느 쪽일까요?",
      "id": "quiz-mlops-docker-reproducibility-3-009",
      "item_type": "ai_code_verification",
      "options": [],
      "status": "draft",
      "stem_md": "AI가 서빙 컨테이너의 예측 코드를 아래처럼 작성했습니다. 실행은 되고 에러도 없지만 **오프라인 평가보다 실제 성능이 뚜렷이 낮습니다**. 학습 때 쓴 전처리를 그대로 재사용하도록 빈칸에 블록을 배치해 보세요. (`bundle`은 모듈 최상단에서 `joblib.load`로 읽어 둔 모델·전처리기 번들입니다.)",
      "stimulus": {
        "code": "scaler = StandardScaler()\nx = scaler.fit_transform([features])\nscore = model.predict_proba(x)[0][1]",
        "intentional_error": true,
        "language": "python"
      },
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "mlops.experiment-tracking": [
    {
      "answer_format": "block_placement",
      "binds_lesson": "mlops.experiment-tracking",
      "block_placement": {
        "block_split": {
          "blocks": [
            "mlflow.log_params({\"max_depth\": 8, \"n_estimators\": 300})",
            "mlflow.sklearn.log_model(model, artifact_path=\"model\")"
          ]
        },
        "distractors": [
          "mlflow.set_tag(\"params\", {\"max_depth\": 8, \"n_estimators\": 300})",
          "joblib.dump(model, \"model.joblib\")"
        ],
        "full_solution": "with mlflow.start_run(run_name=\"rf-depth-tuning\"):\n    mlflow.log_params({\"max_depth\": 8, \"n_estimators\": 300})\n    model.fit(X_train, y_train)\n    mlflow.log_metric(\"val_auc\", roc_auc_score(y_val, model.predict_proba(X_val)[:, 1]))\n    mlflow.sklearn.log_model(model, artifact_path=\"model\")",
        "slots": [
          {
            "answer": "mlflow.log_params({\"max_depth\": 8, \"n_estimators\": 300})",
            "id": "s1"
          },
          {
            "answer": "mlflow.sklearn.log_model(model, artifact_path=\"model\")",
            "id": "s2"
          }
        ]
      },
      "bound_section": "experiment-tracking",
      "concept_tags": [
        "mlops.experiment-tracking",
        "mlops.model-lineage"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "실험 추적의 핵심은 **설정·지표·결과물을 하나의 run에 묶는 것**입니다. 셋 중 하나라도 밖으로 새면 계보가 끊깁니다. 오답 블록은 둘 다 \"실행은 되는데 나중에 비교가 안 되는\" 형태입니다 — 하이퍼파라미터를 `set_tag`로 남기면 값 전체가 **하나의 문자열 덩어리**로 들어가 run 목록에 `max_depth`·`n_estimators` 같은 키별 컬럼이 생기지 않습니다. `log_params`는 키마다 컬럼을 만들어 스무 번의 실행을 나란히 놓고 볼 수 있게 하는데 태그 하나에 뭉뚱그리면 어떤 축으로도 정렬·비교할 수 없고, 모델을 실행 디렉토리에 `joblib.dump`로 떨어뜨리면 파일은 남지만 **어느 run에서 나왔는지**가 사라져 두 달 뒤 계보를 되짚을 수 없습니다.",
      "hint_md": "두 달 뒤 이 모델을 보고 \"어떤 설정에서 나왔고 어느 파일이 결과물인가\"에 답하려면, run 안에 무엇이 남아 있어야 할까요?",
      "id": "quiz-mlops-experiment-tracking-1-010",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "하이퍼파라미터를 바꿔 가며 스무 번쯤 학습을 돌릴 예정입니다. 나중에 \"어떤 설정에서 나온 모델인지\"를 되짚을 수 있도록 실험 하나를 통째로 기록하려 합니다. 빈칸에 들어갈 블록을 배치해 보세요.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "mlops.experiment-tracking",
      "bound_section": "model-registry",
      "concept_tags": [
        "mlops.model-registry",
        "mlops.model-lineage"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "세 반론은 전부 실무에서 실제로 나오고, 각각 계보의 **일부**를 정확히 담습니다 — A는 생성 시점과 코드를, B는 설정과 지표를, C는 실행 환경까지 통째로. 그런데 셋 중 어느 것도 \"지금 프로덕션인 버전은 무엇이고 그 앞은 무엇이었나\"에는 답하지 못합니다. 파일명은 규칙을 지킬 때만 유지되는 문자열이라 무엇이 배포됐는지 가리키지 못하고, run은 \"무엇을 시도했나\"의 기록이라 수백 개 중 어느 것이 서비스 중인지 알 수 없으며, 이미지 태그는 모델과 코드를 한 몸으로 묶어 모델만 되돌리는 일을 막습니다. 레지스트리가 파일 보관소가 아니라 **상태 포인터를 유지하는 장치**인 이유가 여기 있고, 그래서 롤백·감사·단계적 승격이 가능해집니다.",
      "id": "quiz-mlops-experiment-tracking-2-011",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "모델 파일이 언제 어떤 코드 커밋에서 만들어졌는지를 나중에 되짚을 수 있게 해 주는 생성 시점 기록",
          "correct": false,
          "explanation_md": "이건 **셋 중 둘이 이미 가진 것**입니다. A는 파일명에 박아 둔 날짜·커밋 해시로, B는 run에 남은 실행 메타데이터로 생성 시점을 되짚을 수 있습니다. 세 반론이 **공통으로** 놓치는 것을 찾아야 합니다.",
          "id": "a"
        },
        {
          "body_md": "지금 프로덕션에 떠 있는 버전이 무엇이고 직전 버전은 무엇이었는지를 가리키는 상태 포인터",
          "correct": true,
          "explanation_md": "셋 다 \"무엇이 만들어졌는가\"는 기록하지만 \"**지금 무엇이 쓰이고 있는가**\"는 어디에도 없습니다. 이 포인터가 있어야 성능이 떨어졌을 때 되돌릴 대상을 정할 수 있습니다.",
          "id": "b"
        },
        {
          "body_md": "학습에 쓴 하이퍼파라미터와 검증 지표를 실험끼리 나란히 놓고 비교할 수 있는 값의 묶음",
          "correct": false,
          "explanation_md": "B가 정확히 이걸 위해 있는 도구입니다. MLflow run은 설정과 지표를 키별로 남겨 실험 간 비교를 가능하게 합니다. 레지스트리가 채우는 빈자리는 여기가 아닙니다.",
          "id": "c"
        },
        {
          "body_md": "팀 누구나 같은 모델 파일을 같은 경로에서 내려받을 수 있는 공용 저장 위치",
          "correct": false,
          "explanation_md": "C의 이미지 레지스트리가 이미 제공하는 것입니다. 이미지를 태그로 받아 가면 팀 누구나 같은 모델을 같은 경로에서 내려받습니다. 저장 위치가 없어서 겪는 문제였다면 세 반론 중 어느 하나로도 해결됐을 것입니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "모델 레지스트리를 도입하자는 제안에 세 가지 반론이 나왔습니다.\n\n- **A** — \"학습 스크립트가 모델 파일명에 날짜와 커밋 해시를 넣어 저장하니, 계보는 이미 파일명에 적혀 있습니다.\"\n- **B** — \"MLflow로 모든 실험을 추적하고 있어 run마다 설정·지표·아티팩트가 남아 있습니다.\"\n- **C** — \"모델을 컨테이너 이미지에 넣어 굽고 이미지 태그로 버전을 관리하고 있습니다.\"\n\n세 방식은 각각 계보의 일부를 실제로 담고 있습니다. **셋 다 담지 못하는 것**은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "mlops.fastapi-serving": [
    {
      "answer_format": "block_placement",
      "binds_lesson": "mlops.fastapi-serving",
      "block_placement": {
        "block_split": {
          "blocks": [
            "bundle = joblib.load(\"artifacts/model.joblib\")",
            "@app.post(\"/predict\")",
            "return {\"score\": float(bundle[\"model\"].predict_proba(x)[0][1])}"
          ]
        },
        "distractors": [
          "bundle = pickle.load(\"artifacts/model.joblib\")",
          "@app.get(\"/predict\")",
          "return {\"score\": bundle[\"model\"].predict(x)}"
        ],
        "full_solution": "import joblib\nfrom fastapi import FastAPI\n\napp = FastAPI()\nbundle = joblib.load(\"artifacts/model.joblib\")\n\n@app.post(\"/predict\")\ndef predict(features: list[float]):\n    x = bundle[\"scaler\"].transform([features])\n    return {\"score\": float(bundle[\"model\"].predict_proba(x)[0][1])}",
        "slots": [
          {
            "answer": "bundle = joblib.load(\"artifacts/model.joblib\")",
            "id": "s1"
          },
          {
            "answer": "@app.post(\"/predict\")",
            "id": "s2"
          },
          {
            "answer": "return {\"score\": float(bundle[\"model\"].predict_proba(x)[0][1])}",
            "id": "s3"
          }
        ]
      },
      "bound_section": "inference-api-structure",
      "concept_tags": [
        "mlops.inference-api",
        "mlops.model-loading"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "추론 API의 골격은 세 가지를 지킵니다. ① **모델 로딩은 모듈 최상단에 한 번** — 요청 핸들러 안에 두면 요청마다 디스크를 읽어 지연이 통째로 늘어납니다. 오답 블록 `pickle.load(\"artifacts/model.joblib\")`은 파일 객체 대신 경로 문자열을 넘긴 형태라 그 자리에서 바로 실패합니다. ② **예측은 `POST`** — `@app.get`으로 바꿔도 FastAPI는 이 시그니처를 요청 본문으로 파싱하므로 로컬 테스트는 통과합니다. 문제는 그다음입니다. 프록시·CDN·일부 HTTP 클라이언트는 `GET` 요청의 본문을 보장하지 않고 버리며, 생성되는 OpenAPI 문서에는 `requestBody`가 달린 `GET`이 남아 클라이언트 코드 생성기와 API 게이트웨이가 이를 처리하지 못합니다. **로컬에서만 맞는 코드**입니다. ③ **확률을 반환** — `predict()`가 주는 라벨을 그대로 내보내면 운영 중에 임계값을 조정할 수 없고, numpy 타입이라 JSON 직렬화에서도 걸립니다.",
      "hint_md": "운영 중에 판정 기준(임계값)을 바꿔야 하는 날이 옵니다. 그때 서버가 이미 라벨을 확정해서 보내고 있었다면 무엇을 할 수 있을까요?",
      "id": "quiz-mlops-fastapi-serving-1-005",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "학습이 끝난 모델과 전처리기를 묶어 저장한 `artifacts/model.joblib`을 FastAPI 추론 서버로 감싸려 합니다. 아래 골격의 빈칸에 들어갈 블록을 배치해 보세요. 모델은 **요청마다가 아니라 프로세스가 뜰 때 한 번** 읽어야 합니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "mlops.fastapi-serving",
      "block_placement": {
        "block_split": {
          "blocks": [
            "joblib.dump({\"model\": model, \"scaler\": scaler}, \"artifacts/model.joblib\")"
          ]
        },
        "distractors": [
          "joblib.dump(model, \"artifacts/model.joblib\")",
          "joblib.dump({\"model\": model, \"mean\": X_train.mean(), \"std\": X_train.std()}, \"artifacts/model.joblib\")"
        ],
        "full_solution": "import joblib\n\njoblib.dump({\"model\": model, \"scaler\": scaler}, \"artifacts/model.joblib\")",
        "slots": [
          {
            "answer": "joblib.dump({\"model\": model, \"scaler\": scaler}, \"artifacts/model.joblib\")",
            "id": "s1"
          }
        ]
      },
      "bound_section": "serialization-model-to-file",
      "concept_tags": [
        "mlops.model-serialization",
        "mlops.training-serving-skew"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "직렬화에서 저장해야 하는 것은 **예측을 재현하는 데 필요한 전부**입니다. 모델만 저장하면 서빙 쪽에서 전처리기를 새로 만들게 되고, 그 순간 학습 때와 다른 스케일이 모델에 들어갑니다 — 에러도 나지 않고 결과만 조용히 틀리는 학습·서빙 스큐의 전형입니다. 통계값(`mean`·`std`)만 따로 저장하는 두 번째 오답 블록은 한 걸음 나아간 것 같지만, **저장하는 순간 이미 값이 어긋납니다**. pandas의 `.std()`는 표본 표준편차(`ddof=1`)를 주는데 `StandardScaler`가 학습 때 실제로 쓴 `scale_`은 모표준편차(`ddof=0`)입니다 — 같은 데이터에서도 두 값이 다르므로(평균은 일치합니다) 서빙은 학습과 미세하게 다른 스케일로 변환하게 됩니다. 에러 없이 성능만 조용히 깎이는 스큐가 바로 여기서 시작됩니다. 게다가 범주형 인코더처럼 평균·표준편차로는 표현되지 않는 변환은 아예 담기지도 않습니다. **변환 규칙을 숫자로 옮겨 적지 말고 규칙 객체 자체를 저장하는 것**이 원칙입니다.",
      "hint_md": "서빙 컨테이너가 이 파일 하나만 받는다고 해 봅시다. 학습 때의 예측을 그대로 재현하려면 무엇이 함께 들어 있어야 할까요?",
      "id": "quiz-mlops-fastapi-serving-2-006",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "학습이 끝났습니다. 서빙 컨테이너가 **학습 때와 똑같이** 예측할 수 있도록 결과물을 파일로 저장하려 합니다. 빈칸에 들어갈 블록을 배치해 보세요.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "block_placement",
      "binds_lesson": "mlops.fastapi-serving",
      "block_placement": {
        "block_split": {
          "blocks": [
            "extra = await client.get(FEATURE_URL, timeout=2)",
            "score = await run_in_threadpool(model.predict_proba, [features + extra.json()[\"v\"]])"
          ]
        },
        "distractors": [
          "extra = requests.get(FEATURE_URL, timeout=2)",
          "score = model.predict_proba([features + extra.json()[\"v\"]])"
        ],
        "full_solution": "@app.post(\"/predict\")\nasync def predict(features: list[float]):\n    extra = await client.get(FEATURE_URL, timeout=2)\n    score = await run_in_threadpool(model.predict_proba, [features + extra.json()[\"v\"]])\n    return {\"score\": float(score[0][1])}",
        "slots": [
          {
            "answer": "extra = await client.get(FEATURE_URL, timeout=2)",
            "id": "s1"
          },
          {
            "answer": "score = await run_in_threadpool(model.predict_proba, [features + extra.json()[\"v\"]])",
            "id": "s2"
          }
        ]
      },
      "bound_section": "async-processing",
      "concept_tags": [
        "mlops.async-serving",
        "mlops.event-loop-blocking"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "`async def` 핸들러는 **이벤트 루프 하나를 여러 요청이 나눠 쓰는** 구조입니다. 그 안에서 `requests.get`처럼 동기 블로킹 호출을 하면 기다리는 동안 루프 전체가 멈춰 다른 요청이 줄을 섭니다. 요청 하나만 보내는 로컬 테스트에서는 절대 드러나지 않고, 동시 요청이 붙는 순간에만 나타나는 것이 이 결함의 성질입니다. 네트워크 호출은 비동기 클라이언트로 `await`하고, CPU를 붙잡는 추론 호출은 `run_in_threadpool`로 스레드에 넘겨 루프를 비워 줍니다.",
      "hint_md": "요청 하나만 보낼 때는 멀쩡한데 여러 개가 동시에 오면 무너집니다. 기다리는 동안 이 함수가 무엇을 붙잡고 있는지 생각해 보세요.",
      "id": "quiz-mlops-fastapi-serving-3-007",
      "item_type": "ai_code_verification",
      "options": [],
      "status": "draft",
      "stem_md": "AI가 아래 추론 핸들러를 작성했습니다. 문법 오류는 없고 로컬에서 요청 하나를 보내면 정상 응답합니다. 그런데 동시 요청이 늘자 **모든 요청의 지연이 함께 무너집니다**. 문제를 없앤 코드가 되도록 빈칸에 블록을 배치해 보세요. (`client`는 모듈 최상단에 만들어 둔 `httpx.AsyncClient`입니다.)",
      "stimulus": {
        "code": "@app.post(\"/predict\")\nasync def predict(features: list[float]):\n    extra = requests.get(FEATURE_URL, timeout=2)\n    score = model.predict_proba([features + extra.json()[\"v\"]])\n    return {\"score\": float(score[0][1])}",
        "intentional_error": true,
        "language": "python"
      },
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "mlops.git-cli-collab": [
    {
      "answer_format": "true_false",
      "binds_lesson": "mlops.git-cli-collab",
      "bound_section": "branch-and-pr",
      "concept_tags": [
        "mlops.branch-and-pr",
        "mlops.git-workflow"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "브랜치와 PR은 **테스트를 돌리기 위한 장치가 아니라 변경을 다룰 수 있는 단위로 묶는 장치**입니다. 운영 중 문제가 생겼을 때 \"어떤 변경을 되돌릴 것인가\"라는 질문에 답할 수 있는지가 갈리며, AI가 쓴 코드가 늘어날수록 사람이 가정을 되묻는 지점은 줄이는 게 아니라 늘려야 합니다.",
      "id": "quiz-mlops-git-cli-collab-3-003",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "맞습니다",
          "correct": false,
          "explanation_md": "PR이 만들어 주는 것은 테스트 결과만이 아닙니다. 테스트가 통과해도 **가정이 틀린 코드**는 그대로 통과합니다 — 입력 스키마, 모델 파일 경로, 전처리 재사용 여부처럼 테스트가 다루지 않는 전제가 여기에 해당합니다.",
          "id": "o"
        },
        {
          "body_md": "틀립니다",
          "correct": true,
          "explanation_md": "PR은 ① 사람이 가정을 되묻는 리뷰 지점, ② 문제가 생겼을 때 통째로 되돌릴 변경 단위, ③ \"이번 배포에 무엇이 들어갔는가\"를 추적할 기록을 함께 만듭니다. `main` 직접 커밋은 이 셋을 모두 잃습니다.",
          "id": "x"
        }
      ],
      "status": "draft",
      "stem_md": "다음 설명이 맞는지 판단해 보세요.\n\n> CI가 자동으로 테스트를 돌려 주므로, 팀이 작을 때는 `main`에 직접 커밋하는 것과 브랜치를 파서 PR을 여는 것이 실질적으로 같습니다.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "mlops.git-cli-collab",
      "bound_section": "ai-code-review-pr",
      "concept_tags": [
        "mlops.ai-code-review",
        "mlops.branch-and-pr"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "AI가 쓴 코드의 위험은 문법 오류가 아니라 **말없이 세워 둔 전제**에 있습니다. 테스트는 같은 전제 위에서 작성되므로 전제가 틀려도 초록불이 켜지고, 커버리지를 늘려도 초록불의 개수만 늘어납니다. 그래서 리뷰의 첫 질문은 \"이 코드가 맞는가\"가 아니라 \"이 코드는 무엇이 참이라고 믿고 있으며, 우리 환경에서 그게 참인가\"입니다.",
      "id": "quiz-mlops-git-cli-collab-5-004",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "변수명·타입 힌트·docstring이 팀 컨벤션을 따르는지 파일을 처음부터 끝까지 훑고, 어긋난 자리를 모아 한꺼번에 지적해 정리하도록 요청합니다.",
          "correct": false,
          "explanation_md": "스타일은 린터와 포매터가 자동으로 잡는 영역입니다. 사람의 리뷰 시간을 여기 쓰면 정작 자동화가 잡지 못하는 것을 놓칩니다. 우선순위의 문제이지 하지 말라는 뜻은 아닙니다.",
          "id": "a"
        },
        {
          "body_md": "테스트가 통과했더라도 줄·분기 커버리지가 충분한지 재보고, 예외 케이스가 빠진 자리를 짚어 테스트를 더 요구합니다.",
          "correct": false,
          "explanation_md": "합리적인 요구이지만 **같은 전제 위에서 테스트를 늘리는 일**입니다. 전처리를 재사용한다고 잘못 가정한 코드는 그 가정 위에서 케이스를 아무리 늘려도 계속 통과합니다. 커버리지는 전제를 확인한 다음의 일입니다.",
          "id": "b"
        },
        {
          "body_md": "이 코드가 말없이 세워 둔 전제가 우리 운영 환경에서도 참인지 — 입력 스키마·모델 파일 경로와 버전·전처리 재사용 여부 — 를 확인합니다.",
          "correct": true,
          "explanation_md": "AI가 만든 코드는 형태가 그럴듯하지만 **환경에 대한 전제를 조용히 지어냅니다**. 테스트도 그 전제 위에서 작성되므로 함께 통과합니다. 전제와 실제의 어긋남은 사람만 확인할 수 있습니다.",
          "id": "c"
        },
        {
          "body_md": "커밋을 의미 단위로 나누고 메시지를 다듬어, 나중에 문제가 생겼을 때 읽고 어디까지 되돌릴지 정하기 좋은 이력으로 만듭니다.",
          "correct": false,
          "explanation_md": "이력 정리는 실제로 되돌릴 때 값을 하는 좋은 습관입니다. 다만 지금 확인하지 않아도 **운영에서 터질 위험**이 늘지는 않습니다. 첫 번째로 볼 것은 아닙니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "AI에게 작성시킨 추론 서버 코드를 PR로 올렸습니다. 테스트는 모두 통과했고 로컬에서도 정상 실행됩니다. 이 PR을 리뷰할 때 **가장 먼저** 확인해야 할 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "mlops.guardrails-safety": [
    {
      "answer_format": "block_placement",
      "binds_lesson": "mlops.guardrails-safety",
      "block_placement": {
        "block_split": {
          "blocks": [
            "if input_filter.blocked(user_text):",
            "logger.info(\"request_hash=%s len=%d\", hashlib.sha256(user_text.encode()).hexdigest()[:12], len(user_text))",
            "if output_filter.blocked(answer):"
          ]
        },
        "distractors": [
          "if output_filter.blocked(user_text):",
          "logger.info(\"request=%s\", user_text)",
          "if answer.startswith(\"죄송\"):"
        ],
        "full_solution": "def handle(user_text: str) -> str:\n    if input_filter.blocked(user_text):\n        return \"요청을 처리할 수 없습니다.\"\n    logger.info(\"request_hash=%s len=%d\", hashlib.sha256(user_text.encode()).hexdigest()[:12], len(user_text))\n    answer = llm.generate(user_text)\n    if output_filter.blocked(answer):\n        return \"요청을 처리할 수 없습니다.\"\n    return answer",
        "slots": [
          {
            "answer": "if input_filter.blocked(user_text):",
            "id": "s1"
          },
          {
            "answer": "logger.info(\"request_hash=%s len=%d\", hashlib.sha256(user_text.encode()).hexdigest()[:12], len(user_text))",
            "id": "s2"
          },
          {
            "answer": "if output_filter.blocked(answer):",
            "id": "s3"
          }
        ]
      },
      "bound_section": "io-filtering",
      "concept_tags": [
        "mlops.io-filtering",
        "mlops.pii-protection",
        "mlops.prompt-injection"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "가드레일은 **모델 호출 앞뒤 두 지점**에 섭니다. 출력 필터만 두면 위험한 요청이 이미 모델을 통과한 뒤라 토큰 비용도 나가고, 프롬프트 인젝션처럼 입력 단계에서만 잡히는 패턴은 아예 놓칩니다. 로그도 가드레일의 일부입니다 — 원문을 그대로 남기면 로그가 복제·장기 보관되는 동안 개인정보가 함께 퍼지므로, 조사에 필요한 **해시 앞자리와 길이**만 남깁니다. 이때 `hashlib.sha256()`은 문자열을 받지 않으므로 `encode()`로 바이트를 만들어 넘기고, 반환된 해시 객체에서 `hexdigest()`로 읽을 수 있는 문자열을 꺼내야 합니다 — 이 두 단계를 빠뜨리면 로깅 줄에서 바로 터집니다. 오답 블록 `answer.startswith(\"죄송\")`은 모델이 뱉은 문구로 위험을 판정하는 **증상 기반 필터**여서, 모델이 표현만 바꿔도 그대로 뚫립니다.",
      "hint_md": "위험한 요청이 모델에 닿기 **전에** 멈추려면 검사는 어디에 서야 할까요?",
      "id": "quiz-mlops-guardrails-safety-1-016",
      "item_type": "ai_code_verification",
      "options": [],
      "status": "draft",
      "stem_md": "AI가 작성한 LLM 응답 핸들러입니다. 필터가 하나 걸려 있어 그럴듯해 보이지만, **위험한 요청이 모델까지 도달하고** 운영 로그에는 **사용자가 입력한 문장이 그대로** 쌓이고 있습니다. 입출력 양쪽에 필터가 서고 로그가 원문을 남기지 않도록 빈칸에 블록을 배치해 보세요. (`hashlib`은 이미 import돼 있습니다.)",
      "stimulus": {
        "code": "def handle(user_text: str) -> str:\n    logger.info(\"request=%s\", user_text)\n    answer = llm.generate(user_text)\n    if output_filter.blocked(answer):\n        return \"요청을 처리할 수 없습니다.\"\n    return answer",
        "intentional_error": true,
        "language": "python"
      },
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "mlops.guardrails-safety",
      "bound_section": "pii-protection",
      "concept_tags": [
        "mlops.pii-protection",
        "mlops.logging-tracing"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "\"권한을 걸었으니 괜찮다\"는 판단이 위험한 이유는 로그가 한 곳에 머무르지 않기 때문입니다. 원문을 한 번 남기는 순간 그 문장은 로그 파이프라인 전체와 백업으로 복제되고, 사고가 나면 그대로 흘러나갑니다. 그래서 PII 보호의 첫 단계는 접근 제어가 아니라 **수집 단계에서 줄이는 것**이며, 조사에 필요한 정보는 해시·길이·범주 같은 파생 값으로도 대부분 남길 수 있습니다.",
      "id": "quiz-mlops-guardrails-safety-2-017",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "맞습니다",
          "correct": false,
          "explanation_md": "접근 권한은 **읽는 사람**을 통제할 뿐, 데이터가 어디까지 복제되는지는 통제하지 못합니다. 로그는 수집기·검색 인덱스·백업·모니터링 대시보드로 계속 퍼지고 보관 기간도 깁니다.",
          "id": "o"
        },
        {
          "body_md": "틀립니다",
          "correct": true,
          "explanation_md": "가장 안전한 데이터는 **애초에 남기지 않은 데이터**입니다. 마스킹·해시·필드 선별로 남길 것을 먼저 줄이고, 접근 권한은 그 위에 얹는 두 번째 층으로 두는 순서가 맞습니다.",
          "id": "x"
        }
      ],
      "status": "draft",
      "stem_md": "다음 설명이 맞는지 판단해 보세요.\n\n> 장애 원인을 빨리 찾으려면 요청 본문 원문을 로그에 그대로 남기는 편이 낫고, 로그 저장소에 접근 권한만 잘 걸어 두면 PII 문제는 해결됩니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "mlops.inference-optimization": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "mlops.inference-optimization",
      "bound_section": "quantization",
      "concept_tags": [
        "mlops.quantization",
        "mlops.inference-optimization"
      ],
      "content_version": 1,
      "difficulty": "easy",
      "explanation_md": "추론 최적화 기법은 대부분 **무언가를 팔아 무언가를 사는 거래**이고, 양자화가 파는 것은 수치의 촘촘함입니다. 얼마나 잃는지는 모델과 데이터마다 달라 벤치마크 없이는 알 수 없으므로, 판단의 형태는 \"양자화하면 좋아진다\"가 아니라 \"이 서비스가 감당할 수 있는 정확도 손실은 얼마이고 그 대가로 얻는 절감은 얼마인가\"입니다. 이름이 비슷한 혼합 정밀도 학습(학습 단계)·프루닝(가중치 제거)과는 손대는 지점이 다릅니다.",
      "id": "quiz-mlops-inference-optimization-1-012",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "수치 정밀도(그리고 그에 따르는 정확도의 일부)를 내주고, 그 대가로 메모리 사용량과 지연의 **절감**을 얻습니다.",
          "correct": true,
          "explanation_md": "가중치와 활성값을 더 적은 비트로 표현하면 옮길 데이터가 줄고 계산이 싸집니다. 대신 표현할 수 있는 값의 촘촘함을 잃으므로, 잃은 정확도가 감당할 만한지를 **매번 측정해서** 판단해야 하는 거래입니다.",
          "id": "a"
        },
        {
          "body_md": "학습할 때 더 낮은 정밀도로 계산해 학습 시간과 GPU 메모리를 줄이는 대신, 최종 모델의 정확도를 조금 내주는 거래입니다.",
          "correct": false,
          "explanation_md": "그것은 **혼합 정밀도 학습**입니다. 이름이 비슷해 자주 섞이지만, 양자화는 학습이 끝난 모델을 **추론 단계에서** 가볍게 만드는 기법이라 학습 시간과는 거래하지 않습니다.",
          "id": "b"
        },
        {
          "body_md": "중요도가 낮은 가중치를 실제로 잘라내 파라미터 수 자체를 줄이고, 그 대신 정확도의 일부를 내주는 기법입니다.",
          "correct": false,
          "explanation_md": "그것은 **프루닝(가지치기)** 입니다. 양자화는 가중치를 지우지 않고 그대로 두되 **더 거칠게 표현**합니다. 파라미터 개수는 그대로이고 한 개가 차지하는 비트 수가 줄어듭니다.",
          "id": "c"
        },
        {
          "body_md": "표현 비트만 줄일 뿐 계산 결과는 수학적으로 같으므로, 정확도는 그대로 두고 메모리와 지연만 얻는 사실상 공짜 최적화입니다.",
          "correct": false,
          "explanation_md": "\"양자화는 공짜\"라는 오해입니다. 비트를 줄이면 표현 가능한 값 사이의 간격이 넓어져 반올림 오차가 실제로 생기고, 그 오차가 층을 지나며 누적됩니다. 손실이 작을 수는 있어도 **0이라고 가정하고 넘어가면 안 되는** 값입니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "양자화는 **무엇을 내주고 무엇을 얻는** 거래일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "true_false",
      "binds_lesson": "mlops.inference-optimization",
      "bound_section": "onnx",
      "concept_tags": [
        "mlops.onnx",
        "mlops.inference-runtime"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "ONNX의 자리는 **학습 프레임워크와 추론 런타임 사이의 경계**입니다. 학습은 PyTorch로 하되 서빙은 C++ 런타임이나 엣지 기기에서 하고 싶을 때, 그 사이를 잇는 공통 표기가 ONNX입니다. 그래서 \"ONNX로 바꿨는데 왜 안 빨라지나\"라는 질문은 대개 어떤 런타임으로 실행하고 있는지를 확인하지 않은 데서 나옵니다.",
      "id": "quiz-mlops-inference-optimization-2-013",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "맞습니다",
          "correct": true,
          "explanation_md": "ONNX가 하는 일은 \"PyTorch로 학습한 모델을 PyTorch 없이도 읽을 수 있는 형태로 적어 두는 것\"입니다. 그 파일을 ONNX Runtime이나 TensorRT가 읽어 자기 하드웨어에 맞게 실행할 때 비로소 속도가 나옵니다.",
          "id": "o"
        },
        {
          "body_md": "틀립니다",
          "correct": false,
          "explanation_md": "\"ONNX로 바꾸면 빨라진다\"는 흔한 오해입니다. 변환만으로 빨라지는 것처럼 보이는 이유는 대개 함께 붙는 런타임이 연산 융합·커널 선택 같은 최적화를 하기 때문이며, 런타임을 바꾸지 않으면 형식만 바뀝니다.",
          "id": "x"
        }
      ],
      "status": "draft",
      "stem_md": "다음 설명이 맞는지 판단해 보세요.\n\n> ONNX는 프레임워크 사이를 잇는 **모델 표현 형식**이고, 실제 속도는 그 형식을 읽어 실행하는 **런타임**이 만듭니다.",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "mlops.observability-monitoring": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "mlops.observability-monitoring",
      "bound_section": "logging-and-tracing",
      "concept_tags": [
        "mlops.logging-tracing",
        "mlops.observability"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "로그·지표는 **한 지점에서 무슨 일이 있었는지**를 남기고, tracing은 **하나의 요청이 여러 지점을 지나며 그린 궤적**을 남깁니다. 평균 응답 시간처럼 서비스 안에서 닫히는 질문은 지표로 답하지만, \"이 1.4초가 어디서 났는가\"처럼 요청 하나를 따라가야 하는 질문에는 아무도 답할 수 없습니다. 꼬리 지연을 다루는 팀이 로그와 별개로 요청 식별자를 관통시키는 이유입니다.",
      "id": "quiz-mlops-observability-monitoring-1-014",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "어제 하루 추론 서버가 처리한 요청은 총 몇 건이고 그중 에러는 몇 건인가?",
          "correct": false,
          "explanation_md": "한 서비스 안에서 세면 되는 질문이라 로그 집계나 카운터 지표로 충분합니다. 여러 서비스를 요청 단위로 이어 붙일 이유가 없습니다.",
          "id": "a"
        },
        {
          "body_md": "추론 서버가 남긴 에러 로그에 어떤 예외 문구와 스택 트레이스가 있었는가?",
          "correct": false,
          "explanation_md": "예외 문구와 스택은 그 서비스의 로그에 그대로 남습니다. 로그 검색으로 답할 수 있는 전형적인 질문입니다.",
          "id": "b"
        },
        {
          "body_md": "어제 오후 2시부터 3시 사이 피처 조회 서비스의 평균 응답 시간은 얼마인가?",
          "correct": false,
          "explanation_md": "구간 지연을 묻지만 **한 서비스 안에서 닫히는** 질문이라 그 서비스의 지표만으로 답이 나옵니다. tracing이 필요해지는 것은 구간 시간 자체가 아니라 **여러 구간을 하나의 요청으로 묶어야 할 때**입니다.",
          "id": "c"
        },
        {
          "body_md": "유난히 느렸던 요청 하나가 네 구간 중 정확히 어디에서 시간을 썼는가?",
          "correct": true,
          "explanation_md": "각 서비스는 자기 처리 시간만 알기 때문에, **특정 요청 하나**가 서비스들을 지나며 어디에서 시간을 썼는지는 요청을 관통하는 식별자로 구간을 이어 붙여야 보입니다. 그것이 tracing이 하는 일입니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "요청 하나가 게이트웨이 → 피처 조회 → 추론 서버 → 후처리를 차례로 거칩니다. 네 서비스 모두 자기 로그와 지표를 남기고 있습니다. **각 서비스가 가진 로그·지표만으로는 답할 수 없고, tracing이 있어야 답할 수 있는** 질문은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "mlops.observability-monitoring",
      "bound_section": "drift",
      "concept_tags": [
        "mlops.data-drift",
        "mlops.retraining-pipeline"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "드리프트 알림에서 가장 흔한 실수는 **알림을 원인으로 착각하는 것**입니다. 같은 분포 이동이 (가) 사용자·시장이 실제로 변한 경우와 (나) 상류 스키마 변경·수집 누락·단위 변경 같은 데이터 사고인 경우에 똑같이 나타나는데, 대응은 정반대입니다. 라벨이 늦게 오는 상황일수록 라벨 없이도 구분할 수 있는 흔적(스키마 이력, 결측률, 값 범위, 배포·배치 시각과의 일치)을 먼저 봐야 합니다.",
      "id": "quiz-mlops-observability-monitoring-2-015",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "드리프트가 감지됐으니 최근 4주 데이터로 재학습하고, 검증 지표가 기준을 넘으면 자동 승격까지 도는 재학습 파이프라인을 지금 돌려줘.",
          "correct": false,
          "explanation_md": "라벨이 아직 없어서 **재학습할 정답도, 승격을 판정할 검증 지표도 없습니다**. 게다가 분포 이동이 데이터 파이프라인 사고 때문이라면 망가진 데이터를 그대로 학습해 모델까지 함께 망가뜨립니다.",
          "id": "a"
        },
        {
          "body_md": "이 정도 분포 이동은 정상 범위이니, 알림이 덜 뜨도록 임계값과 관측 창을 어디까지 조정할지 그 기준과 근거를 정해줘.",
          "correct": false,
          "explanation_md": "\"정상 범위이니\"라는 전제가 아직 아무 근거도 갖지 못했습니다. 라벨이 없어 성능 영향을 확인하지 못한 상태에서 알림 기준부터 느슨하게 잡으면, 지금 알림이 가리킨 변화가 무엇이었는지 영영 모른 채 다음 사고를 더 늦게 알게 됩니다.",
          "id": "b"
        },
        {
          "body_md": "이 분포 이동이 실제 사용자 변화인지 상류 파이프라인 사고인지 가르고 싶어. 두 경우가 각각 어떤 흔적을 남기는지와 확인 순서를 정리해줘.",
          "correct": true,
          "explanation_md": "드리프트 알림은 **원인이 아니라 현상**입니다. 세상이 변한 것과 데이터가 망가진 것은 대응이 정반대이므로(전자는 재학습, 후자는 파이프라인 수정) 이 둘을 먼저 가르는 것이 유일하게 의미 있는 다음 행동입니다.",
          "id": "c"
        },
        {
          "body_md": "모델이 낡아 생긴 문제이니 더 큰 모델로 교체하는 계획과 전환 일정, 교체 후 비교할 지표 목록, 그리고 롤백 기준까지 함께 만들어줘.",
          "correct": false,
          "explanation_md": "계획은 상세하지만 **원인을 미리 단정**했고 그 단정이 증거와 연결되지 않습니다. 분포 이동은 모델 용량과 무관한 사건이라, 더 큰 모델로 바꿔도 입력이 달라졌다는 사실은 그대로 남습니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "입력 드리프트 알림이 떴습니다. 특정 피처의 분포가 지난주 대비 크게 이동했고 예측 분포도 함께 이동했습니다. 다만 **실제 라벨은 2주 뒤에야 도착**해서 지금은 성능이 나빠졌는지 확인할 방법이 없습니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "mlops.ops-automation": [
    {
      "answer_format": "block_placement",
      "binds_lesson": "mlops.ops-automation",
      "block_placement": {
        "block_split": {
          "blocks": [
            "[\"lint\", \"unit-test\", \"build-image\", \"smoke-test\", \"deploy\"]"
          ]
        },
        "distractors": [
          "[\"lint\", \"smoke-test\", \"unit-test\", \"build-image\", \"deploy\"]",
          "[\"build-image\", \"lint\", \"unit-test\", \"smoke-test\", \"deploy\"]"
        ],
        "full_solution": "STAGES = [\"lint\", \"unit-test\", \"build-image\", \"smoke-test\", \"deploy\"]\n\nrun_pipeline(STAGES, fail_fast=True)",
        "slots": [
          {
            "answer": "[\"lint\", \"unit-test\", \"build-image\", \"smoke-test\", \"deploy\"]",
            "id": "s1"
          }
        ]
      },
      "bound_section": "ci-cd",
      "concept_tags": [
        "mlops.ci-cd",
        "mlops.deployment-pipeline"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "배포를 마지막에 두는 것만으로는 순서가 정해지지 않습니다. 앞쪽 검증 단계들 사이에도 두 원칙이 걸립니다 — **싸고 빨리 실패하는 것을 앞에**, 그리고 **앞선 단계의 산출물이 있어야 돌릴 수 있는 것을 뒤에**. 린트와 단위 테스트는 초 단위로 끝나고 실패해도 아무것도 만들어지지 않으므로 맨 앞입니다. 첫 번째 오답은 스모크 테스트를 이미지 빌드보다 앞에 두었는데, 스모크 테스트는 **만들어진 이미지를 띄워 확인하는 검사**라 돌릴 대상 자체가 없습니다. 두 번째 오답은 이미지부터 굽고 린트를 돌리므로, 오타 하나 때문에 매번 빌드 시간을 통째로 낭비합니다.",
      "hint_md": "같은 실패라도 1초 만에 알게 되는 것과 이미지를 다 굽고 나서 알게 되는 것은 비용이 다릅니다.",
      "id": "quiz-mlops-ops-automation-1-018",
      "item_type": "code_reading",
      "options": [],
      "status": "draft",
      "stem_md": "추론 서비스의 CI/CD 파이프라인 단계를 코드로 선언하려 합니다. `fail_fast=True`라 앞 단계가 실패하면 뒤 단계는 실행되지 않습니다. **세 후보 모두 배포를 마지막에 두었습니다** — 앞쪽 검증 단계들의 순서를 보고 빈칸에 들어갈 블록을 배치해 보세요.",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "mlops.ops-automation",
      "bound_section": "ab-testing",
      "concept_tags": [
        "mlops.ab-testing",
        "mlops.online-evaluation"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "A/B 결과가 시간에 따라 변하는 것은 **실험이 잘못됐다는 신호일 수도, 세상이 원래 그렇다는 신호일 수도** 있습니다. 새 화면이라 눌러 본 것뿐인 신규성 효과, 표본이 적은 초반의 흔들림, 배정 자체가 한쪽으로 기운 경우, 그 주에 겹친 외부 이벤트가 모두 같은 곡선을 만듭니다. 결론을 내리기 전에 이 후보들을 이미 가진 로그로 갈라내는 것이 다음에 할 일입니다.",
      "id": "quiz-mlops-ops-automation-3-019",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "B가 초반에 이겼으니 전체 트래픽을 B로 돌리는 배포 스크립트와, 전환 후 확인할 지표 대시보드, 문제가 생겼을 때의 롤백 절차까지 만들어줘.",
          "correct": false,
          "explanation_md": "**이미 사라진 격차**를 근거로 삼은 결정입니다. 절차를 아무리 촘촘히 갖춰도 전제가 무너져 있습니다. \"그 초반 우위가 무엇 때문이었나\"라는 질문이 생긴 상황인데 그 질문을 건너뛰고 결론부터 냈습니다.",
          "id": "a"
        },
        {
          "body_md": "격차가 사라졌으니 실험을 종료하고 트래픽을 A로 되돌리는 절차와, 이번 실험 결과를 정리한 보고 문서 초안을 함께 써줘.",
          "correct": false,
          "explanation_md": "결론은 반대지만 형태는 첫 번째 오답과 같습니다 — **원인을 모른 채 종료**합니다. B가 신규성 효과 없이도 A와 동등하다면 비용이나 지연 같은 다른 근거로 채택할 여지가 있는데, 그 정보가 여기서 사라집니다.",
          "id": "b"
        },
        {
          "body_md": "전환율로는 결론이 나지 않으니, 클릭률·체류시간 중 두 그룹이 유의미하게 갈리는 지표를 찾아 그 지표로 결론을 낼 근거를 정리해줘.",
          "correct": false,
          "explanation_md": "정리를 요청하는 형태이지만 결과가 마음에 들지 않을 때 **사후에 지표를 갈아타는** 요청입니다. 여러 지표를 훑어 갈리는 것을 골라내면 우연히 좋아 보이는 지표를 찾게 되고, 애초에 전환율로 합의했던 실험의 결론을 신뢰할 수 없게 만듭니다.",
          "id": "c"
        },
        {
          "body_md": "초반에만 격차가 벌어지는 현상의 원인을 신규성 효과·조기 판정·배정 불균형·외부 요인으로 나누고, 지금 가진 로그로 어떻게 가를지 정리해줘.",
          "correct": true,
          "explanation_md": "\"초반에만 좋았다\"는 패턴은 여러 원인이 만들 수 있고 각각 결론이 다릅니다. 후보를 나눈 뒤 이미 쌓인 배정 로그·일자별 지표로 구분하는 절차를 세우면, 새 실험을 돌리기 전에 판단 근거를 확보할 수 있습니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "신모델 B를 A/B 테스트로 내보냈습니다. **첫 이틀은 B의 전환율이 뚜렷이 높았는데, 일주일이 지나자 A와의 격차가 거의 사라졌습니다.** 트래픽 배정 비율은 처음부터 50:50으로 유지했습니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ],
  "mlops.serving-problem": [
    {
      "answer_format": "single_choice",
      "binds_lesson": "mlops.serving-problem",
      "bound_section": "batch-vs-realtime",
      "concept_tags": [
        "mlops.serving-modes",
        "mlops.batch-vs-realtime"
      ],
      "content_version": 1,
      "difficulty": "medium",
      "explanation_md": "서빙 방식은 기술 취향이 아니라 **결과가 언제 필요한가**로 갈립니다. 예측 대상과 시점을 미리 열거할 수 있으면 미리 계산해 두는 편이 언제나 싸고, 열거할 수 없으면 그 순간 계산하는 수밖에 없습니다. 이 질문에 먼저 답해야 지연·처리량·비용이라는 서빙의 세 지표를 어디에 맞출지가 정해집니다.",
      "id": "quiz-mlops-serving-problem-2-001",
      "item_type": "concept_check",
      "options": [
        {
          "body_md": "모델의 크기입니다 — 파라미터가 큰 모델은 한 번에 묶어 처리하는 배치가 자원 효율이 좋고, 가벼운 모델은 실시간으로 띄우는 편이 맞습니다.",
          "correct": false,
          "explanation_md": "무거운 추천 모델도 실시간으로 서빙하고, 아주 가벼운 규칙 모델도 야간 배치로 돌립니다. 모델 크기는 인스턴스 사양·양자화 여부·배치 크기 같은 **구현 선택**을 좌우할 뿐 서빙 형태를 정하지 않습니다.",
          "id": "a"
        },
        {
          "body_md": "데이터의 형태입니다 — 정형 테이블 데이터는 배치 잡으로 훑는 것이 자연스럽고, 텍스트·이미지 같은 비정형 입력은 실시간 추론으로 다루는 것이 관례입니다.",
          "correct": false,
          "explanation_md": "테이블 데이터로 실시간 사기 탐지를 하고, 이미지로 야간 배치 분류를 합니다. 두 사례가 이 기준을 정면으로 뒤집습니다. 데이터 형태가 정하는 것은 전처리와 모델 구조입니다.",
          "id": "b"
        },
        {
          "body_md": "팀이 다룰 수 있는 인프라입니다 — 컨테이너 오케스트레이션 경험이 있으면 실시간 API로 가고, 없으면 스케줄러로 도는 배치가 현실적인 선택입니다.",
          "correct": false,
          "explanation_md": "팀 역량은 **어떻게 운영할 수 있는가**의 제약이지 **무엇이 필요한가**의 기준이 아닙니다. 이걸 기준으로 삼으면 요구사항이 실시간인데도 배치로 타협하고, 그 타협이 왜 생겼는지는 아무 데도 기록되지 않습니다.",
          "id": "c"
        },
        {
          "body_md": "예측이 필요해지는 시점입니다 — 예측할 대상과 시점을 미리 알 수 있으면 배치로 채워 두고, 요청이 와야 비로소 알 수 있으면 실시간입니다.",
          "correct": true,
          "explanation_md": "전체 사용자에게 매일 아침 보여 줄 추천은 밤새 계산해 둘 수 있으니 배치이고, 방금 들어온 결제 건의 사기 여부는 그 순간에만 존재하는 입력이라 실시간입니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "같은 모델을 밤마다 한 번 돌려 결과를 테이블에 채워 두는 **배치 서빙**으로 낼지, 요청이 올 때마다 계산하는 **실시간 서빙**으로 낼지 정해야 합니다. 두 방식을 가르는 가장 근본적인 판단 기준은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    },
    {
      "answer_format": "single_choice",
      "binds_lesson": "mlops.serving-problem",
      "bound_section": "latency-throughput-cost",
      "concept_tags": [
        "mlops.latency-throughput-cost",
        "mlops.tail-latency"
      ],
      "content_version": 1,
      "difficulty": "hard",
      "explanation_md": "평균과 꼬리(p99)가 다르게 움직인다는 것은 **모든 요청이 느려진 게 아니라 특정 요청만 느려졌다**는 신호입니다. 이때 필요한 요청은 개선도 롤백도 아닌 **분류**입니다 — 원인 후보를 나열하고 각 후보가 남기는 흔적을 정해 두면, 추가 실험 없이 이미 쌓인 지표·로그만으로 후보를 지워 나갈 수 있습니다.",
      "id": "quiz-mlops-serving-problem-3-002",
      "item_type": "next_prompt_choice",
      "options": [
        {
          "body_md": "추론 코드 전반을 프로파일링해서 느린 함수를 찾고, 벡터 연산 최적화·배치 크기 상향·결과 캐시 도입까지 한 번에 적용한 개선 패치를 만들어줘.",
          "correct": false,
          "explanation_md": "평균이 그대로라는 사실이 **대부분의 요청은 이미 빠르다**고 말하고 있습니다. 전반 최적화는 이미 빠른 경로를 다듬는 데 시간을 쓰고, 일부 요청에서만 벌어지는 원인은 그대로 남깁니다. 게다가 세 가지를 한 번에 적용하면 무엇이 들었는지도 알 수 없게 됩니다.",
          "id": "a"
        },
        {
          "body_md": "평균은 그대로인데 p99만 뛰는 원인을 요청 크기 분포·배치 대기·콜드 스타트·스레드 경합·다운스트림 호출로 나누고, 각각을 어떤 지표로 구분할지 순서를 정리해줘.",
          "correct": true,
          "explanation_md": "꼬리 지연은 **일부 요청에만 생기는 사건**이라 원인 후보를 먼저 갈라야 합니다. 후보마다 남는 흔적이 다르므로(요청 크기 히스토그램, 큐 대기 시간, 인스턴스 기동 시각, 외부 호출 지연) 확인 순서를 잡으면 이미 쌓인 관측만으로 범위를 좁힐 수 있습니다.",
          "id": "b"
        },
        {
          "body_md": "게이트웨이 타임아웃을 2초로 올리고 p99 알림 임계값도 함께 조정한 뒤, 실패 시 재시도 정책까지 넣어서 알림이 뜨지 않는 설정 세트를 만들어줘.",
          "correct": false,
          "explanation_md": "알림이 사라질 뿐 느린 요청은 그대로입니다. 오히려 재시도를 얹으면 이미 느린 경로에 부하가 겹쳐 상황이 나빠집니다. 임계값 조정은 원인을 파악하고 목표를 다시 합의하는 단계의 일입니다.",
          "id": "c"
        },
        {
          "body_md": "새 모델이 무거워서 생긴 문제이니, 모델 경량화로 p99를 낮추려면 어떤 항목을 확인해야 하는지와 적용 순서, 그리고 효과가 없을 때 되돌릴 기준까지 정리해줘.",
          "correct": false,
          "explanation_md": "요청의 형태는 정답과 같지만 **원인을 이미 단정한 채 그 아래에서만 범위를 좁혔습니다**. 모델이 무거워졌다면 평균 지연도 함께 올랐어야 하는데 평균은 92ms 그대로입니다. 전제가 증거와 어긋나 있으면 그 아래 정리한 항목이 아무리 촘촘해도 엉뚱한 곳만 훑습니다.",
          "id": "d"
        }
      ],
      "status": "draft",
      "stem_md": "새 버전을 배포한 뒤 지표를 보니 **평균 지연은 92ms로 거의 그대로**인데 **p99 지연만 180ms에서 1.4초로** 뛰었습니다. 에러율과 처리량은 배포 전과 같습니다. 다음에 AI에게 요청할 프롬프트로 가장 적절한 것은 무엇일까요?",
      "usage": [
        "lesson_quiz"
      ]
    }
  ]
} as Record<string, Record<string, unknown>[]>;
