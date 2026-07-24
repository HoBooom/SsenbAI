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

## 2026-07-18 §1~§6 개선본 이관 (ssenbai_학습자료 08_트랜스포머_수학)

개선 md(8.1~8.6) → `body.flow` 전면 재저작(conversion-spec 준수). 섹션 id·citations·katex 유지, title은 md `#` 제목에서 절 번호 제거. 시각자료 설계 메모 19개 → frames 15개 신규 렌더 + 4개 기존 재사용.

### 섹션별 콘텐츠 축 (①~⑤)

- **§1 embedding-and-positional-encoding(32블록)**: ①룩업·주소 개념(도입~시각1) ②훅+LLM 위치 방식(마지막 소제목) ③수학 삼각함수 vs 코드 룩업/캐싱("실제 LLM..." 앞 소제목 및 code 해설) ④PE 코드 1개(실행 검증) ⑤sinusoidal/학습형/RoPE 실무 비교. 비유 1(시계 초·분·시침 — 1:1 대응+수학 착지 md 원문 유지).
- **§2 qkv(35블록)**: ①세 역할 분리(도입) ②훅+모든 attention 모델의 투영 ③수학 세 곱 vs 코드 fused qkv_proj(소제목+viz) ④XW_Q 코드 1개 ⑤가중치 공유·파라미터 효율. 비유 1(검색어=Q/색인 태그=K/문서 내용=V — md 원문).
- **§3 scaled-dot-product-attention(36블록)**: ①3단계 계산(도입+viz) ②훅+causal masking(GPT/BERT) ③수식↔코드 세 줄 대응(explanation_md에서 처리 — md에 별도 표기 차이 소제목 없음) ④attention 전 과정 코드 1개 ⑤√d 스케일링 실무 근거·masking. 비유 0.
- **§4 multi-head-attention(36블록)**: ①head=관점(도입+roles viz) ②훅+head 분화 관찰 ③Concat 표기 vs reshape 병렬(전용 소제목+viz) ④reshape 코드 1개 ⑤d_head=64 관행·head pruning. 비유 0.
- **§5 residual-and-layer-norm(35블록)**: ①폭발·소실 문제(도입+stability viz) ②훅+96층 GPT ③공식 한 덩어리 vs 코드 한 줄(x + attn(x)·LayerNorm 모듈 — LN 소제목 내 서술) ④layer norm 코드 1개 ⑤pre-LN/post-LN 관행. 비유: residual '지름길'·layer norm '다림질'(기법별 각 1개 — §2b 예외 조항).
- **§6 ai-link-llm-vit-recsys-graph(38블록, 종합)**: ①다섯 절 종합(파이프라인 viz) ②전 절이 AI 연결(LLM·ViT·추천·그래프 4개 소제목+viz 4개) ③~④코드 0개 — 종합·서사 섹션으로 억지 코드화 금지 원칙 적용(md에도 코드 없음) ⑤토큰화 설계·n² 계산량 실무 판단. 한 줄 정리 1(남발 금지).

### viz 설계 기록 (난점 → 표현 → 상태)

신규 15종(모두 matplotlib+vizstyle, 다중 상태는 고정 캔버스 1280×720·동일 limits·bbox_inches 미사용, 단일 상태 qkv-matmul-grid도 16:9 고정 캔버스로 통일):

- `embedding-lookup-states`(3): 난점 "토큰 번호를 계산값으로 오해" → 숫자 격자+화살표 룩업 → 토큰→id / id→행 / 행렬 쌓기(pos0=pos2 동일 행 강조).
- `position-added-input-states`(2): 난점 "같은 토큰이 왜 다른 입력이 되나" → 벡터 덧셈 격자 → 동일 embedding / +PE(0)·PE(2) 덧셈(코드 실측 PE 값 결속).
- `qkv-matmul-grid`(1, 정적): 난점 "손계산과 행렬곱 구조 연결" → 숫자 격자 3줄(같은 X 강조) — md 지정 '정적'이라 버튼 없음.
- `fused-qkv-states`(2): 난점 "수학 세 줄 vs 코드 한 층" → 데이터 흐름 박스 도식 → separate/fused+split.
- `attention-three-steps-states`(3): 난점 "공식 한 줄=세 단계" → 숫자 격자 파이프라인 → scores/softmax/weighted-sum(§3 코드와 동일 수치 0.707/0.401/6.017).
- `causal-mask-states`(3): 난점 "마스크가 끼는 위치" → 4×4 격자 → 원점수/-∞ 덮기/softmax 후 0(마스크 후 softmax는 numpy 실계산).
- `multi-head-roles-states`(3): 난점 "multi-head=복제라는 오해" → 6토큰 히트맵(행합 1 실계산) → head A 인접/head B it→cat 0.83/head C ate→fish 0.85·slept→it 0.76. ※ 기존 `multi-head-pattern-states`(2상태)는 md 메모(3 head)와 상태 수 불일치로 재사용하지 않고 신규 제작 — 기존 엔트리는 index.json에 보존(미참조 시 미노출).
- `head-split-concat-states`(4): 난점 "reshape/concat 추상어" → §4 코드 X=arange(12) 그대로 숫자 블록 → 입력/쪼개기/head별 attention(모양 보존)/concat 복원.
- `head-loop-vs-parallel-states`(2): 난점 "수식 나열=반복문?" → 도식 대비 → head 나열+Concat / 4D 텐서 병렬 matmul.
- `residual-path-states`(3): 난점 "순전파 보존과 역전파 지름길이 같은 구조" → 회로 도식(본문 손계산 [2,1]+[0.3,-0.2] 결속) → plain/residual/gradient(∂y/∂x=1 강조).
- `layer-norm-steps-states`(3): 난점 "무엇 기준으로 정규화?" → 성분 막대(3상태 동일 눈금) → raw [2,4,6]/centered [-2,0,2]/normalized [-1.225,0,1.225](코드 실측과 동일).
- `transformer-block-pipeline-states`(4): 난점 "다섯 절의 연결" → 강조 이동식 파이프라인 도식 → embed/qkv/attention/stack(+repeat×N).
- `llm-causal-attention-states`(3): 난점 "순서·마스크·참조의 결합" → 토큰 행+causal 히트맵(실계산, it→cat 0.82) → tokens/mask/pronoun.
- `vit-patch-states`(4): 난점 "이미지의 토큰화" → 추상 이미지(해+반사) 4×4 패치 → patches/tokens/position/attention(패치 15→해 패치 0.16씩).
- `recsys-sequence-states`(3): 난점 "토큰=아이템, 위치=행동 순서" → 아이템 상자+가중치 행(합 1 설계값) → history/as-tokens/attention(sf-2 0.30·sf-3 0.42).

재사용 4종(실제 프레임 Read 검수 후 md 메모와 상태·내용 일치 확인): `positional-encoding-frequency-states`(8.1-m3), `qkv-projection-states`(8.2-m1), `attention-scaling-states`(8.3-m2), `residual-stability-states`(8.5-m1). visual body_md는 신규 flow에 맞게 재작성(라벨 인용 유지).

전 프레임(신규 43장) Read 자가 검수 — 한글 유입 0, 라벨-본문 수치 결속 확인, 라벨 겹침 4건(attention-three-steps 라벨/ residual gradient 라벨/ layer-norm 참조 라벨/ concat 라벨) 발견 후 수정 재렌더.

### code static_output 재검증

5개 code 블록 전부 `tools/viz/.venv/bin/python` 실행 출력과 문자 단위 일치(PASS): §1 pe() / §2 XW_Q·K·V / §3 attention 3단계 / §4 reshape / §5 layer norm. §6 코드 0개(종합 섹션). 난수·파일IO 없음(전부 결정론).

### md 원문과 달리한 점

1. §1 본문 예시 차원 3→4(어휘 5·"5행 3열"→"5행 4열"): 시각자료·코드의 PE(d=4) 실측값과 수치 결속을 위해 — 본문·프레임·코드가 같은 4차원 예시를 공유.
2. 절 번호 참조 변환: md의 "8.1절/8.3절/8장" → 레슨 문맥의 "§1/§3/이 챕터"(내용 무손실).
3. 대표 공식을 formula 블록으로 이관(각 절 1개, §5만 residual+LN 2개) — 해당 display 수식은 text에서 제거, 나머지 display 수식(softmax·head_r·μσ²·γβ·pre/post-LN 등)은 text 유지.
4. §3 code 뒤 md 단문("이 예시에서 출력은...")은 별도 블록 대신 explanation_md에 흡수.
5. §6 LLM viz 문장: md 예문(영희/민수 — 프레임 한글 금지) 대신 §4와 동일한 "cat ate fish then it slept"로 챕터 내 결속.
6. 8.4-m1 메모의 "동사와 목적어" head를 예문 구성상 "동사→논항(ate→fish, slept→it)"으로 구체화.
7. 시각자료 수치(attention weight 등)는 설계 점수의 softmax 실계산으로 확정 — md 메모의 정성 서술("진한 칸")을 구체 수치로 렌더.

citations: 기존 값 유지 — §1의 `Su2021-roformer`(RoPE)·`Devlin2019-bert`(학습형 위치 임베딩)는 개선본 내용과도 정합. §2~§4의 `Vaswani2017-attention-is-all-you-need` 키는 §1·§5·§6의 `Vaswani2017-attention`과 표기가 다르지만(내부 키 비일관) 스펙 §1 보존 규칙에 따라 유지 — 리더 일괄 정리 판단 필요.

## 2026-07-19 "스스로 확인하기" 섹션 폐지

사용자 결정. 개선본 이관 때 md에서 따라온 `### 스스로 확인하기`(자가 점검 질문 목록)를 전 섹션에서 제거했다. 소제목 블록 + 질문 목록 블록 + 앞선 구분선을 함께 지워 구분선 중복 없이 [본문 → 흔한 오해 → 마무리] 리듬을 유지한다. 개념 본문은 읽기 흐름 중심으로 두고, 확인 문항은 별도 assessment(문항 뱅크) 소관으로 분리한다는 방침.
