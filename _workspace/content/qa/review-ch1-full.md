# 사전 검수: 수학 챕터1 (math/data-representation) — 6섹션 flow 전체

- 검수자: content-reviewer (사전 심사 — 최종 사인오프는 사람)
- 일자: 2026-07-07
- 대상: `concept.json` 6섹션 전부 flow, `visualizations/index.json` 신규 frames 4개(13프레임), `notes.md`
- 판정: **조건부 통과** — 하드 반려 0, 저작자 수정 권장 1건(§6 절 참조 부정확), 사람 판단 플래그 3건

---

## 1. 형식 게이트 재검증 (독립 재실행)

| 항목 | 결과 |
|---|---|
| 블록 type ∈ {text,visual,formula,code} | PASS (6섹션 전부) |
| text/visual `body_md` 비어있음 | PASS (없음) |
| `visual.viz` → index.json 실재 | PASS (5개 참조 전부 실재) |
| `formula.katex` 순수식($ 없음)·비어있지 않음 | PASS |
| 산문(note/plain/vars/body_md/explanation) 생짜 TeX($ 밖) | PASS (0건) |
| `code` AST 파싱 + `explanation_md` 존재 | PASS |
| flow-레거시 배타(body_md/media/summary/code_illustration 동거) | PASS (0건) |
| frames states≥1 / default_state 실재 / webp·png / alt / label / source 실재 | PASS (4 viz 전부) |
| GIF 금지 | PASS (0개) |
| visual 0개 섹션 | **WARN 1건 — §6 ai-link-embeddings** (반려 아님, notes.md 사유 있음) |

게이트 하드 반려 사유 없음. 오케스트레이터 1차 통과와 일치.

## 2. code 블록 static_output 실측 (실제 파이썬 실행 후 바이트 비교)

§2~§6 대상 7개 + §1 이월 1개 = **8/8 전부 일치(MATCH)**.

| 블록 | 결과 |
|---|---|
| sets-and-data #5 (set dedup/부분집합/누수) | MATCH |
| scalar-vector-matrix-tensor #5 (ndim/shape) | MATCH |
| shape #4 (reshape/size) | MATCH |
| shape #6 (배치 flatten (64,28,28,1)→(64,784)) | MATCH |
| norm-and-distance #5 (L1/L2 거리 5.0/7.0) | MATCH |
| norm-and-distance #7 (nearest neighbor argmin) | MATCH |
| similarity-cosine #5 (A vs B 1.0 / A vs C 0.4472) | MATCH |
| ai-link-embeddings #3 (king-man+woman≈queen) | MATCH |

수치 손검증도 통과: A vs C = 34/(√68·√85)=0.4472, queen 거리 0.022·apple 0.975, 후보0 거리 0.141(최소). 비현실 수치 없음.

## 3. frames 육안 검증 (webp 13프레임 전부 열람)

| viz | 상태 | 판정 |
|---|---|---|
| tensor-dimension-ladder | scalar()/vector(3,)/matrix(4,3)/tensor(2,4,3) | 통과 — [85 92 78] 파랑 관통 정체성 유지, shape/ndim이 code 출력과 정확 일치, 축 화살표 라벨 명확 |
| reshape-preserves-count | (2,6)/(12,)/(3,4) | 통과 — 0~11 12개 보존, "total=12" 하단 고정으로 보존 시각화 |
| l1-l2-distance | L2 직선=5 / L1 계단=7 / 겹쳐보기 | 통과 — 같은 두 점, 자에 따라 5·7 대비가 선명 |
| cosine-angle-states | +1.00 / +0.00 / -1.00 | 통과 — a(검정) 고정·b(파랑)만 회전, 각도(0/90/180°)·cos 라벨 정확 |

- 디자인 정합: 전 프레임 화이트 캔버스, ink(#1d1d1f)·단일 블루(#0066cc) 계열. highlight 배경은 옅은 블루틴트(#e6f0fb)로 단일 블루 계열 내 — 다색 액센트 없음.
- 한글 tofu 없음(프레임 내 텍스트는 ASCII·수식·영문 캡션만; 한글은 index.json alt/label에만 — HTML 렌더).
- src↔frame 정합: 소스의 행렬값[85,92,78/90,88,95/70,75,80/60,100,85]·a=(3,1)·P1=(3,4)·arange(12)가 프레임 그림과 일치.

## 4. 교육 품질 심사 (quality-gates §5 수학 flow)

- **[시각→설명] 리듬**: §1·§2·§3·§5 우수(text/visual/formula/code 교차, 글벽·시각벽 없음). visual.body_md가 실제 그 시각자료를 "위 그림의 버튼을 눌러…"로 정확히 해설. §4·§6은 아래 플래그 참조.
- **깊이 적정**: 리서치 전개(엄밀 증명·논문 세부) 잔존 없음. 실무·엔지니어 활용 + 기하 직관("자에 따라 5·7", "각도만 점수를 정함", "차원 사다리") 중심. math-track §1 목표에 부합.
- **콘텐츠 축 ①~⑤ vs notes.md**: 섹션별 사유와 대조 완료. §1~§5 ③표기차이 '차이 있음' 실제 반영(집합↔list, 차수↔ndim, 30×3↔튜플, 아래첨자↔ord, cosine 손조립). §6 ③생략은 "새 표기 없음·중복 방지"로 사유 명시 — 정당. 사유 없는 누락·억지 적용 없음.
- **~습니다체**: 6섹션 산문 전부 일관(제목은 명사형 — 허용).
- **오개념 위험**: 낮음. §6이 "손으로 정한 2D 장난감 좌표, 진짜 임베딩 아님"을 명시(정직성 장치) — '임베딩=2D 수제' 오개념 차단. §5 cos∈[-1,1] 명시. §2 "스칼라·벡터·행렬도 텐서의 특수경우" 정확.

## 5. 챕터 전체 일관성 심사

- **용어 일관**: '축(axis)' 표기 §2~§3 일관, §2에서 수학 '차수(order)'↔코드 '.ndim'을 명시 매핑. 'rank'는 행렬 rank 혼동 회피 위해 의도적 생략(notes 기록) — 타당. '차원'은 임베딩 차원 용법으로만 사용, 축과 혼용 없음.
- **§2↔§3 tensor-shapes 참조 해제**: 양쪽 flow 모두 신규 viz(tensor-dimension-ladder / reshape-preserves-count) 참조, 레거시 tensor-shapes 고아 확인. 고아 참조 없음.
- **§6 종합 섹션의 1~5절 회수**: 절 번호 정확(집합1·그릇2·shape3·norm4·코사인5), "4절 비슷한 데이터는 가까이"·"1절의 그 집합"·"4·5절 거리/코사인" 참조 모두 실제 해당 절과 일치. **단 1건 예외 → §6.2 참조 부정확(아래 반려 항목).**
- **난이도 곡선**: 집합→그릇→shape→거리→방향→임베딩 종합. 순차 자연스러움. §6이 앞 5절 도구를 한 무대로 통합해 착지.

## 6. 반려/수정 항목

**[수정 권장 — 저작자 반영 요망] §6 ai-link-embeddings / block2·block4(code explanation): "2절에서 배운 벡터의 덧셈·뺄셈" 참조 부정확**
- 근거: §2(scalar-vector-matrix-tensor)는 그릇(scalar~tensor)·ndim·shape만 다루며 벡터 덧셈·뺄셈 연산을 저작하지 않음(실측 확인). 성분별 빼기(차이 벡터)는 §4 block0에서 처음 등장하고, 덧셈은 챕터 내 §6 이전에 명시 등장 없음.
- 영향: 학습자가 복습하러 2절로 돌아가면 해당 연산을 찾지 못함(회수 신뢰 저하). 하드 결함은 아니나 챕터 자기참조 정확성 훼손.
- 수정 방향: (a) "4절의 차이 벡터(성분별 빼기)"로 귀속을 바꾸거나, (b) 절 귀속 없이 "성분별로 더하고 빼는 벡터 연산"으로 서술. block2 산문·block4 explanation_md 두 곳 동일 수정.

## 7. 사람 검수 참고 노트 (판단 플래그 — 반려 아님)

1. **§6 visual 0개 + 텍스트 우세(text→text→formula→code→text→text)**: notes.md가 종합/전망 섹션(선례 ai-tensor-gpu, 비교·전환 학습 포인트 부재)으로 정당화. 게이트 warning. "동영상 마무리 내레이션" 성격상 수용 가능하다고 판단하나, 시각 없는 텍스트 밀도의 최종 수용 여부는 사람 확인 권장.
2. **§4 중간 text 2연속(block3 AI연결 + block4 표기차이)**: 각 1문단 수준이라 '글 벽' 반려 기준엔 못 미침. 두 블록이 축②·축③으로 역할 분리돼 있어 허용선. 리듬 민감도에 따라 사람 재량.
3. **레거시 3 HTML viz(tensor-shapes/norm-distance/cosine-similarity)**: 신규 flow에서 전부 참조 해제된 고아 상태(의도적, notes 일치). index.json에 엔트리는 잔존하며 math HTML viz warning 대상 — 유예 항목. 발행 전 index.json 정리(제거) 여부는 파이프라인 정책 판단.
4. **notes.md 상단 레거시 블록(라인 3~8)**: flow 재저작 이전 수치(예: "임베딩 예제 cos≈0.98 vs 0.11")가 잔존 — 신규 §6은 L2 거리(0.022/0.975) 기반이라 상단 수치는 stale. 학습자 미노출(저작 노트)이라 콘텐츠 결함 아님. 정리 권장(하우스키핑).

---

### 요약
- 형식 게이트: PASS (WARN 1 = §6 0-visual, 사유 有)
- code 실측: 8/8 MATCH
- frames: 13/13 육안 통과
- 하드 반려: 0
- 수정 권장: 1 (§6 "2절" 참조 부정확)
- 사람 판단 플래그: 4
