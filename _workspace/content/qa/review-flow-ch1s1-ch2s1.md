# 사전 검수 — 수학 flow 재저작 2건 (sections[0]만)

- **대상 A**: `math/data-representation` → `sections[0]` `sets-and-data`(flow 7블록) + frames viz `data-as-sets`(3상태)
- **대상 B**: `math/linear-algebra-numerics` → `sections[0]` `matmul-transpose`(flow 9블록) + frames viz `matmul-structure-frames`(3상태)
- 검수일: 2026-07-07 · 기준: quality-gates §1·§5, math-track.md §1~4, content-schema §3.2·§6.1·§8-13~15
- **판정: A PASS · B PASS · 하드 반려 0** (사람 검수 준비 완료, 아래 소견/플래그 첨부)

---

## 1. 형식 게이트 (기계 검증)

| 단언 (§8-13~15) | A sets-and-data | B matmul-transpose |
|---|---|---|
| flow 블록 type 4종만 | PASS (text/visual/formula/code) | PASS |
| text/visual body_md 비어있지 않음 | PASS | PASS |
| visual.viz index.json 실재 | PASS (`data-as-sets`) | PASS (`matmul-structure-frames`) |
| formula.katex 순수식($ 미포함) | PASS (1개) | PASS (2개) |
| formula note/plain/vars $...$ 래핑 | PASS | PASS |
| code AST 파싱 | PASS | PASS |
| code static_output 문자열 | PASS | PASS |
| **flow-레거시 배타(§8-13-1)** | PASS (body keys = katex/citations/flow, summary·code_illustration·body_md·media 잔존 0) | PASS (동일) |
| visual 블록 ≥1 (0이면 warning) | PASS (1개) — warning 아님 | PASS (1개) |
| frames states≥1·default 실재·webp·alt·label(≥2상태) | PASS (3상태) | PASS (3상태) |
| frames.source `src/*.py` 실재 | PASS `src/data-as-sets.py` | PASS `src/matmul-structure-frames.py` |
| GIF 금지 (트리 전체) | PASS (.gif 0개) | PASS (.gif 0개) |

## 2. code static_output 실측 (실제 파이썬 실행 바이트 비교)

| | 실행 | stderr | static_output 일치 |
|---|---|---|---|
| A block5 (`set` dedup/부분집합/누수) | 정상 | 없음 | **EXACT MATCH** |
| B block7 (`A@B`, `(A@B).T`, `B.T@A.T`) | 정상(numpy) | 없음 | **EXACT MATCH** |

## 3. frames 이미지 육안 검증

**A `data-as-sets`** — (a) 상태-라벨 일치: whole(D, n=120)·split(채운점 D_train 96 / 속빈점 D_test 24, 범례)·filter(S⊂D, 파랑 34 + 회색 흐림 + 점선 경계) 모두 label/alt와 정합. (b) 화이트 캔버스·단일 블루(#0066cc)·INK 경계 — 다색 액센트 없음. (c) 한글 tofu·깨진 글자 없음(mathtext $D$·$D_{train}$·$D_{test}$·$S{\subset}D$·개수만). (d) 세 상태가 **동일 120점을 공유**해 "같은 집합, 꼬리표만 바뀜"의 학습 포인트를 정확히 전달. **양호.**

**B `matmul-structure-frames`** — (a) one-cell($C_{11}=1{\times}5+2{\times}7=19$, A 1행·B 1열 하이라이트 교차, 나머지 `?`)·one-row(row1 of A × B → C 1행 (19,22))·full(C=[[19,22],[43,50]] 완성) — label/alt·본문 서술과 값까지 정합. (b) 화이트 캔버스·단일 블루 하이라이트·INK 격자 — 팔레트 정합. (c) 한글 tofu 없음(숫자·mathtext·영문만). (d) 칸→행→전체 **줌아웃 리듬**이 내적→행단위→전체 구조를 단계적으로 전달. **양호.**

**소스 정합**: 두 `.py` 모두 팔레트 상수(#ffffff/#1d1d1f/#0066cc/#86868b) 고정, 실제 계산값(A@B, seed 고정 120점, mask `x+0.5y>1.1`→34)으로 렌더 — 프레임과 소스 어긋남 없음.

## 4. 교육 품질 심사 (§5 수학 flow 기준)

**공통**: ~습니다체 일관(반말 서술체 혼입 없음), 리서치 수준 전개 잔존 없음(B는 레거시 `narrative.how_md` (AB)^T 성분 증명·어원 상세를 §1 깊이 기준대로 삭제/축약한 것 확인), 오개념 유발 서술 없음.

**A sets-and-data**
- [시각→설명] 리듬: text 연속 없음(각 text가 visual/formula/code로 분리), visual.body_md가 3상태를 실제로 해설(120/96·24/34 수치까지 그림과 맞물림). 글 벽·시각 벽 아님.
- 콘텐츠 축(notes 대조): ①개념(사진첩=집합) ②AI연결(데이터셋 D·train/test·누수·불균형) ③표기차이(**실제 차이 있음** — 집합 순서·중복 없음 ↔ list 순서·중복 있음, "개념은 집합·저장은 리스트") ④code(set dedup/⊆/∩ 누수검사) ⑤실무(무-누수·dedup·조건 부분집합) — 5축 자연 배치, 억지 없음.

**B matmul-transpose**
- [시각→설명] 리듬: text 연속은 block3(AI연결)→block4(전치도입) 한 곳뿐(각 1~2문단, 글 벽 아님), visual.body_md가 3상태를 값과 함께 해설.
- 콘텐츠 축: ①개념(여러 저울 계량) ②AI연결(선형층 XW+b·attention QK^T) ③표기차이(**우수** — `@` vs `*` 성분곱 함정·`.T`·1기반 $C_{11}$↔0기반 `C[0,0]`) ④code(A@B·(A@B).T·B.T@A.T) ⑤실무(배치·임베딩 조회·shape 맞추기) — 전치 2번째 개념까지 5축 커버, 생략 축 없음.
- code explanation_md가 코드↔공식 매핑을 정확히 짚음(`C[0,0]`=19 ↔ formula, (AB)^T=B^T A^T 실증).

## 5. 반려 항목

**하드 반려: 없음.**

소프트 플래그(반려 아님 — 사람 검수 참고):
1. `A/sets-and-data`(전체): flow 내 visual 블록이 1개 — "동영상 느낌" 이상형(시각↔설명 다중 교차)보다 시각 밀도가 낮음. formula·code가 비-산문 리듬을 보완하고 notes가 "집합은 상태 비교 viz 하나로 충분"을 사유로 명시하므로 게이트상 warning 대상 아님(0개가 아님). **사람 판단 필요**: 추상 개념(집합)에 단일 3상태 viz로 충분한지 확인.
2. `A/sets-and-data/block3(formula.note)`: "전체 집합을 훈련용과 시험용으로 나누되, 두 부분집합은 서로 겹치지 않게($\varnothing$은…)" — 완결 문장 + 괄호 부연으로 "구 단위 짧게" 권고를 다소 초과. `plain`("전체를 겹치지 않는 두 덩어리로 쪼갬")은 적정. **수정 방향(선택)**: note를 "두 부분집합은 서로 겹치지 않게" 수준으로 축약, 공집합 설명은 vars(`\varnothing`)로 이미 있으니 제거 가능.

## 6. 사람 검수자 참고 노트

- 두 섹션 모두 형식 게이트 12/12·code 실측 EXACT·frames 육안 전부 통과. **블로킹 결함 없음** — 교육적 톤/밀도 판단만 남음.
- 검수 범위는 **각 레슨 sections[0]만**. 나머지 5개 섹션(A: scalar-vector-…/shape/norm/…, B: rank-inverse/broadcasting/floating-point/condition-number)은 아직 레거시(body_md 또는 summary+code_illustration)이며 flow 미이관 — flow-레거시 배타 게이트가 자동 유예 중, 별도 검수 대상.
- B의 레거시 섹션 summary.formulas에 스키마 외 `point` 필드가 관찰됨(rank-inverse·broadcasting·condition-number) — sections[0] 밖이라 이번 범위 아니나 후속 레거시 검수 시 확인 권장.
- A block1(visual) 해설과 frames의 filter 상태 개수(34)가 code(mask `x+0.5y>1.1`)와 일치 — 서술·그림·소스 3자 정합 확인됨.
- 어체·깊이·오개념·축 커버리지 전 항목 이상 없음 — 사람 검수는 소프트 플래그 1·2(시각 밀도/note 길이)의 취향 판단에 집중하면 됨.
