# 사전 검수 — math.advanced-linalg-dimreduction (챕터7, 6섹션 flow 신규 저작)

- 검수 일자: 2026-07-07 · 검수자: content-reviewer (사전 심사)
- 대상: `_workspace/content/math/advanced-linalg-dimreduction/` (lesson.json·concept.json 6섹션·visualizations/index.json 5 frames viz·notes.md)
- **판정: 조건부 통과 (사람 검수 준비됨) — 반려 0, 경미 warning 3.**

---

## 1. 레슨 스켈레톤 (PASS)
- lesson_id `math.advanced-linalg-dimreduction` / track `math` / slug `advanced-linalg-dimreduction` 정합.
- concept 6섹션 ↔ curriculum sub_topics 6개 title **1:1 정확 일치** (순서·문자열 동일).
- concept-only 레슨(notebook 미사용) 원칙 준수. 신규 저작이 전부 `body.flow` 표준.

## 2. 형식 게이트 (PASS)
- flow 블록 type 전부 text|visual|formula|code. text/visual body_md 비지 않음. formula.katex 전부 순수식(`$` 없음, KaTeX 파싱 가능). code AST 파싱 OK.
- flow-레거시 배타 위반 없음 (summary/code_illustration/body_md 직속/media 없음).
- frames: states/default_state/frame 실재·확장자·alt·label(다상태) 전부 충족. source `src/*.py` 5개 실재. **GIF 0**.
- 섹션별 블록수: §1=7(visual 1) §2=8(1) §3=8(1) §4=8(1) §5=6(1) §6=7(**visual 0**).

## 3. code static_output 실측 (PASS — 6/6 바이트 일치)
전체 6개 code 블록을 python3 실행해 static_output과 바이트 비교 → **전부 MATCH**.
- §1 solve(P,v) → (3.098,-0.634) 복원 확인 · §2 eig → λ=[3,1] 검산 True · §3 svd 3×2 → σ=[9.5255,0.5143] 복원 True · §4 eigh(cov) → EVR [0.993,0.007] · §5 rank-1/2 오차 [7.12,1.31] 저장 20→9/18 · §6 코사인 0.991 vs 0.402.

## 4. frames 육안 검증 (PASS — 12/12 프레임)
화이트 캔버스·단일 블루(#0066cc)·INK 회흑, 라벨 전부 영문(한글 tofu 없음), alt/label과 그림 일치. src 5개 전부 팔레트 상수 고정 + 실제 `np.linalg.svd/eig/eigh` 사용(faked 아님).
- **§3 SVD (핵심·엄밀 확인)**: input(단위원+v1,v2) → after-vt(회전만, 여전히 원, e1/e2 정렬) → final(타원). 두 σ 화살표 대략 직교. **src 행렬 A=[[2,1],[0,1.5]] 독립 재계산 → σ=[2.38,1.26], 라벨과 정확 일치.** 회전·스케일이 실제 SVD 계산.
- **§5 low-rank (핵심·엄밀 확인)**: original(두 덩어리, 1296) → rank-1(큰 덩어리만 살고 둘째 소실, 37%, 72) → rank-3(두 덩어리 복원, 6%, 216). **실제 SVD 근사(src 96행 `np.linalg.svd`) — rank-1이 지배 성분만 잡는 것이 SVD 근사의 정직한 거동.** 저장량·오차 body_md와 일치.
- §1 basis: 같은 화살표 v, 표준→30° 회전 격자, 좌표 (3.00,1.00)→(3.10,-0.63) 코드·본문 일치.
- §2 eigenvector: general(방향 꺾임+연결선) / eigenvector(λ=3 (1,1)선·λ=1 (1,-1)선, 같은 직선). 코드 eigvec와 부호동치 일치.
- §4 pca: axes(PC1 최대분산·PC2 직교) / projected(1D 투영+연결선). **src seed1 재계산 → EVR PC1=93.6%, alt·body_md와 정확 일치.**

## 5. 교육 품질 (PASS)
- **[시각→설명] 교차 리듬**: §1·§2·§4·§5는 도입 text 뒤 visual+해설이 잘 맞물림. visual.body_md가 실제 그 그림을 "위 그림의 버튼을 눌러…"로 해설 — 무관 산문 없음.
- **깊이 적정**: 리서치 깊이(엄밀 증명·Eckart-Young 증명 등) 배제, 공식→코드→데이터 활용의 실무 깊이 유지. 기하 직관("회전→늘리기→회전", "방향 안 꺾이는 축") 충실.
- **콘텐츠 축 vs notes.md**: ①개념 ②AI연결(임베딩/PageRank/LSA/추천/LoRA/spectral) ③수학vs코드 표기차(§1 solve vs inv, §2 eig 한 줄, §3 Vt=V^T 주의, §4 eigh) ④code 시연 ⑤실무활용 — 섹션별로 사유대로 커버. 억지 축 적용 없음.
- **어체**: 학습자 산문 전부 ~습니다체. 반말 서술체(이다/한다 종결) 미검출. 제목·기호표 명사형 종결만 허용 범위.
- **오개념 위험 없음**: 좌표=그림자/벡터=실체, "큰 σ=중요·작은 σ=잔가지", EVR 누적 90~95% 컷 등 표준 직관을 정확히 전달.

## 6. 챕터 일관성 (PASS — 교차확인 완료)
- **§6 회수**: §6 도입이 1→2→3→4→5절을 순서대로 정확히 요약(concept sections 순서와 일치).
- **★ §5→§6 LoRA 예고 교차확인 (요청 항목)**: **CONFIRMED.** §5 low-rank 본문에 예고 문구 실재 — "…이 챕터의 마지막 절(§6)에서 본격적으로 다룹니다 — …'거대한 가중치 변화를 저랭크로 근사한다'는 발상 자체가 이 절에서 시작된다…". §6은 "5절에서 예고했던 low-rank approximation의 본격적인 무대"로 정확히 회수. 양방향 정합 — 이전 저작 에이전트의 교차확인 요청 해소.
- §2→§4: §2가 "다음 절에서 배울 PCA"로 명시 예고 → §4가 §2·§3을 회수. 정합.
- §3↔§2·§5: §3이 §2 고유분해의 정사각 제약을 딛고 확장, §5로 "다음 절 §5 low-rank" 연결. 정합.
- §3 code(3×2 [[1,2],[3,4],[5,6]], σ=9.53/0.51) vs §3 viz(2×2 A=[[2,1],[0,1.5]], σ=2.38/1.26)는 **서로 다른 행렬이며 상충 주장 없음**(2D 시각화용 2×2 vs 비정사각 시연용 3×2). §4 viz 93.6% vs §4 code 99.3%도 본문이 "그림 데이터=93.6% / 코드 예시=99.3%"로 명시 구분 — 정합.

## 7. Warning (반려 아님 — 사람 검수 플래그)
- **W1 (§6 visual 0개)**: 게이트 warning. 종합/폐막 섹션으로 notes.md에 "시각자료 미부착(종합 섹션 원칙)" 사유 명시됨. math-track §2 순수 서사 예외에 해당 — 검수 승인 권고(반려 불요).
- **W2 (LoRA 인용키 불일치)**: §5 citations `Hu2021-lora` vs §6 `Hu2022-lora` — 동일 LoRA 논문(arXiv 2021 / ICLR 2022)에 키 2개. 참고문헌 정규화 시 단일 키로 통일 권고(렌더 비노출 메타, 경미).
- **W3 (§3 연속 text 3블록)**: §3 flow에서 formula 뒤 text 3개 연속(고유분해 대비·AI연결·수학vs코드 표기). 각 블록은 짧고(2~3문단) 축이 서로 달라 "글 벽"으로 보긴 어려우나, 중간 시각 삽입 여지 있음 — 사람 검수 재량. 하드 반려 아님.

## 최종
반려 사유 없음. code 실측 6/6·frames 12/12·수치 정합(σ·EVR·오차·저장량) 전부 확인. 사람 검수 큐로 승급 권고.
