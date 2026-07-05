# 사전 검수 노트 — math.data-representation (데이터의 수학적 표현)

- **대상**: `_workspace/content/math/data-representation/` (lesson.json / concept.json / notes.md)
- **레슨 유형**: 개념 전용(content-schema §3) — 블록 정합·static_output·distractor 항목 **해당 없음**, 개념 품질만 심사
- **대조 원천**: curriculum.json math L1 `data-representation`(sub_topics 6·key_concepts 9·ai_links 5), content-schema §3, curriculum-authoring §2b
- **검수자**: content-reviewer (사전 심사) · 검수일: 2026-07-04

## 판정: **통과** (경미 수정 1건 직접 반영, 참고 지적 4건 — 발행 차단 사유 없음)

---

## 1. 항목별 심사 결과

### 1-1. 수식·수치 정확성 — 통과 (전수 재계산, 오류 0건)
master 전 섹션의 수치 예제를 파이썬으로 독립 재계산하여 전부 일치 확인:
- §2: $2\mathbf{x}+\mathbf{y}=(6,9,12)$ ✓
- §3: $64{\times}28{\times}28{\times}1=50{,}176$ ✓ · $224{\times}224{\times}3=150{,}528$ ✓ · FC 파라미터 $10{\times}784+10=7{,}850$ ✓ · $(2,3)(3,2){\to}(2,2)$ / $BA{\to}(3,3)$ ✓
- §4: $\|(1,2,2)\|_2=3,\ \|\cdot\|_1=5,\ \|\cdot\|_\infty=2$ ✓ (부등식 $2\le3\le5$ ✓) · $d_2=5,\ d_1=7$ ✓
- §5: $(3,4)\cdot(4,3)=24 \Rightarrow \cos=0.96$ ✓ (각도 약 16.3° ✓, 실제 16.26°) · 취향 벡터 유클리드 거리 $\approx74.2$ ✓ (√5508=74.22)
- §6: 임베딩 예제 내적 0.74, norm 0.906/0.831, sim 0.98 vs 0.11 ✓
- 유도 검증: 코사인 법칙→내적 등식, 단위벡터 거리 $2(1-\cos\theta)$, metric 공리의 norm 공리 유도, $L_p{\to}L_\infty$ 극한 직관, Cauchy-Schwarz에 의한 $[-1,1]$ 범위 — 논리 비약·기호 미정의 없음(모든 기호 첫 사용 시 정의됨: $\in,\subset,\cap,\emptyset,\prod,\lVert\cdot\rVert,\theta$ 등).

### 1-2. §2b 톤 — 통과
- easy: 섹션마다 주도 비유 존재(사진첩=집합, 성적표/엑셀=벡터·행렬, 택배 상자·레고=shape, 택시=L1, 손전등=코사인, 의미의 지도=임베딩). 정의 나열형 없음.
- master: 전공 수준 도달(norm 공리계, $L_p$ 가족과 극한, 코사인 법칙 유도, 단위 공 기하와 Lasso/Ridge 희소성, one-hot 직교성→분포 가설, ANN/vector DB/RAG 파이프라인, 인용 4건) + 친절함 유지(유도 각 스텝에 "왜"가 붙음, "분모가 길이를 나눠 없애 버리기 때문에" 등). 압축·건조 서술 없음. 얕음 아님.
- 두 깊이 모두 고등학생 추적 가능 수준.

### 1-3. 구조 — 통과
- 섹션 6개 = curriculum.json sub_topics 6개와 제목·순서 1:1 일치. key_concepts 9개 전부 배치(집합§1, 스칼라·벡터·행렬·텐서§2, shape§3, norm·거리§4, similarity§5). ai_links 5개 §6에서 전부 회수.
- easy/master 양쪽 비어있지 않음(easy 875~1,145자 / master 2,399~3,284자). `binds_cells` 없음 ✓.
- lesson.json: `status: in_review` ✓, manifest `concept`+`notes`만 ✓, prerequisites `[]` = 커리큘럼 일치 ✓.

### 1-4. KaTeX — 통과
사용 명령 전수 추출 결과 표준 KaTeX 지원 범위만 사용(`\lVert \rVert, \mathbb, \mathcal, \prod, \begin{pmatrix}, \text{한글}, \cap, \emptyset, °(U+00B0)` 등). 미지원 매크로 0건.

### 1-5. 오개념·easy↔master 일관성 — 통과
- "딥러닝 텐서 vs 수학(미분기하) 텐서" 구분을 명시적으로 짚음(§2 master) — 오개념 예방 서술로 우수.
- 채널 축 관례(TF channels-last / PyTorch channels-first) 현행 기본값과 일치.
- easy와 master 간 상충 주장 없음(easy의 "직선 거리/택시" 직관이 master의 $L_2/L_1$ 정의와 정확히 대응).

---

## 2. 직접 수정 내역 (문구 수준 — 저작자 확인 요망)

| # | 위치 | 수정 전 | 수정 후 | 사유 |
|---|------|---------|---------|------|
| F1 | §4 norm-and-distance / master | "$\|x\|_1=\sum_i\|x_i\|$(절댓값의 합 — 맨해튼 **거리**)" | "…(절댓값의 합 — 맨해튼 **norm**)" | norm 정의 자리에서 '거리'로 지칭하면 같은 절에서 구분해 가르치는 norm↔거리 개념이 흐려짐. easy는 이미 "맨해튼 norm"으로 표기 — 용어 통일 |

구조 변경·섹션 삭제 없음. JSON 유효성 재검증 완료.

---

## 3. 참고 지적 (반려 아님 — 사람 검수자/저작자 판단)

| # | 위치 | 내용 |
|---|------|------|
| N1 | §2 master | 텐서의 축 개수를 "차수(order) 또는 딥러닝 관용어로 rank"로 소개 — 다음 레슨(linear-algebra-numerics §2)의 행렬 rank(선형독립 열 수)와 용어 충돌. 어느 한쪽에 한 줄 상호 구분("행렬의 rank와는 다른 관용어") 추가 권장. **사람 판단 필요** |
| N2 | §6 master | 유사도 계산 중간값 "0.906×0.831≈0.753"은 표시된 반올림 중간값 기준으로 일관(정밀값 0.7522, 최종 0.98은 동일) — **결함 아님**. 사람 검수자가 정밀 재계산 시 0.752가 나와도 혼동하지 말 것 |
| N3 | 문체 | 본 레슨은 합니다체. math 트랙 4레슨이 합니다체 2(본 레슨·optimization) vs 한다체 2(linear-algebra-numerics·functions-and-differentiation)로 분열, 레퍼런스 레슨(cv/image-classifier-cnn)은 한다체. 표준 문서에 규정 없음 → **트랙 발행 전 문체 통일 정책 결정 필요(사람 판단)**. 선행→후행 레슨 이동 시 학습자가 문체 전환을 바로 체감하는 지점 |
| N4 | citations | `Strang-linear-algebra`·`Deisenroth2020-…`·`Goodfellow2016-…`·`Mikolov2013-…` 키가 전역 서지 레지스트리 미확정 상태(저작 노트에도 기재) — 레지스트리 확정 시 키 정합 재확인 |

---

## 4. 사람 검수자용 요약 (3줄)

1. 개념 전용 레슨 — 수치 예제 전수 재계산 일치(오류 0), sub_topics 1:1·key_concepts/ai_links 완전 커버, §2b 톤(easy 비유·master 전공 깊이+친절함) 충족: **통과**.
2. 검수자 직접 수정 1건(맨해튼 '거리'→'norm' 용어 통일) — diff 확인만 필요.
3. 잔여 판단거리 2건: 텐서 rank(관용어)↔행렬 rank 용어 충돌 상호 참조 여부, math 트랙 문체(합니다체/한다체 2:2 분열) 통일 정책.
