# 저작 노트 — math.transformer-math (개념 전용 레슨, 신규)

- **개념 전용 레슨**(content-schema §3): notebook.json·binds_cells 미사용. 섹션 6개는 curriculum.json의 sub_topics를 그대로 승격(id 케밥, title 동일).
- **신규 저작**: 레거시 body_md 없이 처음부터 `body.flow` [시각→설명] 표준으로 저작(math-track.md).

## 6/6 섹션 완료 (2026-07-07)

- **§1 embedding-and-positional-encoding(7블록)**: 토큰→벡터 룩업 테이블, $PE_{(pos,2i)}=\sin(pos/10000^{2i/d})$ — attention은 순서를 모른다는 문제의식(§3 예고). **frames `positional-encoding-frequency-states`**(3상태: high-freq(파장 6)/low-freq(파장 200)/combined(위치별 지문)).
- **§2 qkv(7블록)**: 같은 토큰이 $W_Q,W_K,W_V$ 세 투영으로 Q·K·V 세 역할로 변신(도서관 비유). 모든 위치가 가중치 공유. **frames `qkv-projection-states`**(3상태: query/key/value 방향 갈라짐).
- **§3 scaled-dot-product-attention(10블록)**: $\text{Attention}(Q,K,V)=\text{softmax}(QK^T/\sqrt{d})V$ — 3단계(점수→확률→가중평균), $\sqrt{d}$ 스케일링 근거를 정보이론 챕터 softmax 포화와 연결. causal masking 예고. **frames `attention-scaling-states`**(2상태: unscaled(90.1% 쏠림)/scaled(29.1% 고른 분산)).
- **§4 multi-head-attention(7블록)**: $d_{model}$을 $h$개 head로 쪼개 병렬 attention 후 concat. reshape로 for 루프 없이 GPU 병렬. **frames `multi-head-pattern-states`**(2상태: head-1(국소 패턴)/head-2(it→cat 의미 패턴)).
- **§5 residual-and-layer-norm(8블록)**: $y=x+\text{Sublayer}(x)$ + layer norm 다림질 — gradient 지름길, 최적화 챕터 기울기 소실/폭발과 연결. pre-LN vs post-LN 관행. **frames `residual-stability-states`**(2상태: without-residual(불안정 요동)/with-residual(2.83 고정)).
- **§6 ai-link-llm-vit-recsys-graph(6블록, 종합)**: 1~5절 인용 회수, 같은 attention 수식이 LLM(토큰)·ViT(패치)·순차추천(아이템)·GAT(이웃노드)에 재사용됨을 조망. 시각자료 미부착(종합 섹션 원칙).

모든 code 블록 static_output은 실제 python3 실행 결과와 바이트 일치 확인. 프론트 미러 동기화는 sync-viz-assets.py로 완료 예정.

## 가독성 리듬 표준 확산 적용 (2026-07-09, math-track §2b)

챕터1(data-representation)에서 확정한 가독성 리듬 표준(도입 훅 · `###` 소제목 분할 · `> **한 줄 정리**` 콜아웃 · 비유 원칙)을 6개 섹션 전체에 확산 적용. **visual/formula/code 자산은 전 필드 바이트 보존**(재구성은 배치만; 6/6 섹션 자산 지문 일치 확인). text 산문만 재작성·분할. body 산문 순증가는 **-3.7%**(하네스 분량 원칙: 훅 추가분만큼 중복 서술 정리) — 전체 +20%는 전부 훅/소제목/콜아웃 구조 요소.

- **§1 embedding(7→14블록)**: 훅 O · 소제목 4(embedding 룩업 / 순서 문제·PE / 표기 차이 / 실무) · 한 줄 정리 2 · 비유 1(도입 '의미의 지도'; 시각자료 내 '시계 초·분·시침'은 preserved visual). 훅에 첫 층·토큰 수 흡수, T0에서 중복 제거.
- **§2 qkv(7→16블록)**: 훅 O · 소제목 5(세 역할 필요성 / 세 방향 선형변환 / attention 재료 / 표기 차이 / 실무) · 한 줄 정리 2 · 비유 1(도서관 검색: Query=질문·Key=색인 태그·Value=책 내용, 1:1 명시 + Q·K·V 착지로 압축). T2의 '무대/등장인물' 확장 표현 축소.
- **§3 scaled-attention(10→18블록)**: 훅 O · 소제목 5(3단계 개요 / 1·2단계 내적·softmax / √d 스케일 / 3단계 가중평균·코드 / 실무 masking) · 한 줄 정리 2 · 비유 0(bag of tokens는 용어). softmax의 '심장' 문단은 훅으로 이관해 T3 축약.
- **§4 multi-head(7→16블록)**: 훅 O · 소제목 5(관점 하나 한계 / head 쪼개기 / 역할 분화 / 표기 차이 / 실무) · 한 줄 정리 2 · 비유 0.
- **§5 residual·layer-norm(8→17블록)**: 훅 O · 소제목 5(폭발·소실 문제 / 두 장치 / residual 지름길 / layer norm 다림질 / 실무 pre·post-LN) · 한 줄 정리 2 · 비유 2(**의도적 예외**: '다림질'=layer norm, '지름길'=residual — 서로 다른 두 개념에 각각 1:1 grounded된 별개 은유이며, '지름길'은 gradient 흐름 설명이 핵심인 preserved 산문 T3에 있어 훼손하지 않고 유지. 도입 '눈덩이' 은유는 제거해 층당 은유 남발 방지).
- **§6 ai-link(6→11블록, 종합)**: 훅 O · 소제목 4(다섯 절 종합·남은 질문 / LLM·ViT / 추천·그래프 / 하나의 블록) · 한 줄 정리 **0**(종합 섹션 남발 금지 원칙 — 결론 산문 T5와 중복 회피). 비유 0~1(경량).

자체 검증(python3): 자산 지문 6/6 일치, 훅 6/6, 소제목 4~5(범위 내), 콜아웃 2(§6만 0), 산문 블록 `###`/`>` 혼입 0건, top-level(id·title·citations·katex) 불변 확인.
