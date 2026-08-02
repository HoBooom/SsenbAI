# 8.1 strict render 저자 보고서 r2

작성일: 2026-08-02
대상 section: `attention-from-rnn-to-transformer`
대상 visual: `vector-similarity-3d-states`

## 수정 파일과 결과

- `_workspace/refine/math-transformer-math/sections/01-attention-from-rnn-to-transformer.json`
  - 해당 visual의 caption과 `body_md`만 변경했습니다.
  - 상태 해설을 `[① 의미 공간] → [② 모든 key와 내적] → [③ 가까운 관계 선택]`으로 자산 버튼과 1:1 일치시켰습니다.
- `_workspace/content/math/transformer-math/visualizations/src/vector-similarity-3d-states.py`
- `_workspace/content/math/transformer-math/visualizations/vector-similarity-3d-states.html`
  - 기존 q·k 화살표 2개를 query `it`과 key `cat/ate/fish/then/slept`가 함께 놓인 교육용 3차원 의미 공간으로 교체했습니다.
  - query 벡터, key 점·벡터, 후보별 `q·k` 점수, 1~5위 순위, 1위 `cat` 관계 강조를 실제 그림 안에 넣었습니다.
  - `WebGL이 꺼진 환경에서도…` 등 제작·환경 문구를 학습 화면에서 제거했습니다.
  - “3차원 단위 벡터는 교육용 축소이며 실제 Q/K는 문맥에 맞게 학습된 고차원 표현”이라는 경계를 화면과 staging 해설에 유지했습니다.
  - 360px 1차 캡처에서 발견한 보조 축 라벨↔`ate/slept` 겹침을 제거하고, 점수 한 줄 고정과 상태 설명 `min-height`로 최종 보정했습니다.

## 360/772/1200px × 3상태 실제 렌더

Chrome에서 source/artifact 자체를 로컬 HTTP로 열고 세 상태를 모두 클릭했습니다. `③ 가까운 관계 선택 → ① 의미 공간` 임의 복귀도 각 폭에서 성공했습니다.

| viewport | 상태 | body `client/scroll width` | body 높이 | plot | 최소 실제 SVG 라벨 높이 | 라벨 겹침 | SVG text 잘림 | 가로 overflow | 시스템 문구 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 360 | ① 의미 공간 | `360/360` | 683px | `324×224.9px` | 11px | 0 | 0 | 0 | 0 |
| 360 | ② 모든 key와 내적 | `360/360` | 683px | `324×224.9px` | 11px | 0 | 0 | 0 | 0 |
| 360 | ③ 가까운 관계 선택 | `360/360` | 683px | `324×224.9px` | 10px | 0 | 0 | 0 | 0 |
| 772 | ① 의미 공간 | `772/772` | 553px | `522×362px` | 18px | 0 | 0 | 0 | 0 |
| 772 | ② 모든 key와 내적 | `772/772` | 553px | `522×362px` | 18px | 0 | 0 | 0 | 0 |
| 772 | ③ 가까운 관계 선택 | `772/772` | 553px | `522×362px` | 15px | 0 | 0 | 0 | 0 |
| 1200 | ① 의미 공간 | `1200/1200` | 615px | `640×443.7px` | 22px | 0 | 0 | 0 | 0 |
| 1200 | ② 모든 key와 내적 | `1200/1200` | 615px | `640×443.7px` | 22px | 0 | 0 | 0 | 0 |
| 1200 | ③ 가까운 관계 선택 | `1200/1200` | 615px | `640×443.7px` | 19px | 0 | 0 | 0 | 0 |

추가 실측·육안 결과:

- 360px에서도 여섯 단어, query/key 선, 다섯 점수, 1~5위 순위가 판독됩니다. 점수 text 높이는 전 상태 14px이며 줄바꿈이 없습니다.
- stage 크기는 360px에서 `340×496.9px`, 772px에서 `744×384px`, 1200px에서 `1172×465.7px`입니다.
- stage의 실제 내용 아래 잔여는 전 폭·전 상태 1px로 border 값뿐입니다. SVG에 고정 `min-height`나 큰 빈 캔버스를 예약하지 않았습니다.
- body/stage/plot 높이는 같은 폭의 세 상태에서 동일하므로 상태 전환 높이 점프가 없습니다.
- ② 전에는 점수 대신 `—`, ③ 전에는 순위·coral winner 강조가 보이지 않아 다음 상태 답의 선노출이 없습니다.
- 최종 캡처에서 `q(it)`과 `cat`의 가까운 방향, 모든 후보 비교, 1위 강조가 한 장면 안에서 읽힙니다.

### iframe 높이와 내부 스크롤

동일 origin 임시 wrapper에서 iframe outer 크기와 내부 body/document 크기를 분리 계측했습니다.

| outer width | Chrome 실제 inner viewport | 세 상태 iframe 높이 | 세 상태 inner body/doc 높이 | outer-inner 차 | 내부 세로 스크롤 | 내부/바깥 가로 overflow |
|---:|---:|---:|---:|---:|---:|---:|
| 360px | 345px | `672/672/672px` | `672/672/672px` | 0px | 0 | 0/0 |
| 772px | 757px | `542/542/542px` | `542/542/542px` | 0px | 0 | 0/0 |
| 1200px | 1200px | `615/615/615px` | `615/615/615px` | 0px | 0 | 0/0 |

좁은 두 폭에서는 Chrome iframe scrollbar gutter가 15px를 예약한 더 엄격한 inner 폭에서도 `clientWidth == scrollWidth`, `clientHeight == scrollHeight`였습니다.

### console

- 자산 origin의 console error: 0.
- 관찰된 warning은 모두 `chrome-extension://.../contentscript.js`의 `ObjectMultiplex`/`MaxListeners` 메시지로, 자산 코드와 무관합니다.

## 수학·결정론·스키마

- 고정 fixture: `q(it)=[4,3,2]`, `cat=[5,3,2]`, `ate=[-1,4,3]`, `fish=[1,5,2]`, `then=[-4,3,1]`, `slept=[3,3,4]`; 화면에서는 방향 비교를 위해 단위화합니다.
- 표시 순위: `cat 0.994 > slept 0.924 > fish 0.780 > ate 0.510 > then -0.182`.
- `viz-math`에 다섯 내적을 각각 claim으로 선언했고 JS 계산과 정의에서 재유도한 SymPy 식을 교차검증했습니다.
- `tools/viz/.venv/bin/python tools/viz/mathcheck.py ...` 결과: `1/1 통과`, exit 0.
- 생성기를 연속 두 번 실행한 HTML은 byte-identical(`cmp` exit 0)입니다.
- 최종 SHA-256:
  - source: `307f76b3d0b494a95740039ff0ddb29dc61b4b4d1bc13b44595a3e7ac9567c94`
  - HTML: `7e045f4f872d63fe57e61285b2a4896d10ff7a72817509676f5b905650a624c4`
  - staging section: `3d0737ce477c2bdd46bf960ca67b7a5e6305d4ed541f9e941597a981f13d9665`
- canonical concept에 staging section을 메모리에서만 합친 `validate_concept()` 결과: violation 0.

## 보호 불변식

- strict-render baseline 대비 staging JSON 변경은 `body.flow[10].caption`과 `body.flow[10].body_md`뿐입니다. 두 필드를 제외한 정규화 diff는 0입니다.
- section id/title을 유지했습니다.
- flow 34블록과 visual 순서 6개를 유지했습니다: `rnn-bottleneck-states → vector-similarity-3d-states → token-attention-weight-states → qkv-matrix-pipeline-states → attention-matrix-steps → positional-encoding-frequency-states`.
- 따라서 RNN 병목→attention 필요성→token attention→QKV→scaled attention→positional encoding의 인과 순서와 기존 수치·코드 계약을 건드리지 않았습니다.
- canonical `concept.json`, `visualizations/index.json`, frontend mirror, `notes.md`는 수정하지 않았습니다.

## 자가신고 약점

1. 3차원 화면은 자유 회전형 탐색기가 아니라 고정 등각 투영입니다. 여러 단어의 방향·내적·순위를 비교하는 이산 학습 목표와 math 트랙의 연속 조작 금지에는 맞지만, 다른 카메라 각도에서 가림을 탐색할 수는 없습니다.
2. 방향 비교를 선명하게 하려고 벡터를 단위화했으므로 이 fixture의 dot product는 cosine과 같습니다. 실제 attention의 Q/K는 일반적으로 정규화되지 않아 크기도 raw dot-product에 반영됩니다. 이 경계는 화면의 교육용 축소 문구와 뒤의 기존 내적/코사인 collapse에서 설명합니다.
3. frontend mirror 수정 금지 지시 때문에 정식 Next.js `VisualizationFrame`은 이번 저자 단계에서 검증하지 않았습니다. source/artifact 직접 캡처와 same-origin iframe 자동 높이 모사까지 확인했으며, 전체 sync 후 독립 검수자가 정식 앱에서 최종 확인해야 합니다.
