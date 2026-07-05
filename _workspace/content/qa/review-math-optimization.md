# 사전 검수 — math.optimization (최적화)

- **검수일**: 2026-07-04 · **검수자**: content-reviewer(에이전트, 사전 심사) · **대상 버전**: content_version 1 (status: in_review)
- **레슨 유형**: 개념 전용(content-schema §3) — 블록 정합·static_output·distractor 항목 **해당 없음**, 개념 품질만 심사.

## 판정: **통과 (사람 검수 준비됨)** — 직접 수정 1건(경미) · 지적 0건 · 사람 판단 플래그 3건

## 0. 직접 수정 기록 (경미 결함, 구조 변경 없음)
- **§6(ai-connections) master, GPT-3 학습률 대역**: "수억 파라미터 $\sim 6\times10^{-4}$" → "**1억대(125M)** 파라미터 $\sim 6\times10^{-4}$"로 수정. 근거: GPT-3 보고서(Brown 2020, Table 2.1)에서 $6.0\times10^{-4}$는 125M(=1.25억) 설정이고, 수억(350M~760M)대는 $2.5{\sim}3.0\times10^{-4}$ — 원문 표현이 한 단계 과대. 175B $\sim 6\times10^{-5}$는 정확(0.6e-4).

## 1. 수식·수치 정확성 — 전량 재계산 통과 (수정 후 결함 0)
| 위치 | 주장 | 재계산 결과 |
|---|---|---|
| §1 GD 스텝 | $f{=}w^2$, $\eta{=}0.1$: $w_1{=}0.8$($f{=}0.64$), $w_2{=}0.64$($f{=}0.4096$); 일반형 $(1-2\eta){=}0.8$ | 일치 ✓ |
| §1 학습률 경계 | $\eta{=}0.5$ 한 스텝 도달, $\eta{=}1.0$ 진동($-1$배), $\eta{>}1$ 발산 | 일치 ✓ |
| §2 불편추정 | $\mathbb{E}[g_{\mathcal{B}}]=\nabla L$ 유도, $\mathrm{Var}\propto 1/B$·표준편차 $1/\sqrt{B}$("4배 비용에 2배 정밀") | 정확 ✓ |
| §2 Robbins–Monro | $\sum\eta_t=\infty$, $\sum\eta_t^2<\infty$ (예 $\eta_t{=}1/t$) | 정확 ✓ |
| §3 Momentum | 재귀 전개 = 지수가중 합, 동일 방향 시 $g/(1-\beta)$ — $\beta{=}0.9$면 최대 10배 | 일치 ✓ |
| §3 Adam bias correction | $t{=}1$: $m_1{=}0.1g_1$, $/(1-0.9^1){=}g_1$ 복원; $\beta_2$ 과소분모 위험 서술 | 일치 ✓ |
| §4 cosine | $t{=}0\to\eta_{\max}$, $t{=}T\to\eta_{\min}$ 끝값 확인 | 일치 ✓ |
| §4 clip-by-norm | $g\cdot\min(1, c/\|g\|_2)$ — 방향 보존·norm 상한 | 정확 ✓ |
| §5 L2≡decay(SGD) | $w-\eta(\nabla L+\lambda w)=(1-\eta\lambda)w-\eta\nabla L$ 항등 | 일치 ✓ |
| §3·§5 AdamW | decoupled 갱신식 — Loshchilov & Hutter 2019 원식과 정합 | 정확 ✓ |

## 2. §2b 톤 — 통과
- **easy**: 안개 산/보폭 비유를 6개 절에서 일관 재사용(간보기 한 숟갈, 무거운 공, 맞춤 신발, 스트레칭·안전벨트, 고무줄·기출 암기, 설정표 읽기) — 서사 연속성 우수, 정의 나열 없음.
- **master**: 테일러 1차 유도→불편추정·확률근사 이론→Adam/AdamW 항별 해설→스케줄·클리핑 수식→L2 동치 붕괴 유도→실전 레시피 해석 + 인용 14건 — 전공·석사 깊이 도달. 각 수식에 "읽는 법" 부연으로 고등학생 추적 가능.

## 3. 구조 — 통과
섹션 6개 = sub_topics 6개 1:1(제목 동일) ✓. 전 섹션 양 깊이 비어있지 않음 ✓. `binds_cells` 없음 ✓. lesson.json: status `in_review`, manifest concept+notes만, prerequisites `["functions-and-differentiation"]` = curriculum 일치 ✓.

## 4. KaTeX — 통과
구분자·중괄호·`\left`/`\right` 전 구간 균형, 미지 명령 없음.

## 5. 민감 주제·오개념·일관성 — 통과
- **L2 vs weight decay**: SGD 동치 유도 → Adam에서 동치 붕괴(요동 큰 좌표 벌점 약화 — 왜곡 방향까지 정확) → AdamW decoupling — 흔히 틀리는 주제를 정확히 구분. §3 예고↔§5 본론 상호참조 정합.
- **PPO ratio clipping ≠ gradient clipping** 구분 명시(둘 다 사용한다는 실무 사실 포함) — 정확.
- **flat minima·implicit regularization**을 "가설/연구 중"으로 한정 표기 ✓ (notes.md 검수 포인트 3건 모두 확인 완료).
- easy↔master 일관: easy §3 "요동 큰 방향 보폭 축소" ↔ master $\sqrt{\hat v_t}$ 분모, easy §4 삼중 안전장치 ↔ master warmup 3근거 — 정합.

## 사람 판단 필요 플래그 (반려 아님)
1. **문체 불일치(트랙 수준)**: 본 레슨 경어체 vs functions-and-differentiation 평서체 — 통일 여부는 사람 결정.
2. **KaTeX `\text{}` 내 한글 3건**(§1 easy $w_{\text{새}}$, $w_{\text{지금}}$, $\text{기울기}$): 렌더러 strict 설정 확인 요망.
3. **citations 식별자 미해결**: `Cauchy1847-methode-generale` 등 14건이 식별자만 존재 — 참고문헌 DB 연동은 파이프라인 몫(notes.md 명기)이나 발행 전 해소 필요.

## 사람 검수자 요약 (3줄)
1. GD 스텝·Adam bias correction·L2≡decay 유도 등 수치 전량 파이썬 재계산 통과, GPT-3 학습률 대역 표현 1건만 직접 수정(수억→1억대(125M)).
2. L2 vs weight decay·PPO clipping 구분 등 민감 주제 정확, easy 비유 서사와 master 유도 깊이 모두 §2b 충족.
3. 확인 요청: 트랙 문체 통일, `\text{한글}` 렌더 설정, citations 식별자 14건의 참고문헌 DB 해소 시점.
