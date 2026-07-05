# 사전 검수 노트 — math 트랙 세부 목차 (sub_topics.json)

- **대상**: `_workspace/content/math/sub_topics.json` (schema `math-subtopics.v1`, 11챕터 × 6항목)
- **대조 원천**: `_workspace/content/curriculum.json` math 트랙 L1 (11레슨의 description / key_concepts / ai_links)
- **심사 범위**: 커리큘럼 맵 수준 — 교육 품질(톤·커버리지·흐름·정확성·일관성)만. 블록 정합 항목은 해당 없음(레슨 본문 아님).
- **검수자**: content-reviewer (사전 심사) · 검수일: 2026-07-04

## 판정: **통과** (경미 수정 2건 직접 반영, 참고 지적 5건 — 발행 차단 사유 없음)

---

## 1. 항목별 심사 결과

### 1-1. 설명 친절성(톤) — 통과
- §2b 기준(처음 배우는 고등학생 페르소나) 충족. 66개 summary 전수에서 전문용어는 첫 등장 시 괄호 병기 또는 한 줄 풀이 동반(예: "숫자 목록(벡터)", "합이 1인 확률로 바꾸는 softmax", "잠재변수(latent variable)").
- 비유·직관이 적재적소(경사하강 "안개 낀 산", GAN "위조범과 감별사", layer norm "다림질", regularization "브레이크"). 정의 나열형·건조한 압축 서술 없음.
- "무엇을 배우는지 + 왜 필요한지" 2문장 구조가 전 챕터에서 유지됨.

### 1-2. 커버리지 — 통과 (경미 지적 4건, 아래 §3)
- 11챕터의 key_concepts 전수 대조 결과 **누락 개념 없음**. 모든 key_concept이 세부 목차 title 또는 summary에 자연스럽게 배치됨(예: matrix calculus → Jacobian/Hessian 항목 summary, 수치 안정성 → 부동소수점 항목).
- ai_links는 각 챕터 6번째 "AI 연결:" 조망 항목이 종합. 4개 챕터에서 ai_links 일부가 명시되지 않음(§3 참고 지적 — 조망형 요약의 특성상 반려 사유 아님).

### 1-3. 흐름 — 통과
- 전 챕터가 "기초 표현·정의 → 핵심 연산 → 안정성·실전 요령 → AI 연결 조망" 순서를 유지. 마지막 항목이 항상 "AI 연결:" 접두로 통일되어 학습자가 챕터의 귀결점을 예측 가능.
- 챕터 간 연결도 자연스러움: broadcasting을 condition number 앞에 배치(코드 문법 → 수치 진단), gradient check를 backprop 조망 직전 검산 항목으로 배치 — authoring_notes에 의도 명시됨.
- 챕터 description 문장 재사용 없음(전수 대조 확인).

### 1-4. 정확성 — 통과 (2건 직접 수정, §2)
- gradient 반대 방향 = 최속 하강, score = 데이터 밀도가 높은 방향, ELBO = 하한 최적화, calibration = 신뢰도-정확도 일치, SVD 회전·늘리기·회전 등 핵심 직관 서술 모두 정확.
- 오개념 유발 가능 표현 2건 발견 → 문구 수준이므로 직접 수정(§2).

### 1-5. 일관성 — 통과
- title 스타일: 한글 우선 + 필요시 영문 병기, "주제 — 부제" 패턴이 주류이고 병기형("합성함수와 연쇄법칙 (chain rule)")이 혼재하나 자연스러운 범위. AI 연결 항목 접두 11/11 통일.
- summary 길이 1~2문장 66/66 준수. 챕터 slug 키 11개가 curriculum.json L1 레슨 slug와 1:1 일치 확인.

---

## 2. 직접 수정 내역 (문구 수준 — 검수자 반영, 저작자 확인 요망)

| # | 위치 | 수정 전 | 수정 후 | 사유 |
|---|------|---------|---------|------|
| F1 | `advanced-linalg-dimreduction` 항목 2 (고유값·고유벡터) | "크기만 **늘어나는** 특별한 벡터" | "크기만 **바뀌는(늘거나 줄어드는)** 특별한 벡터" | 고유값의 절대값이 1보다 작으면 벡터는 줄어듦. "늘어나는"은 고유값이 항상 확대 배율이라는 오개념을 심을 수 있음 |
| F2 | `generalization-high-dim` 항목 4 (고차원의 저주) | "**확률값이** 평균 근처로 몰리는 집중 현상" | "**확률변수의 값이** 평균 근처로 몰리는 집중 현상" | concentration은 확률변수의 실현값이 기대값 근처로 몰리는 현상. "확률값"은 확률(probability) 자체가 몰린다는 오독 여지 |

구조 변경·항목 삭제 없음. 두 수정 모두 summary 문구 교체만.

---

## 3. 참고 지적 (반려 아님 — 사람 검수자 판단 참고)

| # | 챕터 | 항목 | 내용 |
|---|------|------|------|
| N1 | `advanced-linalg-dimreduction` | 6 (AI 연결) | ai_links의 **LSA**가 미언급. 대신 LoRA(ai_links에 없는 최신 소재)가 포함됨 — 저랭크 응용으로 적절한 현대화이나, LSA를 넣을지·ai_links를 갱신할지는 사람 판단 필요 |
| N2 | `transformer-math` | 6 (AI 연결) | ai_links의 **multimodal AI**가 명시되지 않음(토큰·패치·노드·아이템 열거로 부분 암시). 한 구절 추가 여지 |
| N3 | `optimization` | 6 (AI 연결) | ai_links의 **GNN 학습**이 미언급(LLM ft·diffusion·RL은 커버). 조망 항목의 열거 밀도상 생략 가능 범위 |
| N4 | `information-theory-loss` | 6 (AI 연결) | ai_links의 **diffusion objective**가 미언급(분류·LM loss·distillation·RLHF는 커버) |
| N5 | `functions-and-differentiation` | 2 | "층층이 쌓인 신경망을 미분할 수 있는 **유일한** 열쇠" — 동기 부여용 과장으로 허용 범위라 판단해 유지. 표현 완화 여부는 사람 판단 |

N1~N4는 공통적으로 "AI 연결 조망 항목이 ai_links를 100% 열거하지는 않음" 패턴. 조망형 항목의 가독성(1~2문장 제약)과 상충하므로 일괄 반영보다 선별 판단 권장.

---

## 4. 사람 검수자용 요약 (3줄)

1. 11챕터 × 6항목 전수 심사 — key_concepts 누락 없음, §2b 고등학생 톤 충족, 흐름·스타일 일관: **통과**.
2. 오개념 여지 문구 2건(고유값 "늘어나는", concentration "확률값")은 검수자가 직접 수정 완료 — diff 확인만 필요.
3. 잔여 판단거리는 AI 연결 항목의 ai_links 부분 생략 4건(LSA·multimodal·GNN·diffusion objective) — 반영 여부만 결정하면 발행 가능.
