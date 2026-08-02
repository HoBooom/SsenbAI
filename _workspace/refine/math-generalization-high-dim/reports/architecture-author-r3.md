# 11장 모델 구조 시각자료 개선 — 저작자 보고서 R3

## R2 FAIL 해결

| 독립 검증 결함 | 해결 위치 | 해결 내용과 근거 |
|---|---|---|
| 넓은 RAG 화면에서 붉은 검색 경계가 reranker를 포함하지 않고 hit@1·MRR 신호도 reranker에 직접 연결되지 않음 | `build-visible-html.py`의 `rag_direct.pipeline("retrieval")`, staging §11.6 visual 해설 | 검색 경계를 계단형 path `M276 24 H570 V206 H500 V322 H254 V218 H276 Z`로 바꿨습니다. 이 경계는 ANN·top-k ids·vector index와 후보 chunks·reranker를 함께 감싸지만 Context·LLM은 제외합니다. recall@k·precision@k 점선은 ANN이 만든 후보 chunks의 아래쪽에 직접 닿고, hit@1·MRR 점선은 reranker 아래쪽에 직접 닿습니다. 화면 안에도 `순위 경계` 라벨을 추가했습니다. |

## 반응형 의미 정합

- 넓은 화면은 **후보 검색(recall·precision)**과 **재랭킹 순위(hit@1·MRR)**의 귀속을 각각 구조 노드까지 연결합니다.
- 480px 이하 모바일 화면의 지표 카드도 `ANN 후보: recall/precision`, `Reranker 순위: hit@1·MRR`로 같은 구분을 명시했습니다.
- staging §11.6 해설에는 붉은 경계가 ANN부터 reranker까지 감싸며 각 점선이 어느 단계에 닿는지 한 문장으로 고정했습니다.
- Playwright 실제 렌더를 1200×900과 360×1200에서 확인했습니다. 넓은 화면의 계단형 경계는 Context를 침범하지 않았고, 후보·reranker 평가선은 각 대상 아래에 닿았습니다. 모바일은 가로 축소가 아닌 320 viewBox 세로 구조로 렌더되며 지표 구분과 본문이 잘리지 않았습니다.

## R1·R2 보호 항목 보존

- 정칙화의 weight decay(W·loss/optimizer)와 dropout(activation h) 분리, LayerNorm의 `x̂` 표준화와 `y=γx̂+β` affine 분리를 유지했습니다.
- 대표 embedding 배포 구조의 shared/separate·trainable/frozen 한계, vector index `[N,d]`와 raw chunk store `[N,L]` 구분을 유지했습니다.
- RAG의 ids fetch `[B,k,L]`, reranker scores `[B,k]`, context `[B,k,L]` shape 경로와 `recall@k=r/R`, `precision@k=r/k`, hit@1·MRR 정의를 유지했습니다.
- 상태 라벨 `정칙화 경로/정규화 경로`, `문서 인덱싱/질의 검색`, `검색 경계/답변 경계`와 답변 경계 상태는 변경하지 않았습니다.
- section id/title, 기존 수식·코드·fixture, canonical concept/index/frontend/notes, 공유 `BRIEF.md`를 수정하지 않았습니다.

## R2→R3 분량

`main flow chars/600 + visuals` 기준입니다. §11.3과 §11.4는 본문 변화가 없고, §11.6에 평가 신호 귀속 설명 69자만 추가했습니다.

| 섹션 | R2 | R3 | 변화 |
|---|---:|---:|---:|
| §11.3 | 5,997자·시각 3개·12.99분 | 동일 | 없음 |
| §11.4 | 6,327자·시각 4개·14.54분 | 동일 | 없음 |
| §11.6 | 6,462자·시각 3개·13.77분 | 6,531자·시각 3개·13.89분 | 검색·순위 경계 귀속 명시 |

세 절 모두 10~15분 범위이며 collapse 의존은 없습니다.

## 검증

- `mathcheck` 지정 3개: **3/3 PASS**.
- staging JSON §11.3·§11.4·§11.6: `jq empty` PASS.
- 생성기 재실행 전후 intended HTML checksum 불변: 결정론 PASS.
- Chapter 11 소유 경로 대상 `git diff --check` PASS.
- 비소유 생성 HTML은 HEAD 대비 변경 없음. 생성기 전체 재실행 후에도 diff는 intended `reg-vs-norm-purpose.html`, `rag-eval-pipeline.html`, 신규 `embedding-retrieval-shape-flow.html`에만 남았습니다.
- 실제 렌더 QA: `/tmp/ch11-rag-r3-wide.png`(1200×900), `/tmp/ch11-rag-r3-mobile.png`(360×1200) 확인 PASS.

## 남은 위험

- R3는 검색 경계 상태의 검수 결함만 교정했습니다. 버튼으로 전환되는 답변 경계 상태는 R2 구조를 그대로 보존했으며 이번 실제 스크린샷에서는 기본 검색 상태만 렌더했습니다.
- 신규 `embedding-retrieval-shape-flow`의 canonical index 등록은 리더 소관입니다.
