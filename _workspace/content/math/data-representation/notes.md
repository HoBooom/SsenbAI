# math/data-representation — 저작 노트

- **개념 전용 레슨**(content-schema §3 신설 규칙): 수학 트랙 기본 유형으로 notebook.json·binds_cells 없음. concept.json 단독 완결, `GET /lessons/{id}/notebook` 404가 정상.
- 섹션 6개 = curriculum.json `sub_topics` 6개와 1:1(제목 동일, id는 케밥 슬러그). 커리큘럼 펼침 영역 summary가 각 섹션 단일 `body` 첫 흐름으로 자연 확장되도록 설계.
- [MVP] 단일 `body` = 비유 중심(사진첩=집합, 그릇 사다리, 택배 상자=shape, 자/택시=norm, 손전등=코사인, 지도=임베딩) + AI 연결/사용 맥락 + 기하학적 기억 포인트. master의 엄밀 유도는 학습자 화면에서 제외하고 citations/media 메타데이터만 보존.
- 수치 예제 전부 손계산 검증 완료: ‖(1,2,2)‖₂=3·₁=5·∞=2 / d((1,2,2),(4,6,2))₂=5·₁=7 / (3,4)·(4,3)→cos=0.96 / 64×28×28×1=50,176 / 224×224×3=150,528 / FC 파라미터 7,850 / 임베딩 예제 cos≈0.98 vs 0.11(√0.82≈0.906, √0.69≈0.831 재계산 확인).
- 챕터 내 전방 연결(shape→디버깅 레슨, 유사도→어텐션, 6절에서 1~5절 총정리) + ai_links(임베딩·추천·GNN·RL·CV) 전부 6절에서 회수.
- 검수 포인트: (1) master의 L∞ 극한 직관 서술의 엄밀성 수위, (2) "딥러닝 텐서 vs 수학 텐서" 구분 서술, (3) PyTorch/TF 채널 축 관례 최신 여부, (4) citations 키(Strang·Deisenroth2020·Goodfellow2016·Mikolov2013)가 전역 참고문헌 레지스트리와 정합한지.

## §1 sets-and-data — flow 재저작 (2026-07-07, 신규 math 표준)

`sections[0]`만 `body.flow` 7블록으로 재저작(나머지 5절은 레거시 `body_md` 유지 — 건드리지 않음). body는 `{katex,citations,flow}`만 보유(body_md·media·summary·code_illustration 제거 — flow-레거시 배타 §8-13-1). 좋은 산문(사진첩=집합, "현실→모임→수학 대상", 데이터셋 D, 출석부 비유)은 재사용하며 [시각→설명] 리듬으로 재배치.

flow 블록 구성(타입 순서): `text → visual → text → formula → text → code → text`. text 연속 없음(각 text는 visual/formula/code로 분리), visual 1개(집합 개념은 상태 비교 viz 하나로 충분).

콘텐츠 축 적용 현황(섹션별 1줄):
- ①개념: block1 text(사진첩=집합, 원소, ∈) + block2 visual 해설.
- ②AI 연결: block3 text(데이터셋 D, train/test 부분집합, 데이터 누수·불균형 점검).
- ③수학 vs 코드 표기: block5 text — **차이 있음**(수학 집합=순서·중복 없음 ↔ 실무 저장=list 순서·중복 있음; "개념은 집합, 저장은 리스트"). block6 explanation에서 {}↔`{}`, ⊆↔`<=`, ∩↔`&` 매핑.
- ④코드 시연: block6 code — Python `set` dedup·부분집합·누수검사. 정직 환원(집합 연산은 코드로 그대로 옮겨짐).
- ⑤실무 활용: block7 text(train/val/test 무-누수 확인, dedup, 조건 부분집합 추출) + 다음 절 예고.

frames 상태 설계 의도(`data-as-sets`, matplotlib, 3상태): 동일 120점(seed 7)을 세 상태가 공유해 "같은 집합 D의 정체성" 유지 — 점이 이사가는 게 아니라 꼬리표만 바뀌는 게 부분집합임을 체감시키는 것이 학습 포인트(비교·전환). `whole`(전체 D, n=120) → `split`(훈련 채운점 96 / 시험 속빈점 24, 겹치지 않는 분할) → `filter`(조건 x+0.5y>1.1 만족 34개만 파랑, 나머지 회색, S⊂D 점선). 한글 텍스트는 프레임에 미포함(mathtext D/D_train/D_test/S⊂D·개수만) — 라벨·alt는 index.json. 단일 블루 팔레트(채움 vs 속빈 vs 회색으로 구분, 다색 액센트 없음).

static_output 실제 실행 검증: block6 code를 `python3 -c`로 실행해 출력이 static_output과 **정확히 일치** 확인(전체 원소 개수: 4 / train 이 D의 부분집합인가: True / train 과 test 가 겹치는 원소: set()). frames 3개 webp 실재·확장자 검증, viz id 참조 정합, flow 섹션 레거시 필드 잔존 0 — 모두 자체 스크립트로 통과.

## §2 scalar-vector-matrix-tensor — flow 재저작 (2026-07-07, 신규 math 표준)

`sections[1]`을 `body.flow` 7블록으로 재저작. body는 `{katex,citations,flow}`만 보유(레거시 `body_md`·`media`(구 `tensor-shapes` 참조) 제거 — flow-레거시 배타 §8-13-1). 좋은 비유(그릇 크기 순서, 성적표 벡터 (국85·수92·영78), RGB 3장 겹침=텐서, 동영상 4축, PyTorch/TF '텐서' 통일)는 재사용하며 [시각→설명] 리듬으로 재배치.

flow 블록 구성(타입 순서): `text → visual → text → formula → text → code → text`. text 연속 없음(각 text는 visual/formula/code로 분리), visual 1개(차원 상승은 4상태 하나로 관통 — 상태 비교 viz 하나로 충분).

콘텐츠 축 적용 현황(섹션별 1줄):
- ①개념: block1 text(스칼라→벡터→행렬→텐서 그릇 사다리) + block2 visual 해설(4상태 축 상승).
- ②AI 연결: block3 text(딥러닝 변수 전부 이 4종, 이미지=HWC 텐서·배치 축, 임베딩 행렬, PyTorch/TF 통일).
- ③수학 vs 코드 표기: **차이 있음** — block4 formula(수학 표기 $\mathbb{R}^n$·$\mathbb{R}^{m\times n}$) + block5 text(수학 '차수(order)' ↔ 코드 `.ndim`/'몇 차원 배열'·`.shape`; 같은 대상 다른 명명). ※ 'rank(계수)'는 행렬 rank와 혼동 유발이라 의도적 생략(math-track §1 리서치 깊이 배제).
- ④코드 시연: block6 code — numpy 0D~3D 배열 생성 + `.ndim`/`.shape` 출력. 정직 환원(대괄호 겹수 = 축 수), frames 데이터와 동일 성적표 수치로 그림↔코드 정합.
- ⑤실무 활용: block7 text(가중치·배치 데이터 텐서, `(64,28,28)` 배치 예, 축 불일치 에러 디버깅) + 다음 절 shape 예고.

frames 상태 설계 의도(`tensor-dimension-ladder`, matplotlib, 4상태): 학습 포인트는 "같은 데이터가 차원이 쌓이는 방식"이므로, 관통 데이터인 첫 행 `[85, 92, 78]`을 네 상태 내내 파랑으로 강조해 정체성을 유지 — `scalar`(85 셀 하나) → `vector`(그 85가 한 학생 3과목 목록으로) → `matrix`(그 목록이 표의 첫 줄이 되고 학생 4명으로 쌓임, 4×3) → `tensor`(그 표가 시험 2회로 깊이 축까지 쌓임, 2×4×3). 한글 텍스트는 프레임에 미포함, 단일 블루 팔레트(관통 데이터=PRIMARY, 일반 셀=INK, 뒷 슬라이스=MUTED).

static_output 실제 실행 검증: block6 code 실행 출력이 static_output과 바이트 정확 일치(scalar/vector/matrix/tensor의 ndim·shape). frames 4개 webp 실재·확장자 검증, flow 섹션 레거시 필드 잔존 0.

## §3 shape — flow 재저작 (2026-07-07, 신규 math 표준)

`sections[2]`를 `body.flow` 7블록으로 재저작. body는 `{katex,citations,flow}`만 보유(레거시 `body_md`·`media`(구 `tensor-shapes` 참조, §2와 공유) 제거). 택배 상자 라벨 비유·레고 블록 비유는 재사용.

flow 블록 구성: `text → visual → text → formula → code → text → code`(7블록, text 인접 없음).

콘텐츠 축 적용 현황:
- ①개념: block1 text(shape=각 방향 칸 수, (30,3)·(28,28) 예).
- ②AI 연결: block3 text(CNN/Transformer 입구 크기, 배치 축, 레고 비유, "초심자 에러 절반이 shape mismatch", 축 순서 어긋남).
- ③수학 vs 코드 표기: **차이 있음** — block3 후반(수학 "30×3 행렬" 곱 표기 ↔ 코드 `.shape` 튜플 (30,3), 1축 벡터 (12,) 쉼표 표기).
- ④코드 시연: block5 code(numpy `.shape`/`.size`/`.reshape`, 총 원소 수 보존을 size 불변으로 확인) + block7 code(배치 축 보존 flatten (64,28,28,1)→(64,784)).
- ⑤실무 활용: block6 text + block7 code(flatten, CNN 합성곱층↔완전연결층 다리).

frames 상태 설계 의도(`reshape-preserves-count`, matplotlib, 3상태): 학습 포인트 = "모양은 바뀌어도 총 칸 수는 그대로" — 비교·전환이 핵심이라 다중 상태. `grid2d`(2×6) → `flat`(12,) → `grid3d`(3×4), 동일 0~11 값 12개를 세 shape로 배치, 하단 "total = 12" 공통 고정으로 보존을 시각화. 값 라벨(0~11 숫자) 셀별 표기로 "같은 숫자가 자리만 바뀜" 추적 가능. clips 없음(즉시 교체로 충분).

static_output 실제 실행 검증: block5·block7 code 실행 출력이 static_output과 바이트 정확 일치. frames 3개 webp 실재, flow 섹션 레거시 필드 잔존 0.

## §4 norm-and-distance — flow 재저작 (2026-07-07, 신규 math 표준)

`sections[3]`을 `body.flow` 8블록으로 재저작. body는 `{katex,citations,flow}`만 보유(레거시 `body_md`·`media`(구 `norm-distance` 참조) 제거).

flow 블록 구성: `text → visual → formula → text → text → code → text → code`(8블록, visual ≥1).

콘텐츠 축 적용 현황:
- ①개념: block1 text(norm=크기, distance=차이의 크기, 피타고라스 (3,4)→5).
- ②AI 연결: block4 text("비슷한 데이터는 벡터 공간에서 가까이", 임베딩 검색의 뼈대).
- ③수학 vs 코드 표기: **차이 있음** — block5 text(수학 아래첨자 $\|v\|_2$·$\|v\|_1$ ↔ 코드 `np.linalg.norm(v, ord=2/1)`, `ord`=order 관용).
- ④코드 시연: block6 code(numpy L1/L2 거리 계산) + block8 code(nearest-neighbor 데모, argmin).
- ⑤실무 활용: block7 text + block8 code(추천·검색·이상치·클러스터링 = "가장 가까운 점 찾기").

frames 상태 설계 의도(`l1-l2-distance`, matplotlib, 3상태): 학습 포인트 = "같은 두 점인데 자(L2/L1)에 따라 거리가 5·7로 다름". 상태 `l2`(직선 sqrt=5)/`l1`(계단 3+4=7)/`overlap`(겹쳐 대비) — 비교·겹침이 학습 포인트라 다중 상태.

static_output 실제 실행 검증: block6·block8 code 실행 출력이 static_output과 바이트 정확 일치(diff=[3. 4.]/5.0/7.0, 후보 거리 [0.141 1.063 0.224]). frames 3개 webp 실재.

## §5 similarity-cosine — flow 재저작 (2026-07-07, 신규 math 표준)

`sections[4]`를 `body.flow` 7블록으로 재저작. body는 `{katex,citations,flow}`만 보유(레거시 `body_md`·`media`(구 `cosine-similarity` 참조) 제거).

flow 블록 구성: `text → visual → text → formula → text → code → text`(7블록).

콘텐츠 축 적용 현황:
- ①개념: block1 text(손전등 비유, 방향만 비교·길이 무시) + block2 visual(3상태).
- ②AI 연결: block3 text(영화 취향 벡터 예, 검색·추천·RAG 심장).
- ③수학 vs 코드 표기: **차이 있음** — block5 text(numpy엔 cosine 기본함수 없음 → 내적(`np.dot`)+norm(`np.linalg.norm`)을 손으로 조립하는 관용, 실무는 sklearn `cosine_similarity`).
- ④코드 시연: block6 code(numpy로 코사인 유사도 직접 구현).
- ⑤실무 활용: block7 text(추천·검색·의미 비교 + 임베딩 공간 예고).

frames 상태 설계 의도(`cosine-angle-states`, matplotlib, 3상태): a=(3,1) 고정, b는 1.5·a(같은 방향)/a에 수직(직각)/-1.5·a(반대) — 길이는 늘 1.5배로 고정해 "길이 무관"을 강조. cos 값(+1.00/0.00/-1.00) 실계산.

static_output 실제 실행 검증: block6 code 실행 출력이 static_output과 바이트 정확 일치(A vs B: 1.0 / A vs C: 0.4472). frames 3개 webp 실재.

## §6 ai-link-embeddings — flow 재저작 (2026-07-07, 신규 math 표준, 종합 섹션)

`sections[5]`를 `body.flow` 6블록으로 재저작(종합/전망 섹션이라 다른 절보다 짧게). body는 `{katex,citations,flow}`만 보유.

flow 블록 구성: `text → text → formula → code → text → text`(6블록, **visual 없음**).

콘텐츠 축 적용 현황:
- ①개념/통합 조망: block1·block5 — 1~5절(집합·벡터/행렬/텐서·shape·norm거리·코사인)이 임베딩 무대에서 합쳐지는 그림 회수.
- ②AI 연결: 사실상 본문 전체(임베딩=AI 대상의 벡터화, 검색·추천·분류·RAG로 환원).
- ③수학 vs 코드 표기: **생략** — 새 표기를 도입하지 않는 종합 섹션이며 벡터 연산·거리(argmin)는 이미 2·4절에서 다룸(중복 방지).
- ④코드 시연: block4 code — king-man+woman≈queen을 2D 장난감 좌표로 실제 계산+최근접 탐색. "학습된 진짜 임베딩이 아니라 원리를 눈으로 보려는 2D 장난감 값"임을 explanation_md에 명시(정직성 장치).
- ⑤실무 활용: block6 text(검색·추천·분류·RAG = "임베딩 공간 위 최근접 탐색", 벡터 DB·ANN).

시각자료: **미부착**(math-track §6 종합/개관 섹션 기본값, `ai-tensor-gpu` 선례). 비교·전환·겹침 등 프레임이 담아야 할 단일 학습 포인트가 없고 서사·챕터 회수가 본체.

static_output 실제 실행 검증: block4 code 실행 출력이 static_output과 바이트 정확 일치(king-man+woman = [0.98 0.97], queen까지 거리 0.022, apple까지 거리 0.975, 가장 가까운 단어: queen).

## 시각화 (2026-07-05 추가 — 레거시, 신규 flow에서 참조 해제)
- `tensor-shapes`(animation): 하나의 (2,3,4) 텐서에서 스칼라→벡터→행렬→텐서를 부분으로 잘라 보여줌. **§2·§3 flow 재저작으로 양쪽 다 참조 해제** — 레거시 유예 보존(§8-15-1 warning), 학습자 화면 미노출.
- `norm-distance`(interactive): 같은 점을 지나는 세 등고선(마름모/원/정사각형)을 동시 표시. **§4 flow 재저작으로 참조 해제** — 레거시 유예 보존.
- `cosine-similarity`(interactive): cos을 내적/norm으로 실계산, b 길이 슬라이더. **§5 flow 재저작으로 참조 해제** — 레거시 유예 보존.

## §1·§2·§3 가독성 개선 파일럿 재구성 (2026-07-08, readability-pilot)

`_workspace/content/00_input/2026-07-08-readability-pilot.md` 표준을 §1·§2·§3에 적용. "기사 같음(쉬는 구간 없음)"을 **분할·리듬**으로 해소 — 분량은 늘리지 않고, 도입 훅 추가분만큼 본문 중복을 정리. visual/formula/code 블록의 katex·code·static_output·viz id는 보존(위치만 재배치), 소제목(`### …`)·콜아웃(`> …`)은 전부 **독립 소형 text 블록**(산문 블록의 인라인 편집성 보존).

- **§1 sets-and-data (7→14블록)**: 도입 훅(왜=수학은 "정해진 모임"만 다룸 / AI=교과서 첫 문장 $D$) + 소제목 4(사진첩 비유→표기·$\in$→무순서·무중복→AI 출석부) + 콜아웃 2.
- **§2 scalar-vector-matrix-tensor (7→14블록)**: 도입 훅(왜=네 그릇 / AI=딥러닝 값 전부) + 소제목 4(네 그릇→넷 다 텐서→차수 vs ndim→배치 축) + 콜아웃 2. 기존 편집 실험 잔재 정리(잉여 <br>·빈 스팬 제거, "배열(array)이라 부르고" 문장 복원).
- **§3 shape (7→17블록)**: 가장 긴 "글 벽"(AI 중요성+에러+표기 3문단)을 소제목 5개 단위로 분해(택배 라벨→모델 입구→shape mismatch→곱 vs 괄호→flatten) + 도입 훅 + 콜아웃 2.

렌더 지원: `.concept-prose blockquote`=강조 콜아웃 카드, `.concept-prose h3`=19px/700·상단 여백 확대(globals.css, 2026-07-08). 사용자 검수 통과 시 math-track.md·게이트에 정식 반영 + 타 커리큘럼 확산 예정.

### 2026-07-09 비유 보정(§1~§3) + 파일럿 확산(§4~§6)

**보정 기준**: readability-pilot.md "보정(2026-07-09)" — 비유의 목적은 정확한 정보 전달. 정의 선행, 섹션당 비유 1개·1~2문장, 1:1 대응 명시, 수학 용어 착지 문장 필수, 이야기 확장 금지.

- **§1**: 소제목 "집합 — 무엇이 들어 있는지 분명한 모임", 정의 선행 후 '명단' 비유 1문장(이름 소속=원소 소속) + 착지. "출석부" 중복 비유 삭제. (사용자 인라인 편집분 — 상품 ID 예시·<br> 구분·ink 스팬 — 보존 위에 적용)
- **§2**: 사용자가 인라인 편집기로 선행 재구성(16블록, <br>---<br> 구분, "### 수식 표현")한 상태 보존 — '그릇' 산문 1블록만 경보정(축 개수 1:1 착지 추가, "텐서이→텐서가" 조사 수정). 비유 1개(그릇).
- **§3**: 소제목 "shape — 텐서의 크기를 적은 라벨", 정의 선행 + 택배상자 1:1(치수=괄호 숫자). "레고 블록" 이중 비유 삭제 → 정확한 규칙 서술(원소별 덧셈=같은 shape, 행렬곱=열·행 일치). 비유 1개(택배상자).
- **§4 norm-and-distance (8→15블록)**: 훅 + 소제목 4(norm/거리 정의·거리가 AI 핵심·아래첨자 vs ord·실무 최근접) + 한 줄 정리 2. 비유 '자(尺)' 1개, 정의(거리=차이의 norm) 선행.
- **§5 similarity-cosine (7→14블록)**: 훅 + 소제목 4 + 한 줄 정리 2. 비유 '손전등' 1개(밝기=길이, 비추는 곳=방향 1:1 + 착지).
- **§6 ai-link-embeddings (6→11블록, 종합)**: 훅 + 소제목 4, 한 줄 정리 0(남발 방지). 비유 '의미의 지도' 1개(위치=의미, 가까움=닮음 1:1).

전 섹션 visual/formula/code 바이트 보존(통합 시 지문 대조 통과), 소제목/콜아웃 독립 블록, ~습니다체.

### 2026-07-09 §6 시각자료 추가 — embedding-analogy (이동 방향에 의미가 실린다)
- §6(ai-link-embeddings) "### 이동 방향에도 의미가 실린다" 단락 뒤에 frames 시각자료 신설(§6 최초 시각자료).
- viz `embedding-analogy` (matplotlib, 3상태): words(낱말 지도)·gender(man→woman ∥ king→queen 평행)·analogy(king−man+woman=result ≈ queen, 거리 0.022).
- **좌표는 §6 code 블록과 100% 공유**(king/man/woman/queen/apple) — 그림과 코드 출력이 정확히 일치(가짜 그림 아님). 착지 거리 0.022 = 코드 출력.
- src/embedding-analogy.py + frames/ 커밋(math-track §4·§5 frames 표준: 상태 버튼·GIF 금지·화이트 캔버스·단일 블루 팔레트·프레임 내 ASCII만·한글은 index.json label/alt). block 4를 두 문단으로 분리(king−man+woman 설명 / 가장 가까운 점 전환)하고 그 사이 삽입.

### 2026-07-09 시각자료 전면 재생성 (새 디자인 스펙 + 섹션당 다중 viz)
설계-우선 난점 스캔으로 챕터1 시각자료를 6개(1/섹션)→10개로 확장, 전부 새 디자인 스펙(tools/viz/DESIGN.md — 각진·정사각·고대비·프레임 내 한글 없음·수학정확)으로 재렌더. vizstyle 모듈 사용, matplotlib.
- §1 data-as-sets(whole/split/filter) 재렌더
- §2 tensor-dimension-ladder(차원 사다리 1상태로 변경) + **tensor-block(신규, 실제 성적 (2,4,3))** — 2개
- §3 **shape-label(신규, (4,3) 크기 라벨)** + reshape-preserves-count 재렌더 — 2개
- §4 l1-l2-distance 재렌더 + **nearest-search(신규, 최근접 탐색=AI 활용)** — 2개
- §5 cosine-angle-states 재렌더 + **cosine-length-invariance(신규, 길이 무관)** — 2개
- §6 embedding-analogy(정적 1상태로 재렌더)
소스: src/ch1-grids.py·ch1-vectors.py. 레거시 HTML viz(tensor-shapes·norm-distance·cosine-similarity)는 미배치(index.json 보존=숨김). in-page 렌더 검증 통과.

## 2026-07-31 챕터 1 개선·시각자료 v3.1 이관

- 중학생 수준 설명이 필요한 AI 엔지니어 지망 대학생을 기준으로 6개 절을 재검토했습니다. 기준선 FAIL이던 집합·코사인·임베딩 판본 정합을 고치고, PASS 절의 정의·fixture·하류 앵커는 보존했습니다.
- 노출 시각자료 9개를 자체완결 HTML로 이관했습니다. 산점·거리·각도·임베딩 5개는 matplotlib→토큰 SVG, 텐서·shape·reshape 4개는 직접 저작 경로입니다. 기존 frames와 v2 소스는 검수 이력으로 보존합니다.
- 모바일 잘림·언어/ARIA·reshape 상태 점프를 세 차례 개선↔검증했고, 최종 보고서 `critic-round3.md`에서 PASS를 받았습니다.
