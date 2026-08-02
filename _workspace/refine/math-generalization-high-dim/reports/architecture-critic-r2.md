# 챕터 11 모델 구조 시각자료 개선 — 독립 검증 R2

## 판정: FAIL

R1의 중대 결함 5건은 실제 staging·source·artifact에서 모두 해소됐습니다. 그러나 §11.6 데스크톱 `검색 경계` 상태가 본문이 귀속한 reranker 순위 경계를 붉은 경계 밖에 두는 **새 중대 결함 1건**을 만들었습니다. 따라서 R2는 PASS할 수 없습니다.

## R1 결함 해결 확인표

| R1 중대 결함 | R2 실제 상태 | 판정 |
|---|---|---|
| 목적 범주를 단일 작용 위치처럼 가르침 | §11.3 본문·화면이 weight decay는 `W`와 loss/optimizer, dropout은 activation `h`에 작용한다고 분리하고, 공통점은 위치가 아니라 과적합 억제 목적이라고 명시 | **해소** |
| LayerNorm affine와 출력 통계 모순 | 표준화 결과 `x̂`에만 `μ≈0·σ≈1`, affine 출력 `y=γx̂+β`에는 통계가 `γ,β`에 따라 정해져 고정되지 않는다고 본문·wide/mobile 화면·note가 일치 | **해소** |
| 대표 embedding 구성을 전체 구조로 일반화 | `대표 배포 구성`과 shared/분리 encoder 가능, 학습 중 trainable·배포 snapshot 고정이라는 범위가 본문·화면·note에 모두 노출 | **해소** |
| index/context 정체와 자산 간 불일치 | §11.4·§11.6 모두 vector index `[N,d]`와 chunk store `[N,L]`를 muted 저장소 문법으로 통일하고, top-k ids `[B,k]` → raw chunk fetch `[B,k,L]` → reranker score로 재배열 → context `[B,k,L]` 경로를 표시 | **해소** |
| RAG 지표 정의와 모바일 판독성 회귀 | `recall@k=r/R`, `precision@k=r/k`, `R/r/k`, hit@1·MRR가 본문·wide/mobile 화면·note에 복원됨. 480px 이하에서 320 폭 세로 SVG로 전환되어 360px 최소 핵심 글자 약 11.8 CSS px | **해소** |

## 직전 확정본·R1 대비 diff 요약 (직접 확인한 것)

- canonical `concept.json`, `visualizations/index.json`, frontend mirror, `notes.md`는 수정되지 않았습니다. 변경은 공통 생성기, 소유 HTML 2건, 신규 HTML 1건, staging §11.3·§11.4·§11.6에 한정됩니다.
- 상태 id·라벨은 R1과 동일합니다: `정칙화 경로/정규화 경로`, `문서 인덱싱/질의 검색`, `검색 경계/답변 경계`.
- 각 상태는 wide와 mobile SVG를 함께 가지며 breakpoint 안에서 두 상태의 viewBox가 같습니다: reg `760×430 / 320×660`, embedding `760×430 / 320×680`, RAG `760×480 / 320×790`.
- `mathcheck` 지정 3개 **3/3 PASS**, staging JSON **3/3 파싱 PASS**입니다.
- 공통 생성기를 임시 복제 경로에서 재실행한 결과 17개 HTML이 현재 artifact와 **17/17 byte-identical**이었습니다. 생성 후 mismatch는 0건입니다.
- HEAD 대비 tracked visualization diff는 `build-visible-html.py`, `reg-vs-norm-purpose.html`, `rag-eval-pipeline.html`뿐이며 신규 `embedding-retrieval-shape-flow.html` 외 비소유 자산 diff는 0입니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표 도달 여부)

세 staging 절에는 collapse가 없습니다. §11.3의 작용 위치와 목적 구분, §11.4의 대표 구성 한계·원문 회수, §11.6의 지표 정의·답변 평가가 모두 주 흐름에 있어 접기 의존은 없습니다. 다만 §11.6 wide 시각에서 검색 경계의 범위가 본문과 다르므로 주 흐름의 시각적 판단은 아래 결함 때문에 완결되지 않습니다.

## 하류 인용 보존 확인

- §11.3 정칙화/정규화 → §11.6 세 번째 질문, §11.4 고차원 검색·원문 회수 → §11.6 조건부 RAG 평가, §11.5 규모·예산 → §11.6 다섯 번째 질문 연결은 보존됐습니다.
- R1에서 보호한 §11.4 부피 `1`·칸 수 `6^d`·상대 거리 대비, §11.6 조건부 검색 적용·다섯 근거·무순서 원칙이 유지됩니다.
- RAG의 `recall@k=r/R`, `precision@k=r/k`, hit@1·MRR 분리도 본문과 자산에서 복원됐습니다.
- §11.4의 vector index/chunk store/ids/fetch/reranker/context 판본이 §11.6에서도 같은 shape와 순서로 회수됩니다.

## 분량 재계산

`main-flow body_md + explanation_md` 문자 수와 visual 고정비를 다시 계산했습니다. 실습 셀은 없습니다.

| 절 | 직접 집계 | 시간 |
|---|---:|---:|
| §11.3 | 5,997자 + 시각 3개 | `5997/600+3 = 12.995분` |
| §11.4 | 6,327자 + 시각 4개 | `6327/600+4 = 14.545분` |
| §11.6 | 6,462자 + 시각 3개 | `6462/600+3 = 13.77분` |

세 절 모두 10~15분 범위입니다.

## 360·768·1200 반응형 및 상태 전환

- source의 breakpoint는 `max-width:480px`입니다. `viz-wide`와 `viz-narrow`가 서로 교대하고, SVG는 `width:100%; height:auto`이며 `min-width`가 없습니다.
- body 좌우 28px, stage 좌우 16px와 border 2px을 제외한 근사 SVG 폭은 360에서 314px, 768에서 722px, 1200에서 1154px입니다.
- 360px은 320 폭 mobile viewBox를 사용해 배율 `314/320≈0.981`; mobile 핵심 글자 12~15단위는 약 11.8~14.7 CSS px입니다. R1의 4.5~5.8px 축소는 해소됐습니다.
- 768px과 1200px은 760 폭 wide viewBox를 사용합니다. 배율은 각각 약 0.95와 1.52이며, wide 최소 11단위 글자는 약 10.5px와 16.7px입니다.
- 각 breakpoint에서 두 상태의 viewBox·높이는 동일합니다. 상태 JS는 `.frame.on`을 같은 `data-s`로 전환하고 버튼 `aria-pressed`를 함께 바꿉니다. 소스상 상태 전환 높이 점프 조건은 없습니다.
- Chrome 정적 파일 탐색은 R1과 마찬가지로 보안 정책에서 문서 로드 전에 차단됐습니다. 실제 360/768/1200 screenshot, DOM scrollWidth, console, 버튼 클릭은 **미확인**이며 위 결과는 source·artifact의 정적 계산입니다. 브라우저 확인을 수행했다고 주장하지 않습니다.

## 결함 10유형 재검사

1. **본문 주장↔그림 거짓 — 새 재발 1건.** §11.6 본문은 hit@1·MRR를 reranker 순위 경계에 귀속하지만 wide `검색 경계` 붉은 상자는 ANN·ids/scores·vector index까지만 감싸고 reranker는 제외합니다.
2. **목록·판본 어긋남 — 재발 없음.** `R/r/k`, recall, precision, hit@1·MRR 판본이 본문·wide/mobile·note에 일치합니다.
3. **인용 문자열 화면 부재 — 재발 없음.** 상태 라벨, shape, metric 공식과 변수 풀이가 wide/mobile artifact에 있습니다.
4. **판단 변수 미노출 — 새 재발.** wide 상태에서 어느 경계가 reranker 순위 품질을 책임지는지 붉은 경계와 metric 연결선으로 판별할 수 없습니다.
5. **공백·잘림·내부 스크롤 — 정적 재발 없음.** 세 폭에서 min-width가 없고 breakpoint별 배율·같은 상태 높이를 확인했습니다. 실제 브라우저 scroll·clipping은 미확인입니다.
6. **동일 개념 색 충돌 — 재발 없음.** §11.4/§11.6 vector index와 chunk store는 muted 저장소 문법, reranker는 primary 학습 가능 문법으로 일치합니다.
7. **무출처 빈도·최상급 — 새 재발 없음.** 이번 변경에 새 세계 빈도·최상급 단정이 없습니다.
8. **근거 없는 순서 주장 — 새 재발 없음.** 인덱싱/질의, 검색/답변은 상태 비교이며 임의의 우열 순서를 주장하지 않습니다.
9. **자산 간 상호작용 — 자산 쌍 충돌 해소.** 변경 자산 3개의 3쌍을 다시 대조했습니다. reg↔embedding, reg↔RAG에 의미색·shape 충돌이 없고, embedding↔RAG의 저장소 문법과 ids→raw chunks→reranker→context 흐름이 일치합니다. 새 결함은 RAG 단일 자산 내부의 경계 표시입니다.
10. **'적용됨' 미적용 — 부분 재발.** R1 5건 해소, 분량, viewBox, mathcheck, JSON, 17/17 재생성, 비소유 diff 신고는 실제와 일치합니다. 그러나 “검색 지표가 ANN 후보와 reranker 순위 경계에 연결된다”는 staging 설명은 wide artifact의 붉은 경계와 일치하지 않습니다.

## 아쉬운 점

### [중대] wide RAG의 검색 경계가 reranker 순위 평가를 경계 밖에 둠
- **위치**: `build-visible-html.py:439-480`, `rag-eval-pipeline`의 wide `[검색 경계]` 상태, staging §11.6 visual block
- **무엇이 아쉬운가**: staging은 recall·precision이 ANN 후보를, hit@1·MRR가 최종 순위를 진단하며 “세 신호가 ANN 후보와 reranker 순위 경계에 연결된다”고 설명합니다. 그러나 wide SVG의 붉은 `검색 경계`는 `x=276..570, y=24..206`으로 ANN·ids/scores·vector index만 감싸고, `y=230..310`의 Reranker는 경계 밖입니다. hit@1·MRR 카드의 점선도 reranker에 직접 닿지 않습니다.
- **왜 문제인가**: 768·1200px 학습자는 붉은 경계를 의미 단서로 읽을 때 hit@1·MRR를 reranker 이후 순위 품질이 아니라 ANN 후보 단계의 지표로 묶게 됩니다. 이번 R2가 복원한 “후보 누락과 순위 실패를 나눈다”는 진단 목표가 wide 화면에서 다시 흐려집니다.

## 남은 관찰 (PASS 사유 아님)

- mobile RAG는 지표 패널이 reranker 이후에 놓이고 별도 경계 사각형이 없어 wide와 같은 공간적 모순은 없습니다.
- mobile RAG의 790단위 SVG는 360px에서 약 775px 높이입니다. 자동 iframe 높이 조정 전제에서는 잘림 근거가 없지만 실제 레슨 리듬은 브라우저 미확인입니다.
- `mathcheck` 3/3은 도식 `claims:[]` 통과이므로 경계 사각형의 의미 귀속을 검증하지 않습니다.
- 신규 asset의 index 미등록은 리더 병합 전 staging 절차이므로 FAIL 사유가 아닙니다.

## 자가신고 12건에 대한 판단

1. **R1 목적/위치 결함 해소**: 사실입니다.
2. **LayerNorm affine/통계 결함 해소**: 사실입니다.
3. **shared/frozen 일반화 한계 노출**: 사실입니다.
4. **vector index·chunk store·raw fetch 경로 통일**: 사실입니다.
5. **RAG 정의와 변수 풀이 복원**: 사실입니다.
6. **mobile 320 viewBox와 최소 글자 배율**: source·artifact와 계산이 일치합니다.
7. **상태 id·라벨과 보호 항목 보존**: 사실입니다.
8. **분량 12.99/14.54/13.77분**: 독립 계산과 일치합니다.
9. **desktop/mobile viewBox 쌍과 breakpoint**: 사실입니다.
10. **mathcheck·JSON**: 3/3씩 재현했습니다.
11. **source→artifact 결정론과 비소유 diff 0**: 임시 복제에서 17/17 byte-identical, 비소유 tracked diff 0을 확인했습니다.
12. **실제 Chrome 렌더 미확인**: 사실이며 보고서의 위험 신고와 일치합니다. 다만 wide 검색 경계의 의미 불일치는 정적 source/artifact에서 이미 확인됩니다.

## 잘 된 점 (되돌리지 말 것)

- 정칙화의 weight decay `W` 경로와 dropout activation `h` 경로를 분리하고, 분류 기준을 목적에 둔 설명.
- LayerNorm의 표준화 `x̂`와 affine 출력 `y=γx̂+β`, 0·1 통계의 적용 범위를 분리한 화면과 본문.
- shared/분리 encoder, 학습 trainable/배포 frozen snapshot을 모두 정상 변형으로 둔 §11.4 범위 설명.
- vector index `[N,d]`와 raw chunk store `[N,L]`의 역할 구분, ids로 원문을 가져온 뒤 score로 재배열하는 shape 흐름.
- §11.4와 §11.6에서 저장소·trainable·shape 색 문법을 통일한 점.
- `recall@k=r/R`, `precision@k=r/k`, `R/r/k`, hit@1·MRR, 문맥 충실성·답변 정확성의 구분을 복원한 문면.
- 480px 이하에서 가로 구조를 세로 320 viewBox로 바꾸고 두 상태 높이를 동일하게 유지한 반응형 구조.
- 상태 라벨↔`visual.body_md`, MathML, `data-en`, ARIA, 결정론 17/17, 기존 수학·하류 보호 항목.

**다음 라운드에서 위 잘 된 점과 R1에서 해소된 5건을 되돌리지 말 것.**
