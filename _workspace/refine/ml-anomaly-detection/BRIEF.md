# ML 14장 개선 브리프 — 이상탐지와 희귀 사건

- 대상: AI 엔지니어 지망 성인 입문~초중급자.
- 목표: 31개 영문 legacy frames를 한국어 DESIGN v3.1 HTML로 이관하고, 12개 코드 셀에 운영 판단 서사를 붙이며, 심화 내용을 접어 절당 10~15분에 맞춥니다.
- 정본: `_workspace/content/ml/anomaly-detection/`와 원자료 `chapters/14_이상탐지와_희귀_사건/`.
- 분량: 현재 약 17.2~20.5분. 5~6 visuals+2 cells가 10~11분이므로 main prose는 약 2,400~3,000자 이하를 목표로 합니다.

## 절 연결

1. `defining-anomalies`: point/contextual/collective와 episode 계약을 세우고 detector로 넘깁니다.
2. `isolation-forest`: 격리 경로·score 방향·잡음 차원을 세우고 밀도 방법으로 넘깁니다.
3. `lof-ocsvm-density`: 지역 밀도·novelty·RBF 경계를 세우고 운영 threshold로 넘깁니다.
4. `contamination-alert-threshold`: contamination과 alert budget을 분리해 희소 라벨 평가로 넘깁니다.
5. `evaluation-scarce-labels`: top-k·random audit·성숙 window를 세우고 운영 심의로 넘깁니다.
6. `sensor-anomaly-ops-review`: schema gate·episode·계보·review evidence로 닫습니다.

## 되돌리지 말 것

- AI4I가 실제 공장 이력이 아닌 합성 데이터라는 경계, CC BY 4.0·10,000행·target 미사용 계약.
- anomaly score≠fault probability, labels는 잠긴 회고 window에서만 여는 규칙.
- 12 code cells의 id·payload·outputs·block 계약과 31 assets의 fixture·상태 수·순서.
- policy illustrative 수치와 sklearn 실측 수치의 구분, 사람 review/shadow/canary 요구.

## 이번 라운드 규칙

- staging만 편집하고 concept 병합은 리더가 합니다. 이 장 notebook·visualizations·notes는 편집 가능합니다.
- 각 절에 표준 코드 이해 그룹을 저작하고 detector와 policy가 바뀌는 bridge를 명시합니다.
- 프롬프트만 실제 사용자 어체, 나머지는 한국어 ~습니다체. 코드 payload는 변경하지 않습니다.
- 접기 0개 통독에서도 운영 판단이 완결되어야 합니다. 수식·두 번째 detector·엣지케이스만 접습니다.
- 결함 10유형과 asset pair를 자가검사합니다.

## 미결

- easy reveal 정책은 기존 값을 유지합니다.

## 2026-08-02 후속 라운드 — 학습 서사·현업형 출력 전면 재구성

- 최신 사용자 목표가 위의 "코드 payload 유지" 규칙을 덮어씁니다. 셀 ID·AI4I 합성 데이터 경계·score 비확률 규칙·잠긴 평가 window는 지키되, 흐름 주석과 typed `outputs[]`를 수정할 수 있습니다.
- 모든 절은 "이상은 데이터에 쓰여 있는 정답이 아니라 운영 목적이 만든 정의"에서 출발하고, detector score가 alert 정책과 사람 검토로 이어지는 이유를 서술형 연결 문장으로 설명합니다.
- 첫 절에는 장의 목적·이상 정의→detector→threshold→희소 라벨 평가→운영 심의 순서와 그 이유를 설명하는 깊이 1 collapse를 추가합니다.
- 12개 코드 셀 전부 측정 typed output을 가집니다. score·queue·episode 표는 table, score 분포·경로 길이·국소 밀도·threshold/검토 예산 곡선은 판단에 필요할 때 결정론적 image, 승인 경계는 stream으로 제공합니다.
- 새 이미지와 수치는 셀 fixture에서 재현하며 프롬프트·하네스·bridge·읽는 법의 표현 범위를 함께 갱신합니다. score를 확률로 부르는 표현은 어느 표면에도 남기지 않습니다.

## 2026-08-02 후속 라운드 — 파일 로딩과 상위 5행 확인

- 최신 사용자 목표가 코드 payload 보존 규칙을 다시 덮어씁니다. 센서 사건·점수·평가 window는 코드 안의 `np.array`·`DataFrame` 리터럴로 만들지 않고 레슨에 커밋한 CSV에서 읽습니다.
- threshold·contamination·cooldown·검토 예산처럼 운영 정책 상수는 코드에 남깁니다. AI4I의 합성 데이터 경계와 교육용 fixture는 데이터 카드·주석에서 구분합니다.
- 모든 6개 `-situation`은 데이터 상황 표 바로 뒤에 코드가 실제로 읽는 자료의 상위 5행 표를 보여 줍니다. 시간·설비·특징·label 가용 시점 열이 코드와 정확히 일치해야 합니다.
- 파일 경로·필수 열·dtype/결측 검사를 코드 앞부분에 두고, 프롬프트·하네스·구조·bridge·읽는 법이 새 로딩 계약과 상충하지 않게 갱신합니다.
- score 비확률·잠긴 평가 window·기존 실측 수치·typed outputs·이미지 fixture·block 정답을 보존하고 변경 코드를 실제 실행합니다.

### 이번 라운드 완료 기록

- 절당 CSV 하나, 총 6개·517 데이터행을 `data/`에 커밋했습니다. 두 코드 셀은 같은 파일에서 서로 다른
  `fixture`를 골라 bridge의 데이터 전환을 실제 파일 계약으로 만듭니다.
- 12개 셀과 이미지 source 6개가 `DATA_PATH`·required 열·event time·dtype·fixture별 결측을 검사합니다.
  센서 사건·score·평가 window를 만드는 `np.array`/`DataFrame` 리터럴과 `rng`는 0개입니다.
- situation 6개의 head(5)는 CSV 열 순서·행·값과 6/6 일치합니다. prompt/하네스·structure·bridge·reading의
  경로와 fixture 이름도 코드와 같습니다.
- 실측 보존: full_solution 12/12 실행 stdout 일치, static/typed output·셀 ID·학습목표·이미지 의미 불변,
  `validate_notebook` 0, `blocks == answers` 12/12, answer 정확히 1회 48/48, image 크기 6/6입니다.
- 새 보호 항목: CSV를 리터럴/rng로 되돌리지 않으며 정책 상수는 코드에 남깁니다. AI4I 합성 경계,
  score≠fault probability, 잠긴 회고 window와 사람 review/shadow/canary/rollback 요구는 계속 고정합니다.

## 2026-08-02 검증 반려 보완 — 실패 닫힌 CSV 계약

- 모든 코드 셀과 대응 그림 source는 수치 dtype·결측 뒤 `np.isfinite`를 검사하고, 모델·순위·비율 계산에는
  유한값만 전달합니다.
- 라벨 미사용 fixture는 `unavailable`/`not_applicable`, 미성숙 review는 `pending`+빈 fault를 유지합니다.
  잠긴 회고 label은 ISO 시각으로 파싱하고 `label_available_at > event_time`을 통과한 뒤에만 엽니다.
- `context_rule`의 정책 map에 없는 machine은 alert false로 흘리지 않고 즉시 거부합니다. monitor의
  baseline/current는 `event_time`·`machine`·`score`·`label_available_at` 결측을 역할별 schema gate에서
  함께 거부합니다.
- 프롬프트 하네스·구조·읽는 법은 유한값·sentinel·라벨 시점·미등록 설비 거부 계약을 실행 코드와 같은
  의미로 설명합니다.
- 정상 stdout 12/12, `inf` 반례 12/12, 라벨 상태·시점 반례 12/12, 미등록 machine과 baseline machine
  결측 반례를 실행 검증했습니다. source temp mirror도 정상 hash 6/6 동일, `inf` 6/6·라벨 6/6 실패입니다.
- `validate_notebook` 0, block/answer 12/12, slot answer 정확히 한 번 48/48입니다. canonical CSV와 WebP는
  변경하지 않았습니다.
