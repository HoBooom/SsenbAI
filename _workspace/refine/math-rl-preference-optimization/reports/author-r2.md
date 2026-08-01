# 챕터 10 개선 저자 보고 — Round 2

## 결과

독립 검수에서 남은 §10.6 상태 전환 높이 점프 2건을 해소했습니다. 360px 실제 Chromium에서 두 자산 모두 상태별 body·stage 높이 차이가 0px이며, 가로 overflow도 없습니다. Round 1에서 PASS한 본문·fixture·상태 ID·앵커·나머지 12개 HTML은 변경하지 않았습니다.

## 반려 원인과 수정

| 자산 | Round 1 실측 | 원인 | Round 2 수정 |
|---|---|---|---|
| `game-ai-policy-value-states` | body `392.640625 / 392.640625 / 349.828125px`, stage `221.21875 / 221.21875 / 178.40625px` | `learn` 패널의 자연 높이가 정책망·가치망 패널보다 짧음 | 활성 패널에 `min-height: 200px` 적용 |
| `llm-alignment-loop-states` | body `262.5625 / 304.578125 / 278.078125 / 278.078125px`, stage `90.703125 / 132.71875 / 106.21875 / 106.21875px` | 네 상태의 자연 높이가 서로 다름 | 활성 패널에 `min-height: 112px` 적용 |

생성기 `direct()`에 선택적 `panel_min_height` 인자를 추가하고 위 두 호출에서만 사용했습니다. 고정 `height`가 아니라 `min-height`이므로 더 좁은 화면이나 글꼴 차이로 내용이 길어지면 패널이 늘어날 수 있고, 내용 잘림을 만들지 않습니다.

## 실제 diff와 보호 범위

- 변경: `visualizations/src/build_v3.py`, 생성 결과인 위 두 HTML.
- 바이트 동일: 나머지 HTML 12개, `visualizations/index.json`, staging 섹션 JSON 6개.
- 상태 ID·순서 유지:
  - 게임 AI: `policy → value → learn`
  - LLM 정렬: `state → action → reward → update`
- Round 1에서 통과한 §10.2 fixture, §10.4 PPO 계산 흐름, §10.5 reward model/RLHF/DPO 경계, §10.6 AlphaGo류/MCTS와 LLM 경계는 그대로입니다.
- canonical `concept.json`, notebook, frontend mirror는 수정하지 않았습니다.

## 360px 실제 브라우저 실측

측정 조건은 Google Chrome headless, viewport `360×200`이며 각 버튼을 실제 클릭한 뒤 `document.body.getBoundingClientRect()`, `.stage`, 활성 `.panel`, scroll/client width를 읽었습니다.

### 게임 AI

| 상태 | body 높이 | stage 높이 | panel 높이 | body 폭 `scroll/client` | stage 폭 `scroll/client` |
|---|---:|---:|---:|---:|---:|
| `policy` | 407.421875 | 236 | 200 | 360/360 | 338/338 |
| `value` | 407.421875 | 236 | 200 | 360/360 | 338/338 |
| `learn` | 407.421875 | 236 | 200 | 360/360 | 338/338 |

상태 간 body·stage 높이 범위는 각각 `0px`, 가로 overflow는 `0px`입니다.

### LLM 정렬

| 상태 | body 높이 | stage 높이 | panel 높이 | body 폭 `scroll/client` | stage 폭 `scroll/client` |
|---|---:|---:|---:|---:|---:|
| `state` | 320.0625 | 148 | 112 | 360/360 | 338/338 |
| `action` | 320.0625 | 148 | 112 | 360/360 | 338/338 |
| `reward` | 320.0625 | 148 | 112 | 360/360 | 338/338 |
| `update` | 320.0625 | 148 | 112 | 360/360 | 338/338 |

상태 간 body·stage 높이 범위는 각각 `0px`, 가로 overflow는 `0px`입니다. 두 자산 모두 document 폭도 `360/360`, body의 계산된 overflow는 `hidden`입니다.

## 회귀 검증

- `mathcheck.py`: HTML 14/14 PASS.
- 생성기 문법: `python3 -m py_compile` PASS.
- JSON: staging 6/6 및 index `json.load` PASS; index 항목 17개와 HTML 14개 유지.
- 바이트 재현성: 생성기 재실행 전후 HTML 14개 + index, 총 15개 SHA-256 변경 0.
- Round 2 최초 생성 전후 해시 대조: 변경된 HTML은 반려 대상 2개뿐이며, 다른 12개 HTML·index·staging 6개는 동일.

## Round 1 자가검증 정정

Round 1의 높이 검사는 900px viewport에서 `documentElement.scrollHeight`를 읽어 콘텐츠의 실제 body 높이 차이를 가렸습니다. Round 2에서는 짧은 viewport `360×200`에서 `body.getBoundingClientRect().height`와 `.stage` 높이를 상태별로 직접 측정했습니다. 따라서 이번 보고의 높이 0px 판정은 iframe 콘텐츠의 실제 레이아웃 변화를 기준으로 합니다.

## 검증 명령

    python3 -m py_compile _workspace/content/math/rl-preference-optimization/visualizations/src/build_v3.py
    backend/.venv/bin/python tools/viz/mathcheck.py _workspace/content/math/rl-preference-optimization/visualizations/*.html
    MPLCONFIGDIR=/tmp/ch10-r2-mplconfig backend/.venv/bin/python _workspace/content/math/rl-preference-optimization/visualizations/src/build_v3.py

