# 사전 검수 — math.functions-and-differentiation (함수와 미분)

- **검수일**: 2026-07-04 · **검수자**: content-reviewer(에이전트, 사전 심사) · **대상 버전**: content_version 1 (status: in_review)
- **레슨 유형**: 개념 전용(content-schema §3 신설 규칙) — 블록 정합·static_output·distractor 항목 **해당 없음**, 개념 품질만 심사.

## 판정: **통과 (사람 검수 준비됨)** — 수정 0건 · 지적 0건 · 사람 판단 플래그 3건

## 1. 수식·수치 정확성 — 전량 재계산 통과 (결함 0)
master의 모든 수치 예제를 파이썬으로 직접 재계산:

| 위치 | 주장 | 재계산 결과 |
|---|---|---|
| §2 chain rule | $z=(3x+1)^2$, $x{=}1$: $f'(4)\cdot3=24$; 수치검산 $z(1.001)=16.024009$, 변화율 $24.009$ | 일치 ✓ |
| §3 gradient | $f=x^2y$ @$(2,3)$: $\nabla f=(12,4)$; 전방검산 $12.03$/$4.00$ | 일치 ✓ |
| §4 Hessian | $[[6,4],[4,0]]$, 대칭·비대각 $2x=4$ | 일치 ✓ |
| §5 전방차분 | $h{=}10^{-4}$: $12.0003$, 오차 $3h=3\times10^{-4}=\frac{1}{2}f''h$ ("정확히 일치" 주장까지 참 — $x$에 대해 2차식이라 $f'''{=}0$) | 일치 ✓ |
| §5 중심차분 | 정확히 $12$ (오차항 소멸) | 일치 ✓ |
| §5 최적 $h$ | $\sqrt{\epsilon}\approx10^{-8}$, $\epsilon^{1/3}\approx6\times10^{-6}$ (float64) | 일치 ✓ |
| §1 | $32{\times}32{\times}3=3072$; 무활성화 2층 합성 = 단일 선형 유도 | 일치 ✓ |

유도 논리: §2 선형근사 2회 적용의 chain rule 유도, §3 방향미분+코시–슈바르츠의 최급상승 증명, §4 Jacobian 연쇄 차원 검증($m{\times}k \cdot k{\times}n$), §6 2층 backprop($\delta$ 정의→역전파식→외적 gradient, 차원 자동 검증 포함) 모두 정확. 기호 미정의 없음 — 모든 기호($e_i$, $\partial$, $\circ$, $\odot$, $\delta^{(l)}$ 등)가 첫 등장 시 정의됨. matrix calculus 혼합 규약(분자 레이아웃 + gradient 열벡터)을 명시적으로 선언하고 유파 차이를 경고 — 모범적.

## 2. §2b 톤 — 통과
- **easy**: 6/6절 모두 비유 주도(자판기→빵 공장/기어비→안개 산/믹싱 콘솔→계기판·손잡이 기계→계산기 검산→책임 릴레이). 수식 최소. 정의 나열 없음.
- **master**: 극한 정의→선형근사→chain rule 유도→최급방향 증명→Jacobian/Hessian→Taylor 오차 해석→2층 backprop 전 유도 + 논문 인용 4건(Petersen, Pearlmutter, Rumelhart, Baydin) + 엣지케이스(ReLU 서브그래디언트, vanishing/exploding, HVP, 레이아웃 유파) — 전공·석사 깊이 도달, **얕지 않음**. 유도 각 스텝에 "왜 이 항인지" 부연(예: 역전파의 $(W)^\top$이 붙는 이유), 고등학생 추적 가능.

## 3. 구조 — 통과
- 섹션 6개 = curriculum.json sub_topics 6개와 제목 1:1 일치, id 케밥 정합.
- 전 섹션 easy/master 양쪽 비어있지 않음. `binds_cells` 없음 ✓. lesson.json: status `in_review`, manifest concept+notes만, prerequisites `["linear-algebra-numerics"]` = curriculum 일치 ✓.

## 4. KaTeX — 통과
`$`/`$$` 짝, 중괄호, `\left`/`\right`(\leftarrow 오탐 제외), bmatrix 환경 전 구간 균형. 미지 명령 없음.

## 5. 오개념·일관성 — 통과
"입력 $x$가 아니라 파라미터 $\theta$로 미분" 오개념을 §1에서 선제 교정. easy의 "gradient 반대 방향" 직관 ↔ master의 코시–슈바르츠 증명 정합. §3–§5를 관통하는 손계산 앵커($f=x^2y$ @$(2,3)$) 수치 사슬 전 구간 일관(notes.md 검수 포인트 확인 완료).

## 사람 판단 필요 플래그 (반려 아님)
1. **문체 불일치(트랙 수준)**: 본 레슨은 평서체("~이다"), optimization 레슨은 경어체("~입니다"). 트랙 스타일 가이드 부재 — 통일 여부는 사람 결정.
2. **KaTeX `\text{}` 내 한글 1건**(§5 `\underbrace{...}_{\text{오차}}`): KaTeX strict 모드 설정에 따라 경고 가능 — 프론트 렌더러 설정 확인 요망.
3. **§4 "안장점이 극소점보다 압도적으로 흔하다"** — 정확한 서술이나 인용 없음(Dauphin et al. 2014 추가 여지). 필수 아님.

## 사람 검수자 요약 (3줄)
1. 수치·유도 전량 파이썬 재계산 통과, 구조·KaTeX 결함 0 — 수정 없이 통과 판정.
2. easy 비유 밀도·master 전공 깊이 모두 §2b 기준 충족, 손계산 앵커가 3·4·5절을 일관되게 관통.
3. 확인 요청: 트랙 문체 통일(평서체 vs 경어체), `\text{한글}` 렌더 설정, 안장점 서술 인용 추가 여부.
