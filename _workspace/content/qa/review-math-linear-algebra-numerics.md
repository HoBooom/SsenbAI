# 사전 검수 노트 — math.linear-algebra-numerics (선형대수 기초와 수치계산)

- **대상**: `_workspace/content/math/linear-algebra-numerics/` (lesson.json / concept.json / notes.md)
- **레슨 유형**: 개념 전용(content-schema §3) — 블록 정합·static_output·distractor 항목 **해당 없음**, 개념 품질만 심사
- **대조 원천**: curriculum.json math L1 `linear-algebra-numerics`(sub_topics 6·key_concepts 7·ai_links 4), content-schema §3, curriculum-authoring §2b
- **검수자**: content-reviewer (사전 심사) · 검수일: 2026-07-04

## 판정: **통과** (경미 수정 1건 직접 반영, 참고 지적 4건 — 발행 차단 사유 없음)

---

## 1. 항목별 심사 결과

### 1-1. 수식·수치 정확성 — 통과 (전수 재계산, 오류 0건)
master 전 섹션의 수치 예제·유도를 파이썬(numpy 포함)으로 독립 재계산하여 전부 일치 확인:
- §1: $AB=\begin{pmatrix}19&22\\43&50\end{pmatrix}$, $BA=\begin{pmatrix}23&34\\31&46\end{pmatrix}$(비가환) ✓ · $(AB)^T=B^TA^T=\begin{pmatrix}19&43\\22&50\end{pmatrix}$(성분 유도 포함) ✓ · $(AB)v$ vs $A(Bv)$ 비용 비교, $2mkn$ FLOP ✓
- §2: $\operatorname{rank}B=1$, $B(1,0)^T=B(0,0.5)^T=(1,2)^T$(비가역의 실연) ✓ · 영공간 $(2,-1)^T$ ✓ · $3{\times}3$ 예제 $\det C=0$ ✓ · $2{\times}2$ 역행렬 공식·$AA^{-1}=I$ 검산 ✓ · rank–nullity ✓ · LoRA 파라미터 $mn\to r(m{+}n)$ ✓
- §3: broadcasting 두 표(행벡터 덧셈 / 열+행 외적형 덧셈표) ✓ · $(3,)+(3,1)\to(3,3)$ 무증상 버그 경고 사실 ✓
- §4: $\varepsilon_{64}=2^{-52}{\approx}2.22{\times}10^{-16}$, $\varepsilon_{32}=2^{-23}{\approx}1.19{\times}10^{-7}$ ✓ · 0.1 저장 오차 $\approx5.55{\times}10^{-18}$ ✓ · float32에서 $10^8{+}1$ 흡수(간격 $2^{26-23}{=}8$) — numpy 실측 재현 ✓ · $e^x$ 오버플로 경계 709.78 ✓ · LSE$(1000,1001,1002)=1002.4076$, softmax$(0.0900,0.2447,0.6652)$ ✓ · LSE 유도($e^{z_i-m}\in(0,1]$ 논거 포함) 무결
- §5: $\kappa(A)=\|A\|\|A^{-1}\|$ 상대오차 상한 유도(두 부등식의 곱) 무결 · $A^{-1}$ 성분($\pm10^4$) ✓ · 해 점프 $(1,1)\to(0,2)$ 검산 ✓ · 상대 입력변화 $3.5{\times}10^{-5}$, 실측 증폭 $\approx2.8{\times}10^4$ ✓ · 고유값 $2.00005/5{\times}10^{-5}$, $\kappa_2\approx4.0{\times}10^4$(numpy cond 40002) — 실측이 상한 이내라는 서술까지 정확 ✓ · $\kappa(A^TA)=\kappa(A)^2$ ✓
- §6: 층 하나 $2{\times}32{\times}4096^2\approx1.1{\times}10^9$ FLOP ✓ · $4096^2\approx1{,}670$만 ✓ · float16 max 65,504(numpy finfo 일치) ✓ · fp16(5/10)·bf16(8/7) 비트 구성 ✓ · 행렬곱 $O(n^3)/O(n^2)$ 산술 강도 논거 ✓

### 1-2. §2b 톤 — 통과
- easy: 섹션마다 주도 비유(여러 저울 계량=행렬곱, 믹서기/종이접기·그림자=rank, 도장 찍기=broadcasting, 트럭 저울 위 동전=흡수, 가위 두 날=condition number, 일꾼 수천 명=GPU). 정의 나열형 없음.
- master: 석사급 깊이 도달(성분 유도, rank-nullity·역행렬 동치조건, stride-0 내부구현, IEEE 754·소거·LSE 유도, 작용소 노름과 $\kappa$ 유도·특이값 해석, im2col·타일링·텐서 코어·커널 융합·loss scaling, 인용 8건) + 유도 각 스텝에 이유가 붙는 친절함 유지("$e^{z_i}=e^me^{z_i-m}$은 지수법칙일 뿐이다" 등). 압축·건조 서술 없음.
- notes.md 검수 포인트(2)의 "5·6섹션 AI 연결이 L1에 과한가" — preconditioning·im2col·bf16 서술 모두 앞 섹션 어휘로 환원해 설명하므로 과하지 않다고 판단(easy가 조망을 먼저 깔아 줌).

### 1-3. 구조 — 통과
- 섹션 6개 = sub_topics 6개와 제목·순서 1:1 일치. key_concepts 7개 전부 배치(행렬곱·전치§1, rank·역행렬§2, broadcasting§3, 수치 안정성§4, condition number§5). ai_links 4개 §6에서 전부 회수(log-sum-exp 안정화는 §4+§6).
- easy/master 양쪽 비어있지 않음(easy 953~1,183자 / master 1,973~3,324자). `binds_cells` 없음 ✓ (`media: []` 빈 배열 — 무해).
- lesson.json: `status: in_review` ✓, manifest `concept`+`notes`만 ✓, prerequisites `["data-representation"]` = 커리큘럼 일치 ✓.

### 1-4. KaTeX — 통과
사용 명령 전수 추출 결과 표준 KaTeX 지원 범위만(`\begin{pmatrix}, \operatorname, \underbrace, \overline{0011}, \Big, \iff, \kappa, \sigma, \mathrm` 등). 미지원 매크로 0건. notes.md가 지목한 pmatrix·underbrace·overline 모두 KaTeX 표준 지원.

### 1-5. 오개념·easy↔master 일관성 — 통과
- 오개념 예방 서술이 오히려 강점: $AB\neq BA$ 명시, "$A^{-1}$는 명시적으로 구하지 않는다(solve 사용)", "조건수는 문제의 성질이지 알고리즘의 성질이 아니다", $(3,)$ vs $(3,1)$ 무증상 broadcasting 버그, 정규방정식 $\kappa^2$ 악화.
- easy↔master 상충 없음(가위 비유=거의 평행한 열=κ 큰 행렬, 도장 비유=stride-0 복제 등 정확히 대응).
- 선행 레슨과의 정합: §1이 앞 챕터의 shape 규칙·완전연결층을 그대로 이어받고, §6이 broadcasting·LSE·rank를 회수 — 챕터 간 사슬 양호.

---

## 2. 직접 수정 내역 (문구 수준 — 저작자 확인 요망)

| # | 위치 | 수정 전 | 수정 후 | 사유 |
|---|------|---------|---------|------|
| F1 | §6 ai-tensor-gpu / master | "bfloat16은 … 유효숫자가 **3자리 남짓**이다" | "… 유효숫자가 **십진 2~3자리에 그친다**" | 가수 7비트(+암시적 1비트)의 십진 유효숫자는 약 2.4자리. "3자리 남짓"(3자리를 조금 넘음)은 과대 서술 — 같은 문단의 정밀 비트 산수와 어긋남 |

구조 변경·섹션 삭제 없음. JSON 유효성 재검증 완료.

---

## 3. 참고 지적 (반려 아님 — 사람 검수자/저작자 판단)

| # | 위치 | 내용 |
|---|------|------|
| N1 | 문체 | 본 레슨은 한다체. math 트랙이 합니다체 2(data-representation·optimization) vs 한다체 2(본 레슨·functions-and-differentiation)로 분열. 레퍼런스 레슨(cv)은 한다체, 표준 문서에 규정 없음 → **트랙 발행 전 문체 통일 정책 결정 필요(사람 판단)**. 특히 본 레슨은 합니다체인 선행 레슨의 직후라 전환이 바로 체감됨 |
| N2 | §2 master | 행렬 rank 정의 도입 시, 선행 레슨 §2 master가 소개한 "텐서 축 개수의 딥러닝 관용어 rank"와의 구분 한 줄 권장(예: "텐서의 축 개수를 부르는 관용어 rank와는 다른 개념"). 선행 레슨 리뷰 N1과 동일 사안 — 한쪽에만 반영해도 충분 |
| N3 | §4 easy | "오차는 소수점 아래 16자리쯤에서 노는 티끌" — 엄밀히는 상대 정밀도(유효숫자 16자리). easy 단순화로 허용 범위이고 master가 상대오차로 교정하므로 반려 아님. 표현 교체 여부만 참고 |
| N4 | citations | 8개 키(Strang2016/Higham2002/Hu2022/Harris2020/Goldberg1991/Micikevicius2018/Trefethen1997/Vaswani2017)가 전역 서지 레지스트리 미확정(저작 노트에도 기재) — 레지스트리 확정 시 정합 재확인 |

---

## 4. 사람 검수자용 요약 (3줄)

1. 개념 전용 레슨 — 수치·유도 전수 재계산 일치(κ 상한 유도·LSE·부동소수점 실측 포함 오류 0), sub_topics 1:1·key_concepts/ai_links 완전 커버, §2b 톤 충족: **통과**.
2. 검수자 직접 수정 1건(bf16 유효숫자 "3자리 남짓"→"십진 2~3자리" 과대 서술 교정) — diff 확인만 필요.
3. 잔여 판단거리 2건: math 트랙 문체 통일(합니다체/한다체 2:2 — 본 레슨은 선행 레슨과 문체가 다름), 텐서 rank 관용어↔행렬 rank 구분 한 줄 추가 여부.
