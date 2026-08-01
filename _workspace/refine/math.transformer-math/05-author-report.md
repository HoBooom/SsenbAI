# 8.5 저자 보고 — Transformer block flow

## 결과

- staging: `sections/05-transformer-block-flow.json`
- visual 3개: `transformer-block-pipeline-states`(4상태), `ffn-tokenwise-states`(3상태), `transformer-family-compare-states`(3상태)
- candidate index: `05-viz-index-items.json`
- source: 같은 id Python 3개 + 공용 `transformer_block_v3_common.py`
- legacy `transformer-block-pipeline-states.py`는 `.v2-frames.py.bak`으로 보존했고 기존 frames도 삭제하지 않았습니다.
- 공유 concept/index/frontend/notes/QA/다른 절은 수정하지 않았습니다.

18 flow blocks, visual 3, code 1, collapse 0입니다. 주 흐름 4,364자로 `4,364/600+3+2.5=12.77분`; 보조 해설 포함 4,891자로 13.65분입니다.

## 핵심 정합

- 대표 pre-LN decoder 경로를 `x→LN→causal MHA→+x=r→LN→FFN→+r=y`로 고정했습니다. 첫 residual 기준은 $x$, 둘째는 $r$입니다.
- 블록 입출력 `(B,S,D)`와 attention 내부 heads/score shape, FFN 내부 `(B,S,d_ff)`를 분리했습니다.
- attention=token 사이 혼합, FFN=각 token 행에 같은 MLP를 독립 적용이라는 역할 분담을 본문·visual·code에서 일치시켰습니다.
- encoder-only=양방향 self, decoder-only=causal self, encoder-decoder=encoder self+decoder causal self+cross-attention으로 구분하고 대표 출력 목표를 표시했습니다. BERT/GPT를 유일한 정의로 쓰지 않았습니다.
- 8.4 pre-LN handoff를 받아 8.6 도메인별 token 대응으로 넘깁니다.

## 검증

- backend `validate_concept`: `[]`
- NumPy code 실제 출력과 `static_output`: `exact=True`
- Desktop viz venv `mathcheck`: 3/3 PASS
- 동일 viewBox: pipeline `0 0 920 430` 4상태, FFN `0 0 920 430` 3상태, family `0 0 920 430` 3상태
- 외부 요청·CDN·`allow-same-origin`·난수·연속 조작 0건

## 결함 10유형 자가 점검

1. pipeline의 두 residual 기준과 code 변수를 대조했습니다.
2. 버튼/본문 상태 문단 수·순서 4/3/3 일치입니다.
3. `(B,S,D)`, `D→d_ff→D`, cross-attention 문자열이 화면에 있습니다.
4. 결론 변수인 residual 기준, token 행 분리, attention 연결이 화면에 있습니다.
5. SVG는 `width:100%;height:auto`와 단일 viewBox입니다.
6. 파랑=활성 경로, 주황=causal/decoder, 회색=비활성 보조로 일관됩니다.
7. 특정 모델·현대 구조 전체에 대한 보편 단정을 피했습니다.
8. pre-LN 연산 순서와 두 식으로 순서 근거를 제시했습니다.
9. pipeline/FFN/family visual의 판단 목표가 겹치지 않습니다.
10. staging·HTML·source·candidate index를 재독해 schema/code/mathcheck를 실행했습니다.

자가신고: code의 `causal_context`는 실제 MHA 수치 재현이 아니라 현재·과거 token만 섞는 결정론적 shape 대역이며, explanation에 명시했습니다.

## 검수 FAIL 반영

- 원인: family visual의 `box(label, cls, sub)` 호출에서 `cls`와 `sub` 위치 인자가 뒤바뀌어 보조 문구가 `<rect class>`로 들어갔습니다.
- 수정: family visual의 모든 box 호출을 `cls=`·`sub=` 명시 키워드로 바꾸고 HTML을 재생성했습니다.
- 회귀 확인: `Q=decoder · K,V=encoder`, `미래 mask`, `현재·과거`, `분류·검색`, `번역·요약`이 각각 실제 `<text>`로 1회 존재합니다. rect class는 정의된 `box`·`soft`·`orange`만 남았습니다. 재생성 후 mathcheck 1/1 PASS입니다.
