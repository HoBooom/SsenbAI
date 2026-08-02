# ML 11장 개선 브리프 — Gradient Boosting과 GBDT

- 대상: AI 엔지니어 지망 성인 입문~초중급자.
- 목표: 2~10장과 같은 밀도의 개념 흐름·코드로 이해하기를 만들고, 보충 설명은 접기로 분리하며, 35개 영문 legacy frames를 한국어 DESIGN v3.1 HTML로 이관합니다.
- 정본: `_workspace/content/ml/gradient-boosting-gbdt/`와 원자료 `chapters/11_Gradient_Boosting과_GBDT/`.
- 분량: `main chars/600 + visuals×1.0 + code cells×2.5`; 절당 10~15분, 접기 글자는 별도 보고합니다. 5 visuals+2 code cells가 고정 10분이므로 main prose는 약 3,000자 이하를 목표로 합니다.

## 절 연결

1. `residual-boosting`: 잔차를 다음 트리가 고치는 가법 학습을 세우고 XGBoost의 목적함수로 넘깁니다.
2. `xgboost-regularization-splits`: 2차 근사·규제·hist·결측 라우팅 계약을 세우고 구현 계열 비교로 넘깁니다.
3. `lightgbm-leaf-wise`: leaf-wise 성장의 이득과 과적합 비용을 세우고 범주 처리 문제로 넘깁니다.
4. `catboost-categorical`: ordered 통계·ordered boosting의 누수 방지를 세우고 학습 제어로 넘깁니다.
5. `learning-rate-early-stopping`: learning rate×tree 수와 validation early stopping을 세우고 후보 비교로 넘깁니다.
6. `gbdt-comparison-calibration`: 라이브러리 선택·확률 보정·버전 사슬을 세우고 E2E 심의로 넘깁니다.
7. `churn-e2e-review`: churn 데이터 계약부터 심의·서빙까지 닫습니다.

## 되돌리지 말 것

- notes의 UCI Iranian Churn 출처·CC BY 4.0·3,150행·시점·제외 열·24행 교육 fixture 경계.
- XGBoost만 실제 실행했고 LightGBM·CatBoost는 원리 관찰/API 계약이라는 실행 경계.
- 코드 셀 id·순서·`full_solution`·slots·block_split·static/typed outputs와 기존 수치.
- 35개 시각자료의 fixture·상태 수·상태 순서·결정론 및 본문 수치 결속.

## 이번 라운드 규칙

- staging section만 편집하고 `concept.json`은 리더가 병합합니다. notebook·visualizations·notes는 이 장 범위만 편집 가능합니다.
- 기존 14 code cells를 절별 2개씩 바인딩하고 situation→approach→structure→prompt+harness→code→bridge→code→reading→optional tuning→pitfalls 흐름을 만듭니다.
- 프롬프트만 실제 사용자 반말/`~해줘`; 나머지는 한국어 ~습니다체. retrospective 작업 기록은 금지합니다.
- 접기 0개 읽기에서도 절의 논지에 도달해야 합니다. 심화 유도·두 번째 예시·엣지케이스만 접습니다.
- 결함 10유형, 하류 인용, 색 의미, 수치·목록·화면 인용을 자가검사합니다.

## 미결

- `variants.easy.reveal_on_complete=true`는 기존 검수 판단 지점이므로 이번 구조 개선에서 임의 변경하지 않습니다.

## 2026-08-02 후속 라운드 — 학습 서사·현업형 출력 전면 재구성

- 최신 사용자 목표가 위의 "코드 payload 유지" 규칙을 덮어씁니다. 셀 ID·학습 목표·fixture 의미·실측 경계는 지키되, 초보자가 판단 과정을 따라가도록 `full_solution`의 한국어 흐름 주석과 `outputs[]`를 수정할 수 있습니다.
- 1~10장처럼 각 절은 실제 문제 장면에서 시작해, 왜 지금 이 개념이 필요한지와 앞 문단의 결론이 다음 문단의 질문으로 어떻게 이어지는지를 서술형 문장으로 연결합니다. 목록은 정리용으로만 쓰며 목록만으로 논지를 전달하지 않습니다.
- 첫 절에는 장의 목적·절 순서·그 순서의 이유를 설명하는 깊이 1 collapse를 넣습니다. 닫힌 상태의 본문도 완결되어야 합니다.
- 14개 코드 셀은 전부 측정 가능한 typed output을 가집니다. 표가 판단 단위면 `table`, 로그가 핵심이면 `stream`, 분포·곡선·행렬·오류 패턴을 눈으로 비교해야 하면 결정론적 matplotlib `image`를 추가합니다. 억지 그림은 금지합니다.
- 이미지 출력은 실제 셀 코드와 같은 fixture로 재현하고 `outputs/src/{cell_id}.py`와 크기·alt·caption을 남깁니다. `static_output`은 실제 실행과 일치하고 이미지가 있으면 `[matplotlib figure]` 설명으로 끝납니다.
- 코드·출력이 바뀌면 프롬프트, 하네스, bridge, 읽는 법의 인용과 판단 범위를 함께 갱신합니다. 이전 수치·실행 경계·라이선스 보호 조항은 유지합니다.

## 2026-08-02 후속 라운드 — 파일 로딩과 상위 5행 확인

- 최신 사용자 목표가 코드 payload 보존 규칙을 다시 덮어씁니다. 관측 행·학습 표본은 코드 안의 `np.array`·`DataFrame` 리터럴로 만들지 않고, 레슨에 커밋한 CSV 또는 검증된 데이터셋 loader로 읽습니다.
- gain·threshold·하이퍼파라미터처럼 데이터가 아닌 알고리즘 상수는 억지로 CSV로 빼지 않습니다. 실제 데이터와 교육용 정책 fixture의 경계를 코드 주석·데이터 카드에 명시합니다.
- 모든 7개 `-situation`은 데이터 상황 표 바로 뒤에 코드가 실제로 읽는 자료의 상위 5행 표를 보여 줍니다. 열 이름·단위·결측 표현이 코드와 정확히 일치해야 합니다.
- 파일 경로·필수 열·dtype/결측 검사를 코드 앞부분에 두고, 프롬프트·하네스·구조·bridge·읽는 법이 새 로딩 계약과 상충하지 않게 갱신합니다.
- 기존 실측 수치·typed outputs·이미지 fixture·block 정답은 동작이 같도록 보존하고, 변경된 `full_solution`·출력 source는 실제 실행해 확인합니다.

### 이번 라운드 완료 기록

- `data/*.csv` 5개를 추가했습니다. UCI 실제 24행 공통 파일 1개, 저자 교육·심의 fixture 파일 4개이며 각 출처·라이선스·행수·결측 계약은 `notes.md`의 데이터 파일 카드에 기록했습니다.
- 관측/학습 표본을 가진 9개 code cell은 CSV 로딩으로 바꿨습니다. 나머지 5개 셀은 gain 영수증, leaf 선택, category 요청 schema, 튜닝 요청, serving/PSI 정책 fixture라 코드에 유지하고 셀별 이유를 기록했습니다.
- 모든 7개 `-situation` 데이터 상황 표 바로 뒤의 head(5)를 실제 CSV와 기계 대조해 7/7 일치했습니다. prompt+harness·structure·bridge·reading도 경로·열·dtype·결측 gate 및 비데이터 fixture 경계로 갱신했습니다.
- 승인 환경에서 14개 `full_solution`을 실행해 stdout/static/typed stream 14/14 byte equality, 기존 typed outputs·수치·학습목표 보존 14/14, answer 유일성·순서와 blocks==answers 14/14를 확인했습니다. 이미지 `full_solution`과 source는 7/7 같고 임시 이미지는 7/7 1280×640로 생성했습니다.
- 커밋 WebP 7개는 의미와 수치가 바뀌지 않아 착수 백업과 byte-identical하게 유지했습니다. `concept.json`, visualization 35개·index, frontend, 다른 장은 건드리지 않았습니다.
