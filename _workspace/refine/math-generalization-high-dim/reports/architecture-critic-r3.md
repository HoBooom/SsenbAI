# 챕터 11 모델 구조 시각자료 개선 — 독립 검증 R3

## 판정: PASS

R2의 단일 중대 결함은 source·artifact·staging과 1200px 실제 렌더에서 모두 해소됐습니다. 검색 후보 품질과 reranker 순위 품질의 경계가 다시 구별되며, R1에서 해소된 5건과 R2 보호 항목에도 회귀가 없습니다.

## 결함별 resolution table

| 이전 결함 | 직접 확인한 R3 상태 | 판정 |
|---|---|---|
| R2: wide RAG의 붉은 검색 경계가 reranker를 제외함 | `build-visible-html.py`와 생성 artifact의 계단형 path `M276 24 H570 V206 H500 V322 H254 V218 H276 Z`가 ANN·ids/scores·vector index·후보 chunks·reranker를 감싸고 Context·LLM은 제외합니다. 1200px 실제 렌더에서도 같은 범위를 확인했습니다. | **해소** |
| R2: hit@1·MRR 신호가 reranker에 직접 연결되지 않음 | recall·precision 점선은 후보 chunks 아래에, hit@1·MRR 점선은 `Reranker` 아래에 직접 닿습니다. `순위 경계` 라벨도 노출됩니다. | **해소** |
| R1: 목적 범주를 단일 작용 위치처럼 가르침 | weight decay의 `W`·loss/optimizer 경로와 dropout의 activation `h` 경로, 공통 목적인 과적합 억제가 그대로 보존됐습니다. | **해소 유지** |
| R1: LayerNorm affine와 출력 통계 모순 | `x̂`의 표준화 통계와 `y=γx̂+β`의 affine 출력 통계를 구분한 본문·화면·note가 유지됩니다. | **해소 유지** |
| R1: 대표 embedding 구성을 전체 구조로 일반화 | shared/separate encoder와 trainable/frozen의 범위 한계가 본문·wide/mobile 화면에 유지됩니다. | **해소 유지** |
| R1: vector index와 raw chunk store 정체 불일치 | vector index `[N,d]`, chunk store `[N,L]`, ids `[B,k]`, fetch/context `[B,k,L]`, reranker score `[B,k]`의 역할과 순서가 §11.4·§11.6에서 일치합니다. | **해소 유지** |
| R1: RAG 지표 정의·모바일 판독성 회귀 | `recall@k=r/R`, `precision@k=r/k`, `R/r/k`, hit@1·MRR 정의가 wide/mobile과 본문에 남아 있고, 360px은 320 viewBox의 세로 구조를 사용합니다. | **해소 유지** |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- R2→R3의 의미 변경은 RAG `검색 경계` 상태에 집중됩니다. wide 경계 path, metric 연결선, `순위 경계` 라벨, mobile의 `ANN 후보`/`Reranker 순위` 라벨, staging §11.6 해설이 함께 바뀌었습니다.
- 답변 경계 상태와 §11.3·§11.4의 본문·구조는 유지됐습니다.
- 상태 id와 표시 라벨은 `정칙화 경로/정규화 경로`, `문서 인덱싱/질의 검색`, `검색 경계/답변 경계`로 보존됐습니다.
- canonical `concept.json`, `visualizations/index.json`, frontend mirror, `notes.md`, 공유 `BRIEF.md`에는 이번 R3 해결을 위한 변경이 없습니다.
- R3 source와 artifact에 계단형 경계, 세 metric 연결 path, wide/mobile 라벨이 동일하게 존재합니다. R2에서 확인한 생성기 결정론 구조와 직접 도식의 비확률적 생성 경로도 유지됩니다.

## 접힘 통독 검사

§11.3·§11.4·§11.6 staging에는 collapse가 없습니다. 접기를 열지 않아도 정칙화와 정규화의 역할 구분, embedding 검색의 벡터 순위→원문 회수, RAG의 후보 검색→재랭킹→답변 평가를 따라갈 수 있습니다. R2에서 끊겼던 검색 후보 지표와 순위 지표의 시각적 이음새도 R3에서 복구됐습니다.

## 하류 인용 보존 확인

- §11.3의 정칙화/정규화 구분이 §11.6의 배포 점검 질문으로 이어지는 연결이 보존됐습니다.
- §11.4의 고차원 검색, vector index·chunk store 구분, ids 기반 원문 회수가 §11.6 RAG 구조에서 같은 shape와 순서로 회수됩니다.
- §11.5의 규모·예산이 §11.6의 다섯 번째 배포 질문으로 이어집니다.
- R1 보호 대상인 §11.4의 칸 수 `6^d`, 상대 거리 대비와 §11.6의 조건부 검색 적용·다섯 근거·무순서 원칙이 유지됩니다.
- 사라진 문장을 뒤 절이 전제로 호출하는 하류 인용 단절은 발견되지 않았습니다.

## 분량 재계산

`main-flow body_md + explanation_md` 문자 수와 visual 고정비를 적용했습니다. 실습 셀은 없습니다.

| 절 | 직접 집계 | 시간 |
|---|---:|---:|
| §11.3 | 5,997자 + 시각 3개 | `5997/600+3 = 12.995분` |
| §11.4 | 6,327자 + 시각 4개 | `6327/600+4 = 14.545분` |
| §11.6 | 6,531자 + 시각 3개 | `6531/600+3 = 13.885분` |

세 절 모두 10~15분 범위입니다. §11.6의 R2 대비 증가는 69자이며 검색·순위 귀속을 주 흐름에서 명시하는 데 쓰였습니다.

## 360·768·1200 반응형 및 두 상태 전환

- breakpoint는 `max-width:480px`이고 SVG는 `width:100%; height:auto`이며 `min-width`가 없습니다.
- 360px에서 320 폭 mobile viewBox가 사용됩니다. stage 내부 폭 약 314px 기준 배율은 `314/320≈0.981`이고 핵심 12단위 글자는 약 11.8 CSS px입니다. 360×1200 실제 렌더에서 세로 RAG 흐름, `ANN 후보`와 `Reranker 순위` 라벨, 본문 무잘림을 확인했습니다.
- 768px과 1200px은 760 폭 wide viewBox를 사용합니다. stage 내부 폭 근사는 각각 722px·1154px, 배율은 약 0.95·1.52입니다. 1200×900 실제 렌더에서 계단형 경계가 Context를 침범하지 않고 세 점선이 각 대상에 닿는 것을 확인했습니다.
- 두 상태의 viewBox는 breakpoint별로 같습니다: reg `760×430 / 320×660`, embedding `760×430 / 320×680`, RAG `760×480 / 320×790`.
- 상태 JS는 같은 `data-s`의 frame을 전환하고 버튼 `aria-pressed`를 함께 갱신합니다. 두 상태의 동일 높이 때문에 source상 전환 높이 점프 조건은 없습니다.
- R3 실제 screenshot은 기본 `검색 경계` 상태의 1200·360만 확인했습니다. 768과 `답변 경계` 상태는 source·artifact의 viewBox, 배치, 전환 계약으로 확인했습니다.

## mathcheck·JSON·결정론 회귀

- 지정 자산 `reg-vs-norm-purpose.html`, `embedding-retrieval-shape-flow.html`, `rag-eval-pipeline.html`: `mathcheck` **3/3 PASS**.
- staging §11.3·§11.4·§11.6 JSON: `jq empty` **3/3 PASS**.
- R2의 생성기 임시 재생성 결과는 전체 artifact byte-identical이었고, R3 변경 source와 생성 artifact의 경계·연결 path·라벨 문자열은 전량 일치합니다. R3가 수정한 직접 도식 경로에는 시간·난수·외부 입력이 없습니다.
- 지정 소유 경로의 `git diff --check` 실행은 오류 없이 완료됐습니다.

## 결함 10유형 재검사

1. **본문 주장↔그림 거짓:** 재발 없음. §11.6의 검색 후보·순위 귀속이 wide/mobile 도식과 일치합니다.
2. **목록·판본 어긋남:** 재발 없음. `R/r/k`, recall, precision, hit@1·MRR 판본이 일치합니다.
3. **인용 문자열 화면 부재:** 재발 없음. 상태 라벨, shape, metric 공식·변수 풀이가 wide/mobile에 있습니다.
4. **판단 변수 미노출:** 재발 없음. 후보 누락과 reranker 순위 실패를 각각 어느 단계에서 판단하는지 노출됩니다.
5. **공백·잘림·내부 스크롤:** 360·1200 실제 렌더와 768 정적 계산에서 재발 근거가 없습니다.
6. **동일 개념 색 충돌:** 재발 없음. vector index/chunk store/reranker의 문법이 §11.4·§11.6에서 일치합니다.
7. **무출처 빈도·최상급:** 새 결함 없음.
8. **근거 없는 순서 주장:** 새 결함 없음. 상태 비교와 구조 흐름을 임의의 학습 우열로 바꾸지 않았습니다.
9. **자산 간 상호작용:** 변경 자산 3개의 3쌍을 대조했습니다. reg↔embedding, reg↔RAG, embedding↔RAG에서 의미색·shape·저장소 문법 충돌이 없습니다.
10. **‘적용됨’ 미적용:** R3의 경계·연결·mobile 라벨·staging 설명 주장이 실제 source·artifact에 반영됐습니다.

## 아쉬운 점

학습을 실제로 망가뜨리는 새 결함이나 회귀는 발견되지 않았습니다.

## 남은 관찰 (PASS 사유 아님)

- R3의 실제 렌더 증거는 1200·360의 `검색 경계` 상태입니다. 768과 `답변 경계` 상태는 정적 source·artifact 검증입니다.
- `mathcheck`의 도식 자산은 `claims:[]`이므로 경계의 의미 귀속 자체를 자동 판정하지 않습니다. 이번 판정에서는 source·artifact 대조와 실제 렌더 독해로 보완했습니다.
- 신규 `embedding-retrieval-shape-flow`의 canonical index 등록은 리더 병합 단계 소관이며 이번 개선본의 학습 결함은 아닙니다.

## 자가신고 10건에 대한 판단

1. **계단형 검색 경계가 reranker를 포함하고 Context·LLM을 제외함:** source·artifact·1200 렌더에서 사실입니다.
2. **recall·precision은 후보 chunks, hit@1·MRR는 reranker에 연결됨:** source·artifact·1200 렌더에서 사실입니다.
3. **mobile이 ANN 후보와 reranker 순위를 구분함:** source·artifact·360 렌더에서 사실입니다.
4. **staging §11.6 해설 동기화:** 사실입니다.
5. **R1의 5개 해결과 R2 보호 항목 보존:** 사실입니다.
6. **분량 12.99·14.54·13.89분:** 독립 계산과 일치합니다.
7. **collapse 의존 없음:** 사실입니다.
8. **mathcheck·JSON 통과:** 각각 3/3 재현했습니다.
9. **두 상태의 반응형 viewBox·높이 보존:** source·artifact에서 사실입니다.
10. **실제 렌더 범위가 검색 상태 1200·360에 한정됨:** 저자 위험 신고와 실제 증거 범위가 일치합니다.

## 잘 된 점 (되돌리지 말 것)

- RAG 검색 경계를 ANN 후보 생성에서 reranker 순위 결정까지 감싸되 Context·LLM과 분리한 구조.
- recall·precision을 후보 chunks에, hit@1·MRR를 reranker에 직접 연결한 진단 귀속.
- mobile에서 `ANN 후보`와 `Reranker 순위`를 문장으로 명시해 wide의 공간 관계를 보존한 점.
- weight decay `W` 경로와 dropout activation `h` 경로, 과적합 억제 목적을 분리한 설명.
- LayerNorm의 표준화 `x̂`와 affine 출력 `y=γx̂+β`, 통계 적용 범위를 구분한 설명.
- shared/separate encoder와 trainable/frozen을 모두 정상 변형으로 둔 범위 설명.
- vector index `[N,d]`와 chunk store `[N,L]`, ids→raw chunks→reranker→context의 shape 흐름.
- `recall@k=r/R`, `precision@k=r/k`, `R/r/k`, hit@1·MRR, 문맥 충실성·답변 정확성의 구분.
- breakpoint별 세로 대체 구조와 두 상태 동일 높이, 상태 라벨·MathML·`data-en`·ARIA 보존.

**다음 라운드에서 위 항목과 R1에서 해소된 5건을 되돌리지 말 것.**
