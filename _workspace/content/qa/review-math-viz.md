# 사전 검수 — math 트랙 4레슨 시각화 에셋 12개

- 검수일: 2026-07-05 · 검수자: content-reviewer(에이전트, 사전 심사)
- 대상: `_workspace/content/math/{data-representation,linear-algebra-numerics,functions-and-differentiation,optimization}/visualizations/` — index.json 4개 + HTML 12개
- 기준: `docs/content-schema.md` §6, content-pipeline quality-gates §5(3. viz 샌드박스), apple-design-system 토큰 규칙

## 판정: **통과** (경미 결함 4건 직접 수정 완료 · 사람 판단 필요 2건 플래그)

---

## 1. 기계 게이트 재확인 (파이썬 스캔) — 전건 통과

| 단언 | 결과 |
|---|---|
| 외부 네트워크 참조(src/href/url()/fetch에 http(s)) 0건 | 통과 — `http://www.w3.org/2000/svg`는 SVG XML 네임스페이스 상수(네트워크 아님), 허용 |
| 인라인 hex 0건 (`var(--x, #폴백)` 허용) | 통과 — 잔여 hex는 전부 CSS `var(--token, #폴백)` 또는 JS `css('--token', '#폴백')` 토큰-우선 폴백. `#8320` 류 매치는 10진 HTML 엔티티(`&#8320;` 아래첨자, `&#9654;` 재생 아이콘) 오탐 |
| `iframe_attrs == "allow-scripts"` (allow-same-origin 금지) | 12/12 통과 |
| `csp` 존재 | 12/12 통과. 참고: `lr-schedule`만 `script-src` 없음 — 해당 에셋은 `<script>` 0개(정적 SVG)라 **의도적으로 더 엄격한 CSP**, 정합 |
| `max_height_px ≤ 480` | 12/12 통과 (400~480) |
| asset 파일 존재 | 12/12 통과 |
| `bound_section` ↔ concept.json 섹션 id | 12/12 일치 |
| concept.json `media` ↔ index `id` (easy/master 양 깊이) | 12/12 상호 일치, 고아 참조 없음 |

## 2. 수학 정확성 검산 — 전건 통과 (하드코딩 아님, 실제 계산 확인)

- **norm-distance**: L1=|x|+|y|, L2=√(x²+y²), L∞=max(|x|,|y|) 정의대로 계산. 등고선(마름모/원/정사각형) 기하 정확. (0,0)일 때 등고선 스킵 처리 있음.
- **cosine-similarity**: cos = a·b/(‖a‖‖b‖) 실계산. acos에 [-1,1] 클램프로 NaN 방지. "b 길이를 바꿔도 점수 불변" 실연 성립.
- **tensor-shapes**: (2,3,4) 텐서 1..24 실데이터, 하위 단계가 그 부분집합 — 계단 서사 일관.
- **matmul-stepper**: 3중 루프 실계산. A(2×3)·B(3×2) → C=[[58,64],[139,154]] 검산 일치. 스텝별 행/열 하이라이트 인덱스 정확.
- **broadcasting-viz**: (3,1)+(1,4) 규칙(길이 1 축 확장) 실계산, 결과 (3,4) 검산 일치.
- **condition-number**: σ = √(AᵀA 고유값) — M 성분·특성방정식·고유벡터 공식(vx=λ−m22, vy=m12) 검산 정확. κ=σmax/σmin, 특이(σmin≈0) 시 κ=∞ 표시 처리. 타원은 단위원 점들을 실제 A에 통과시켜 그림. 화살표 길이 = σ₁, σ₂ 정확.
- **tangent-slope**: f'=2x(참값) vs 전방차분 (f(x₀+h)−f(x₀))/h = 2x₀+h. x²에서 오차가 정확히 h가 되는 성질을 그대로 노출("h만큼 더 크게 잼") — 교육적으로 우수.
- **chain-rule-pipeline**: u=x², y=sin(u), g'=2x, f'=cos(u), 전체 배율 = g'·f' 실계산. 초기값(x₀=0.8 → 1.60×0.80=1.28) 검산 일치.
- **gd-simulator**: w←w−η·2w 실계산. 수렴 판정 배율 |1−2η| 정확(η=0.5 한 스텝, η<0.5 단조, 0.5<η<1 진동 수렴, η=1 제자리, η>1 발산). 발산 시 1e6 가드 + 지수 표기 + "화면 밖" 캡션.
- **momentum-adam-race**: grad=(x,25y) 정확. SGD/Momentum(v←βv+g, θ←θ−ηv)/Adam(1차·2차 모멘트 + bias correction m̂=m/(1−β₁ᵗ)) 갱신식 전부 표준형 실계산. 파라미터가 index.json params와 완전 일치. 등고선 타원 rx=√(2c/A), ry=√(2c/B) 정확. 안정성 검산: SGD y축 배율 −0.5(지그재그 수렴), Momentum 복소근 |λ|≈0.949(스윙 수렴) — 서사와 동역학 일치.
- **lr-schedule**(정적 SVG): 경로 좌표를 공식 대비 표본 검산 — t=0/100(워밍업 선형), t=500(η=0.5868), t=550(η=0.5), t=1000(η=0) 전부 x=52+0.652t, y=226−200η에 정확히 일치. step decay 계단(1→0.1→0.01) 좌표 정확.

## 3. 교육 정합 — 통과

- 12건 모두 바인딩 섹션 본문과 용어·기호·비유 일치 확인: 택시/맨해튼(L1)↔norm 섹션, 취향·방향(코사인)↔similarity 섹션, 도장 찍기↔broadcasting 섹션, 거의 평행→κ 폭발↔가위 비유, 곱해서 더하기↔matmul 섹션, 민감도 곱↔연쇄법칙, 가장 가파른 오르막/−∇f↔gradient 섹션, 전방차분 검산↔gradient-check, η·발산↔경사하강, 지그재그/관성/축별 보폭↔momentum-adam, warmup+cosine/계단 감쇠↔lr-schedule(개념 본문에 L∞·step decay 언급 존재 확인).
- 라벨·캡션 전부 한국어, easy 독자용 조작 안내 문구("~해 보세요") 포함. 수치 readout이 항상 공식과 함께 표기되어 조작만으로 의미 전달됨.

## 4. UX 점검 및 조치

### 직접 수정 (경미 결함 4건 — 구조 변경 없음)
| 파일 | 문제 | 수정 |
|---|---|---|
| `functions-and-differentiation/visualizations/chain-rule-pipeline.html` | 파동 진폭 scale=26px → x₀=2.0에서 진폭 4×26=104px가 캔버스 절반(75px)을 넘어 클리핑 | scale 26→18 (최대 72px ≤ 75px) |
| `optimization/visualizations/momentum-adam-race.html` | 초기 손실 readout 하드코딩 76.9 — 실제 loss(START)=0.5(2.4²+25·1.6²)=34.88 (렌더 시 덮어써지나 오타) | 76.9→34.88 ×3 |
| `optimization/visualizations/lr-schedule.html` | 계단 주석 "×0.1"/"×0.01" 불일치 — 두 번째 감쇠도 ×0.1이며 0.01은 결과 수준 | "η = 0.1"/"η = 0.01"(결과 수준)로 통일 |
| `linear-algebra-numerics/visualizations/broadcasting-viz.html` | 캡션 "2행 3열 = 20+4=24"가 0-기반 인덱스인데 한국어 관행(1-기반)과 충돌 | "결과[2][3] = a[2]+b[3] (번호는 0부터)"로 명시 |

### 사람 판단 필요 (플래그 — 수정하지 않음)
1. **condition-number.html**: 성분 극단값(예: a=b=c=d=3, σmax=6)에서 타원이 캔버스(반폭 150px, UNIT=34 → 204px)를 벗어남. 코드 주석의 "3×√2 대비 여유" 근거는 스펙트럴 norm 상한(프로베니우스 ≤6)을 과소평가. UNIT 축소는 일반 케이스 가독성을 해치는 트레이드오프라 보류 — 클리핑 허용 여부/κ readout으로 충분한지 사람 확인 요망.
2. **gradient-field.html**: `mousemove` 전용 — 터치 기기에서 hover 조작 불가(초기 상태 (1,1)은 표시됨). MVP 대상 기기 정책에 따라 touchmove 추가 여부 결정 요망.

---

## 사람 검수자 요약 (3줄)
1. 12개 에셋 전건 기계 게이트(샌드박스·CSP·외부참조 0·토큰 폴백만·바인딩 정합) 통과, 수식·갱신식·정적 SVG 좌표까지 수치 검산 전건 정확 — 하드코딩 결과 없음(lr-schedule은 정적 plot이나 좌표가 공식과 일치함을 검산).
2. 경미 결함 4건(파동 클리핑 scale, 초기 손실 오타 76.9→34.88, 계단 라벨 불일치, 0-기반 인덱스 캡션)은 직접 수정 완료 — 위 표의 파일만 diff 확인하면 됨.
3. 열린 판단 2건: condition-number 극단값 타원 클리핑 허용 여부, gradient-field 터치 미지원 — 기기 정책 확정 후 결정 바람.
