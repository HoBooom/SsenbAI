# 8.6 저자 보고 — LLM·ViT·추천·그래프 종합

## 산출물·분량

- staging `sections/06-ai-link-llm-vit-recsys-graph.json`
- HTML 4개: LLM 3상태, ViT 4상태, 추천 3상태, graph 3상태
- candidate index `06-viz-index-items.json`
- 같은 id source 4개 + 공용 `domain_attention_v3_common.py`
- 기존 LLM/ViT/추천 frames source는 `.v2-frames.py.bak`으로 보존했고 frames를 삭제하지 않았습니다.
- 공유 concept/index/frontend/notes/QA/다른 절은 수정하지 않았습니다.

20 flow blocks, visual 4, code 0, collapse 0입니다. 주 흐름 4,222자로 `4,222/600+4=11.04분`; 보조 해설 포함 4,455자로 11.43분입니다.

## 개선 핵심

- 앞 8.1~8.5를 새 절 번호로 연결하고 수식 재강의 대신 `(입력 단위, 허용 후보, 위치/구조, mask, 출력 목표)` 다섯 축으로 종합했습니다.
- 공통점을 “수식 한 글자도 동일”이 아니라 `허용 후보 점수→정규화→value 가중합` 골격으로 제한했습니다. graph의 additive·edge-aware score 가능성을 명시했습니다.
- LLM 단일 query weight는 설명 fixture이며 문맥 이해 전체의 증거가 아님을 밝혔습니다.
- ViT 4×4=16 patch와 16×16 pixel patch는 예시이며 model마다 달라짐을 명시했습니다.
- 추천의 최근 SF weight를 고정 fixture로 제한했습니다.
- graph는 adjacency 이웃 B·C와 선택적 self-loop A만 후보이며 비연결 D·E는 neighborhood mask로 제외했습니다.

## 도메인 대응

- LLM: text token | causal history | position | causal mask | next-token
- ViT: patch | 보통 전체 patch | 2D 위치 | 기본형 mask 없음 | 분류·표현
- 순차 추천: item/action | causal history | time/order | causal+padding | next-item
- graph: node | 연결 이웃(+선택적 self-loop) | edge/adjacency | neighborhood mask | node·link·graph 출력

## 검증

- backend `validate_concept`: `[]`
- Desktop viz venv `mathcheck`: 4/4 PASS
- 모든 상태 `viewBox=0 0 920 430`, HTML 자체완결, 외부 요청·CDN·연속 조작·난수 0건
- LLM visual은 token 6개와 causal matrix 6×6로 같은 fixture 수를 유지합니다.
- visual body 상태 문단과 버튼 수·라벨은 3/4/3/3으로 일치합니다.

## 결함 10유형 자가 점검

1. 화면 수치와 fixture weight·patch 수를 mathcheck로 대조했습니다.
2. token/patch/item/node 목록과 상태 수·순서를 대조했습니다.
3. causal history, 2D 위치, time/order, neighborhood mask가 화면에 실제 표시됩니다.
4. 후보 집합을 가르는 변수(causal 삼각형, 전체 patch, history, adjacency)가 화면에 있습니다.
5. 단일 viewBox와 반응형 SVG를 사용합니다.
6. 파랑=허용/표현, 주황=query·causal/self, 회색=제외로 일관됩니다.
7. LLM 이해·patch 크기·추천 최근성의 무출처 보편 단정을 제거했습니다.
8. 네 도메인은 우열 순서가 아니라 비교 축으로 제시했습니다.
9. 네 asset은 도메인별 판단 목표가 분리되어 상호 모순이 없습니다.
10. staging·HTML·source·candidate index를 재독하고 schema/mathcheck를 실행했습니다.

## 검수 FAIL 반영

- 원인: 추천 ② 상태가 `item emb`, `+order`, `item emb`, `+time`을 sequence의 독립 칸으로 번갈아 그려 time/order가 별도 token처럼 보였습니다.
- 수정: 다섯 history item을 모두 유지하고 각 칸 안을 `{item} / emb + time i` 결합 표현으로 바꿨습니다. 화면에 “time/order는 별도 token이 아니라 각 item 표현에 더하는 정보”를 명시했습니다.
- 회귀 확인: `drama`, `sf-1`, `comedy`, `sf-2`, `sf-3`가 ② 상태에서도 유지되고 `emb + time 0`부터 `emb + time 4`가 각각 대응 item 안에 표시됩니다. 재생성 후 mathcheck 1/1 PASS입니다.
