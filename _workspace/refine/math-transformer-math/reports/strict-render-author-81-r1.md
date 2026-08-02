# 8.1 엄격 렌더 개선 — 저자 보고서 r1

작성일: 2026-08-02
대상: `attention-from-rnn-to-transformer`의 `vector-similarity-3d-states`

## 결과

기존의 query·key 화살표 두 개와 `같은 방향/직각/반대 방향` 비교를, query `it`과 다섯 key 단어 `cat/ate/fish/then/slept`가 함께 놓인 교육용 3차원 의미 공간으로 교체했습니다.

- `① 의미 공간`: 파란 `q(it)` 벡터와 주황 key 점·벡터를 함께 보여 줍니다.
- `② 모든 key와 내적`: 후보별 `q·k`를 같은 화면의 점수표에 표시합니다.
- `③ 가까운 관계 선택`: 점수 순위를 표시하고 1위 `cat` 방향·점·행을 coral로 강조합니다.
- 화면과 staging 해설 모두 “3차원 단위 벡터는 교육용 축소”이며 실제 Q/K는 문맥에 맞게 학습된 고차원 표현이라는 경계를 명시합니다.
- 학습 화면의 제작·환경 문구 `WebGL이 꺼진 환경에서도…`를 제거했습니다. 렌더된 `body.innerText`에서도 `WebGL|fallback|꺼진 환경` 검색 결과는 0입니다.
- 360px에서 발견한 보조 축 라벨↔단어 겹침을 제거했고, 점수는 한 줄로 고정했습니다. 상태별 설명 높이는 52px로 맞춰 모바일 높이 점프를 없앴습니다.

## 보호 항목

- baseline 대비 staging JSON의 실질 변경은 `body.flow[10]` visual의 `caption`과 `body_md`뿐입니다. 해당 두 필드를 제거한 정규화 diff는 0입니다.
- section `id`는 `attention-from-rnn-to-transformer`, title은 `어텐션의 탄생 — RNN 병목에서 Q·K·V와 위치 정보까지`로 유지했습니다.
- flow 34블록과 visual 순서 6개를 유지했습니다: `rnn-bottleneck-states → vector-similarity-3d-states → token-attention-weight-states → qkv-matrix-pipeline-states → attention-matrix-steps → positional-encoding-frequency-states`.
- 따라서 RNN 병목→attention 필요성→token weight→QKV→scaled attention→positional encoding의 기존 인과와 뒤 블록의 수치·코드 계약은 변경하지 않았습니다.
- canonical `concept.json`, `visualizations/index.json`, frontend mirror, `notes.md`는 수정하지 않았습니다.

## 실제 렌더 검증

Chrome에서 source/artifact 자체를 로컬 HTTP로 열어 3개 상태를 모두 클릭하고, `③ → ①` 임의 복귀까지 확인했습니다. 아래 치수는 최종 산출물의 브라우저 실측값입니다.

| viewport | asset body `client/scroll width` | 상태별 body 높이 | stage | plot | 실제 라벨 높이 | 겹침/잘림/가로 overflow | stage 아래 공백 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 360px | `360/360` | `683/683/683px` | `340×496.9px` | `324×224.9px` | 최소 `10px` | `0/0/0` | `1px`(border) |
| 772px | `772/772` | `553/553/553px` | `744×384px` | `522×362px` | 최소 `15px` | `0/0/0` | `1px`(border) |
| 1200px | `1200/1200` | `615/615/615px` | `1172×465.7px` | `640×443.7px` | 최소 `19px` | `0/0/0` | `1px`(border) |

육안 판독 결과:

- 360px에서도 여섯 단어 라벨, query/key 선, 다섯 `q·k` 값, 1~5위 순위가 읽힙니다.
- 모든 폭에서 `q(it)`과 `cat`이 가까운 방향이라는 공간 관계와 1위 강조가 동시에 보입니다.
- 단어 라벨 pair overlap 0, 표시 중인 SVG text의 viewBox 이탈 0, 점수 줄바꿈 0입니다.
- 상태 전환 전후 stage/plot/body 높이가 동일하고, 다음 상태의 순위·강조는 앞 상태에서 보이지 않습니다.
- 772/1200px에서는 compact 점수판이 내용 높이만 차지하고, SVG 자체에는 큰 빈 캔버스를 굽지 않았습니다.

동일 origin의 임시 iframe wrapper로 outer iframe과 내부 문서도 별도 계측했습니다.

| outer width | 실제 inner viewport | iframe outer height | inner body/doc height | 높이 차 | 내부 스크롤 | 바깥 overflow |
|---:|---:|---:|---:|---:|---:|---:|
| 360px | 345px | 672px | 672px | 0px | 0 | 0 |
| 772px | 757px | 542px | 542px | 0px | 0 | 0 |
| 1200px | 1200px | 615px | 615px | 0px | 0 | 0 |

Chrome iframe scrollbar gutter가 좁은 두 폭에서 inner viewport 15px를 예약한 더 엄격한 조건에서도 `body/doc clientWidth == scrollWidth`, `clientHeight == scrollHeight`였습니다. 3개 상태 모두 같은 outer height를 유지했습니다. 자산 origin의 console error는 0이며, Chrome 확장 프로그램 origin의 `ObjectMultiplex/MaxListeners` warning만 있어 자산 결함에서는 제외했습니다.

## 수학·결정론·스키마 검증

- 고정 fixture: `q(it)=[4,3,2]`, keys `cat=[5,3,2]`, `ate=[-1,4,3]`, `fish=[1,5,2]`, `then=[-4,3,1]`, `slept=[3,3,4]`; 화면에서는 방향을 비교하도록 단위화합니다.
- 화면 점수: `cat 0.994 > slept 0.924 > fish 0.780 > ate 0.510 > then -0.182`.
- `viz-math`에 후보 5개의 독립 내적 claim을 선언했고, JS 계산과 SymPy의 정의 기반 재유도가 일치했습니다.
- `tools/viz/.venv/bin/python tools/viz/mathcheck.py ...` → `1/1 통과`.
- 생성기를 연속 두 번 실행한 HTML이 byte-identical(`cmp` exit 0)입니다.
- 최종 SHA-256: source `307f76b3d0b494a95740039ff0ddb29dc61b4b4d1bc13b44595a3e7ac9567c94`, HTML `7e045f4f872d63fe57e61285b2a4896d10ff7a72817509676f5b905650a624c4`, staging `3d0737ce477c2bdd46bf960ca67b7a5e6305d4ed541f9e941597a981f13d9665`.
- canonical concept에 staging section을 메모리에서만 합친 `validate_concept()` 결과는 violation 0입니다.

## 자가신고 약점

1. 이 그림은 자유 회전 가능한 3D 데이터 탐색기가 아니라 고정 등각 투영입니다. 여러 단어의 방향·내적·순위라는 이산 학습 목표와 수학 트랙의 연속 조작 금지에 맞춘 선택이지만, 투영 각도를 바꿔 가며 가림을 탐색할 수는 없습니다.
2. 방향 비교를 분명히 하려고 모든 벡터를 단위화했으므로 화면의 `q·k`는 이 fixture에서 cosine과 같습니다. 실제 attention의 Q/K는 일반적으로 정규화되지 않아 벡터 크기도 raw dot-product에 반영된다는 경계를 본문 뒤의 기존 내적/코사인 collapse와 화면 축소 문구에 유지했습니다.
3. 사용자 지시대로 frontend mirror를 수정하지 않았으므로 정식 Next.js `VisualizationFrame` 렌더는 이번 저자 단계에서 확인하지 않았습니다. source/artifact 직접 캡처와 same-origin iframe 자동 높이 모사까지만 검증했으며, 전체 sync 뒤 독립 검수자가 정식 앱에서 최종 확인해야 합니다.
