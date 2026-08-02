# 11장 모델 구조 시각자료 개선 — 저작자 보고서 R2

## R1 FAIL 해결표

| 독립 검증 결함 | 해결 위치 | 해결 내용과 근거 |
|---|---|---|
| 목적 범주를 단일 작용 위치처럼 가르침 | `build-visible-html.py`의 `reg_norm_direct`, staging §11.3 visual 해설 | 정칙화 상태를 `weight decay→W·loss/optimizer`와 `dropout mask→activation h` 두 경로로 나눴습니다. 두 경로의 공통점은 위치가 아니라 과적합·일반화 격차 감소라는 목적임을 화면과 해설에 명시했습니다. 정규화 상태에도 “Dropout도 activation을 바꾼다”를 보여, activation 변경을 normalization의 전유물로 읽을 수 없게 했습니다. |
| LayerNorm affine와 출력 통계 모순 | `reg-vs-norm-purpose` 정규화 상태, staging §11.3 | LayerNorm을 표준화 `x̂=(x−μ)/√(σ²+ε)`와 affine `y=γx̂+β`로 분리했습니다. 평균≈0·표준편차≈1은 `x̂` 카드에만 표시하고, 실제 출력 `y`에는 “통계는 γ,β가 결정·고정 아님”을 표시했습니다. shape `[B,L,d]` 보존과 trainable `γ,β`의 역할을 함께 설명합니다. |
| 대표 embedding 구성을 전체 구조로 일반화 | `embedding_retrieval_direct`, staging §11.4 | 화면 첫 라벨을 “대표 배포 구성”으로 바꾸고 shared encoder가 필수가 아님을 표시했습니다. query/document encoder의 shared·분리 구조가 모두 가능하며, retriever 학습 중에는 trainable, 배포에서는 학습된 snapshot을 frozen으로 쓸 수 있다고 학습자 본문과 화면에 넣었습니다. |
| index/context 정체와 자산 간 불일치 | `embedding-retrieval-shape-flow`와 `rag-eval-pipeline` 양쪽 | Vector index `[N,d]`와 raw chunk store `[N,L]`를 같은 muted 점선 데이터 저장소 문법으로 통일했습니다. ANN의 top-k ids·scores `[B,k]`에서 ids로 원문 후보 `[B,k,L]`를 fetch하고, reranker scores `[B,k]`로 chunk 순서를 바꿔 context `[B,k,L]`를 만드는 경로를 두 자산에 모두 추가했습니다. 점수 벡터가 곧 context가 되는 shape 도약을 제거했습니다. |
| RAG 지표 정의와 모바일 판독성 회귀 | `rag_direct`, staging §11.6, `direct_doc` responsive CSS | 검색 상태 화면에 `recall@k=r/R`, `precision@k=r/k`, `R=전체 관련·r=검색된 관련·k=후보`, `hit@1·MRR=1위·순위 품질`을 복원했습니다. 세 자산은 480px 이하에서 별도 `320px` viewBox의 세로 구조로 전환합니다. 360px viewport에서 body·stage 여백을 제외한 약 314px에 렌더되므로 배율은 `314/320≈0.981`, 모바일 SVG 최소 12단위 글자는 약 11.8 CSS px입니다. R1의 4.5~5.8px 축소를 제거했습니다. |

## 잘 된 점·보호 항목 보존

- 두 상태 비교와 상태 라벨은 R1 그대로 유지했습니다: `정칙화 경로/정규화 경로`, `문서 인덱싱/질의 검색`, `검색 경계/답변 경계`.
- 유사도 밀집은 저장 순간이 아니라 query-document 비교와 순위 경계의 문제라는 설명을 유지했습니다.
- query→answer 전체 경로를 고정하고 평가 신호 귀속만 전환하는 §11.6 설계를 유지했습니다.
- §11.4의 단위 정육면체 부피 `1`, 칸 수 `6^d`, 상대 거리 대비 교정과 §11.6의 조건부 검색 적용·다섯 근거·무순서 원칙은 건드리지 않았습니다.
- section id/title, 기존 수식·코드·fixture, canonical concept/index/frontend/notes를 수정하지 않았습니다.

## R1→R2 분량

`main flow chars/600 + visuals`로 계산했으며 cell은 없습니다.

| 섹션 | R1 | R2 | 변화 |
|---|---:|---:|---:|
| §11.3 | 5,874자·시각 3개·12.79분 | 5,997자·시각 3개·12.99분 | 작용 위치 둘과 affine 의미 추가 |
| §11.4 | 6,077자·시각 4개·14.13분 | 6,327자·시각 4개·14.54분 | 구조 변형 한계와 원문 fetch 추가 |
| §11.6 | 6,220자·시각 3개·13.37분 | 6,462자·시각 3개·13.77분 | 지표 정의와 store→context 경로 복원 |

세 절 모두 10~15분 범위이며 collapse 의존은 없습니다.

## 반응형·접근성

- desktop state viewBox: reg `760×430`, embedding `760×430`, RAG `760×480`.
- mobile state viewBox: reg `320×660`, embedding `320×680`, RAG `320×790`.
- 각 자산은 같은 breakpoint 안에서 두 상태의 viewBox·높이가 동일합니다. `.viz-wide/.viz-narrow`는 `max-width:480px`에서 교체됩니다.
- 모바일 레이아웃은 가로 구조를 단순 축소하지 않고 세로 단계로 다시 배치했습니다. mobile SVG의 핵심 글자는 12~15단위입니다.
- MathML, `data-en`, `aria-pressed`, SVG `role=img`·`aria-label`, token color, 결정론을 유지했습니다.

## 검증

- `mathcheck` 지정 3개: **3/3 PASS**.
- staging JSON §11.3·§11.4·§11.6: `jq empty` PASS.
- 생성기 재실행 후 세 intended HTML checksum 불변을 확인합니다.
- `deploy-checklist-board.html`, `sparsity-1d-2d-3d-states.html`을 포함한 비소유 HTML은 HEAD와 byte-identical이어야 하며 최종 상태에서 별도 확인합니다.

## 남은 위험

- Chrome 제어 환경은 로컬 정적 서버 URL과 `data:` URL 접근을 보안 정책으로 차단했습니다. 정책 우회 없이 중단했으므로 실제 360px screenshot·상태 클릭은 아직 확인하지 않았습니다. 대신 responsive CSS, 활성 viewBox, 최소 글자 배율을 정적으로 검증했습니다. 리더가 index/canonical 병합 뒤 정상 레슨 URL에서 최종 브라우저 검증해야 합니다.
- 모바일 RAG는 지표 정의를 잃지 않기 위해 세로 길이가 큽니다. 자동 iframe 높이 조정 기준에서는 잘림 없이 읽히도록 설계했지만, 실제 레슨 화면에서 섹션 리듬이 지나치게 길지 않은지는 최종 렌더 판단이 남습니다.
- 신규 `embedding-retrieval-shape-flow`의 index 등록은 R1 보고서의 제안 JSON을 그대로 사용하며 리더 소관입니다.
