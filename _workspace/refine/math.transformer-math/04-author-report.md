# 8.4 저자 보고 — residual과 layer norm

## 산출물·분량

- staging: `sections/04-residual-and-layer-norm.json`
- candidate index: `04-viz-index-items.json`
- DESIGN v3.1 HTML: `residual-path-states.html`, `layer-norm-steps-states.html`, `residual-stability-states.html`
- 재현 source: 같은 id의 Python 3개 + Route A 공용 `residual_norm_v3_common.py`
- 기존 frames source 3개는 같은 id의 `.v2-frames.py.bak`으로 보존했습니다. frames 파일도 삭제하지 않았습니다.
- 공유 concept/index/frontend/notes/QA/다른 절은 수정하지 않았습니다.

flow는 22블록, visual 3, code 1, collapse 0입니다. 주 흐름 `body_md+explanation_md`는 4,849자이고 `4,849/600+3+2.5=13.58분`입니다. caption·formula 보조 해설까지 포함하면 5,530자, 14.72분입니다.

## 개선 핵심

- residual 단독 인과는 $y=x+F(x)$와 $\partial y/\partial x=I+\partial F/\partial x$의 직접항으로 설명했습니다. “손실 없이”, “완전히 막는다”는 보장을 명시적으로 부정했습니다.
- layer norm 축을 한 토큰의 feature 차원으로 고정하고 batch·sequence 평균과 구분했습니다.
- 완전식에 $\epsilon$과 학습 가능한 $\gamma_i,\beta_i$를 포함했습니다. `[2,4,6]` 손계산은 $\epsilon=0$인 설명용 중간 계산임을 본문·asset에 밝혔습니다.
- 안정성 asset·본문·code를 모두 `residual 없음` 대 `residual + layer norm` **결합 비교**로 명명했습니다. residual 단독 증거로 읽지 못하게 제한 문장을 넣었습니다.
- pre-LN $y=x+F(LN(x))$와 post-LN $y=LN(x+F(x))$를 나란히 제시하고, 원조 Transformer와 현대 변형 경향을 보편화 없이 설명했습니다.
- 8.3의 causal attention에서 출발해 8.5의 pre-LN decoder 블록 조립으로 연결했습니다.

## 시각자료 설계

1. `residual-path-states` — Route A, 3상태: residual 없음 → 순전파 skip → 역전파 gradient. 학습자는 직접 경로가 순전파와 역전파에 각각 무엇을 더하는지 판단합니다.
2. `layer-norm-steps-states` — Route A 숫자 tile, 3상태: `[2,4,6]` → `[-2,0,2]` → `[-1.225,0,1.225]`. 학습자는 계산 축이 한 토큰의 feature임을 판단합니다.
3. `residual-stability-states` — Route C `mplsvg`, 2상태: residual 없음 → residual + layer norm. 같은 seed·축·40층 fixture에서 결합 결과임을 판단합니다.

각 visual의 `body_md`는 버튼 라벨 그대로 상태별 독립 문단을 가집니다. Route A는 동일 `viewBox=0 0 920 430`, Route C 두 상태는 동일 `viewBox=0 0 462.036459 274.369717`입니다.

## 검증

- backend `validate_concept`: staging 절을 메모리상 8.4에 교체해 위반 `[]`.
- code 실제 출력과 `static_output`: `exact=True`.
- worktree 및 Desktop viz venv `mathcheck`: 모두 3/3 PASS.
- Route A 재생성 전후 SHA-256 동일. Route C는 Desktop viz venv의 matplotlib+`mplsvg`로 생성했습니다. worktree viz venv에는 matplotlib이 없어 그 환경에서의 Route C 재생성은 주장하지 않습니다.
- 상태 수: 3/3/2, 외부 요청·CDN·`allow-same-origin`·`Math.random`·`Date.now` 0건. Route C의 `xmlns` URI는 SVG namespace 선언이며 네트워크 요청이 아닙니다.

## 결함 10유형 자가 점검

1. 그림 주장: residual 수치 `[2.3,0.8]`, LN 평균·분산·정규화 값, stability 40층 범위를 source와 대조했습니다.
2. 목록 정합: 버튼·본문 상태 문단이 3/3/2로 같은 라벨·순서입니다.
3. 화면 문자열: $I$ 직접항, feature 축, 결합 조건이 asset에 실제 표시됩니다.
4. 결론 변수: residual 경로, LN 계산 축, stability의 두 조건·공통 축이 화면에 있습니다.
5. 좁은 폭: SVG `width:100%;height:auto`, 고정 viewBox, max height 520/520/600입니다.
6. 색: 파랑=순전파/값, 주황=gradient·기준, 회색=보조 경로로 일관됩니다.
7. 무출처 단정: 특정 층수·모델 보편화와 완전 안정성 단정을 제거했습니다.
8. 순서: LN 세 단계와 pre/post 연산 순서는 식으로 근거를 제시했습니다.
9. 자산 상호작용: path는 residual 단독 구조, LN은 단독 계산, stability는 결합 비교로 역할을 분리했습니다.
10. 실제 반영: staging·HTML·source·candidate index를 다시 읽고 schema/code/mathcheck를 실행했습니다.

자가신고: stability fixture는 $\gamma=1,\beta=0,\epsilon=0$인 설명용 선형 stack입니다. 이는 본문에 공개했으며 실제 Transformer의 일반 보장으로 사용하지 않았습니다.
