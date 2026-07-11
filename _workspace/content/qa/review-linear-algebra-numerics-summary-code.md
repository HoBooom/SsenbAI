# 사전 검수 노트 — math/linear-algebra-numerics: `summary` + `code_illustration` 신규 추가분

- **대상**: `_workspace/content/math/linear-algebra-numerics/concept.json` — 5개 섹션(matmul-transpose, rank-inverse, broadcasting, floating-point-stability, condition-number)에 정리 카드 + 예시 코드 추가. `ai-tensor-gpu`는 의도적 미부착.
- **검수자**: content-reviewer (사전 심사, 최종 사인오프는 사람)
- **기준**: content-pipeline quality-gates §5 + content-schema §3.1 + curriculum-authoring §2b
- **재확인 안 함(기계검증 신뢰)**: JSON 유효·미러 바이트 동일·tsc·게이트 형식 단언·static_output round-trip(5개 MATCH). 코드 재실행 안 함.
- **검수일**: 2026-07-06 / status=in_review 유지(발행 아님)

## 전체 판정: **조건부 통과 (CONDITIONAL PASS)**

교육적 정확성·정직성·코드↔공식 매핑·오개념 방지·미부착 판단은 전반적으로 **우수**. 하드 반려(오류·비현실 수치·조작된 출력·오개념 심기) 사유는 **없음**. 다만 **정리 카드 `symbols[]` 표의 기호 누락**이 3개 섹션에서 반복되는 **패턴 결함**이며, 이 챕터가 3개 챕터로 전파되는 템플릿이므로 전파 전 규칙 확정 + 이 챕터 선반영을 권고한다.

---

## 핵심 지적 (패턴): 정리 카드 `symbols[]` 누락 (조건부)

정리 카드는 학습자(특히 easy 깊이)가 본문 없이도 공식을 해독하는 자립적 참조물이다. 그런데 **카드에 실은 공식에 등장하는 기호가 `symbols[]` 표에 없는** 경우가 3개 섹션에 있다(§5 검수 기준의 "symbols … 과잉·**누락** 없음" 위반).

| 섹션 | 카드 공식에 등장 | `symbols[]` 표 | **표에 없는 기호** |
|------|------------------|----------------|--------------------|
| matmul-transpose | A,B,C,Aᵀ,k | A,B,C,Aᵀ,k | (완전 — 문제 없음) |
| **rank-inverse** | det, A, **a,b,c,d**(ad−bc·2×2 역행렬), rank, **n**(rank-nullity), A⁻¹ | rank(A),A⁻¹,det A,I | **a, b, c, d, n** |
| **broadcasting** | X,v / **a,b** ((a+b)ᵢⱼ=aᵢ+bⱼ) | X,v | **a, b** |
| floating-point | zᵢ,m,ε | zᵢ,m,ε | (완전 — 문제 없음) |
| **condition-number** | A,A⁻¹,**δx,x,δb,b**,κ,σmax,σmin | κ(A),‖A‖,σmax,σmin | **δx, δb, x, b** (필요시 A⁻¹) |

- **broadcasting:`symbols` — a,b 추가**: 두 번째 공식 `(a+b)ᵢⱼ=aᵢ+bⱼ`의 a(열벡터, 예 (2,1))·b(행벡터, 예 (1,3))가 표에 없다. "양쪽이 동시에 늘어나는" 사례는 broadcasting의 핵심 장면이므로 반드시 정의 권고. (참고: 카드는 이 둘을 a,b로, 코드는 col,v로, 표는 v로 불러 **명칭 드리프트**도 있음 — 표에 a,b를 넣으며 정렬 권장.)
- **condition-number:`symbols` — δx,δb 추가**: 두 번째 공식 `‖δx‖/‖x‖ ≤ κ(A)‖δb‖/‖b‖`의 δx·δb는 "오차 증폭"이라는 이 섹션의 존재 이유 그 자체인데 표에 없다. δx(해의 섭동), δb(우변 입력오차), x, b 정의 권고.
- **rank-inverse:`symbols` — a,b,c,d,n**: a,b,c,d는 2×2 성분의 관용 기호라 우선순위는 낮으나(관용상 자명), rank-nullity의 n(입력 차원)은 의미가 있어 추가 권장. 관용 기호를 생략하기로 정한다면 그 규칙을 명문화.

> **판단 근거**: 저작 노트(§3.1)의 "본문 등장 기호만"이라는 미니멀리즘은 옳으나, **카드에 실은 공식의 기호는 카드 안에서 해독 가능해야 한다**는 원칙과 충돌하는 지점이 생겼다. 두 가지 중 하나로 규칙 확정 필요: (A) 카드 공식에 등장하는 비-더미 기호는 모두 `symbols[]`에 넣는다, 또는 (B) 관용 성분기호(a,b,c,d)·섭동(δ)은 생략하되 note로 인라인 설명한다 — 어느 쪽이든 **템플릿 규칙으로 고정**해 3챕터에 일관 적용.

---

## 섹션별 상세

### 1. matmul-transpose — **통과**
- one_liner 정확(행렬곱+전치 2개념, 1문장). formulas(Cᵢⱼ 정의·(AB)ᵀ=BᵀAᵀ) 본문과 정합. symbols 완전 커버. media `matmul-stepper` 실재·bound 일치.
- 코드: A@B, (A@B).T, B.T@A.T — (AB)ᵀ=BᵀAᵀ를 정직하게 눈으로 확인. explanation_md가 Cᵢⱼ 공식·1×5+2×7=19·[[19 43][22 50]] 매핑 정확.
- **오개념 방지 우수**: (AB)ᵀ=AᵀBᵀ로 착각하기 쉬운 순서 규칙을 코드로 반증. 좋음.

### 2. rank-inverse — **조건부**(symbols: a,b,c,d,n)
- one_liner·formulas(det=ad−bc·2×2 역행렬·rank-nullity) 본문과 정합. media 없음 — 대응 viz 부재로 생략은 **타당**(억지 신규 viz 금지 원칙 준수).
- 코드: inv(A)·A@inv(A)=I·matrix_rank([[1,2],[2,4]])=1 — det=1, A⁻¹=[[1,-1],[-1,2]] 매핑 정확. 정직·결정론.
- 유일 지적: 위 symbols 누락(a,b,c,d,n).

### 3. broadcasting — **조건부**(symbols: a,b)
- one_liner("도장 찍기") 본문 비유와 정합. formulas 2개 정확. media `broadcasting-viz` 실재.
  - 참고(무결점, 인지만): viz params는 (3,1)+(1,4)→(3,4)인데 카드/코드 예시는 (2,1)/(2,3)·(2,3)+(3,). 같은 개념의 대표 시각화라 결함 아님(수치 일치 불요).
- 코드: X+v·col+v — 두 print가 두 공식에 각각 대응, explanation_md 매핑 정확. static_output 검증됨.
- 지적: 위 symbols 누락(a,b).

### 4. floating-point-stability — **통과**
- one_liner(근사값+계산순서 설계) 정확. formulas(log-sum-exp·ε₆₄=2⁻⁵²) 본문 유도와 정합. symbols 완전. media 없음 — 대응 viz 부재로 생략 타당.
- **핵심 설계 판단 — 오버플로 "시연 아닌 서술"**: 코드가 naive `exp(z)`(inf/RuntimeWarning)를 실제로 실행하지 않고 **주석 + explanation_md로만** 오버플로를 설명하고 안정화 결과만 print. → **교육적으로 타당**하다고 판정. 근거: (1) inf/경고는 stderr로 새어 static_output round-trip을 오염시키고 비결정적으로 보임, (2) 주석·explanation이 위험을 명시적으로 서술해 학습자가 오버플로 존재를 인지함. **사람 검수자 주의환기용 플래그**(defect 아님): 일부 검수자는 "실패를 눈으로 보여주는" 편을 선호할 수 있으니 인지만.
- 교육적 보너스: p.sum()=0.9999999999999999 출력이 "근사값" 교훈을 재강화. 좋음.

### 5. condition-number — **조건부**(symbols: δx,δb,x,b)
- one_liner("오차 증폭 배율") 정확. formulas 3개(κ=‖A‖‖A⁻¹‖·상대오차 상한·σmax/σmin) 본문 유도와 정합. media `condition-number`("가위 두 날"·단위원→타원) 정합.
- 코드: A=[[1,1],[1,1.0001]]·cond(A)=40002 — κ₂=σmax/σmin을 직접 계산. explanation이 "최대 약 4만 배 증폭"으로 **상한**임을 정확히 프레이밍(본문의 실측 2.8×10⁴ vs 상한 4.0×10⁴ 구분과 모순 없음 → 오개념 없음).
  - 참고(무결점): 이 코드는 5개 중 가장 얇음(현상=해의 점프를 시연하지 않고 지표 값만 계산). 본문 master가 (1,1)→(0,2) 점프를 상세히 다루므로 카드 코드의 최소성은 허용. 전파 시 "카드 코드는 지표만 계산 vs 현상 시연"의 밀도 기준을 정해두면 일관성↑.
- 지적: 위 symbols 누락(δx,δb,x,b).

---

## 미부착 판단(ai-tensor-gpu) — **적정**
- "딥러닝=행렬곱 기계" **종합/개관** 섹션. 한 줄 대표공식·소규모 결정론 numpy로 억지 환원 불가(§2c 준수). `summary`·`code_illustration` 생략은 옳은 판단. 억지로 붙였다면 오히려 감점 대상.
- 반대로, 부착한 5개 섹션에 **억지 코드화는 없음** — 모두 정직하게 공식+소규모 numpy로 환원되는 개념.

---

## 3챕터(data-representation, functions-and-differentiation, optimization) 전파 전 반드시 처리

1. **[필수] `symbols[]` 커버리지 규칙 확정 + 이 챕터 선반영** — 카드 공식에 등장하는 비-더미 기호의 표 등재 규칙을 (A)전량 등재 / (B)관용·섭동 기호 note-인라인 허용 중 하나로 고정. 우선 이 챕터의 broadcasting(a,b)·condition-number(δx,δb)를 반영(rank-inverse의 n 권장, a,b,c,d는 규칙에 따름).
2. **[규칙화] 종합/개관 섹션 미부착 패턴** — 각 챕터 말미 "AI 연결/종합" 섹션은 카드·코드 미부착을 기본값으로. (ai-tensor-gpu 선례 그대로.)
3. **[규칙화] media 재사용-only, 억지 신규 viz 금지** — 대응 viz 없는 섹션(rank·floating-point 선례)은 `summary.media` 생략. 좋은 원칙이니 3챕터에 그대로 적용.
4. **[규칙화] 수치적 위험 코드의 "서술>시연" 표준** — 오버플로/경고/비결정 출력을 내는 실패는 실행하지 말고 주석+explanation으로 서술, static_output은 깨끗·결정론 유지(floating-point 선례). 이 판정을 표준으로 문서화.
5. **[권장] 카드 코드 밀도 기준** — "지표 값만 계산"(condition-number) vs "현상 시연"(matmul) 사이의 최소 밀도 가이드를 정해 챕터 간 편차 축소.
6. **[권장] 카드·코드·표 간 명칭 일관** — 같은 대상을 카드는 a/b, 코드는 col/v, 표는 v로 부르는 드리프트(broadcasting) 방지. 한 섹션 내 기호명 통일.

## 사람 검수자에게 (review_tasks.notes 첨부용 요약)
- 정확성/정직성/출력 정합/오개념 방지: 문제 없음(하드 반려 사유 없음).
- 조치 대상 1건(반복): 카드 `symbols[]` 3개 섹션 기호 누락 — broadcasting(a,b), condition-number(δx,δb,x,b), rank-inverse(n; a,b,c,d 규칙 결정). 저작자 반영 후 재확인 권장.
- 인지만(무결점): floating-point의 오버플로 "서술 아닌 시연" 설계는 의도적·타당. condition-number 카드 코드 최소성 허용.
