# 10장 모델 구조 시각자료 개선 — 저작자 Round 5

## 사용자 결함 해결

`actor-critic-architecture`의 세 버튼이 같은 3-lane 전체 구조에서 윤곽만 바꾸던 방식을 폐기했습니다. 생성 원본 `visualizations/src/build_architecture_v3.py:216-239`에서 `topology(focus)`를 제거하고, 버튼마다 서로 다른 완결 subgraph를 `write_asset`에 넘깁니다.

- `1. rollout` — `:219-223`: 상태→공유 encoder 뒤에서 Actor/Critic이 갈라집니다. Actor head는 파란 trainable module, Actor logits는 주황 signal tensor이며, 같은 logits가 행동과 frozen old log-probability로 갈라집니다. 행동→환경→보상 경로도 이 panel 안에서 끝납니다.
- `2. advantage` — `:225-227`: rollout 보상과 Critic value가 GAE에 함께 들어가고, advantage와 frozen return target으로 갈라지는 계산만 표시합니다.
- `3. PPO update` — `:229-232`: new/old log-probability와 advantage가 PPO loss로 합류해 Actor head·공유 encoder를 갱신하고, Critic V와 return target은 value loss로 합류해 Critic head·공유 encoder를 갱신합니다. old log-probability와 return target은 고정 표기입니다.
- 공통 note `:234`도 전체 loss를 미리 보여 주는 식에서 “버튼마다 완결 경로 하나로 교체”된다는 조작 안내로 바꿨습니다.

§10.4 staging `04-actor-critic-and-ppo.json:75`의 첫 문장도 “같은 구조에서 강조”가 아니라 “버튼을 누르면 해당 단계의 완결 패널로 교체”로 맞췄습니다. 상태별 해설 라벨과 버튼 라벨은 `1. rollout`·`2. advantage`·`3. PPO update`로 그대로입니다.

## 상태별 포함·제외 관계

| 상태 | 포함하는 완결 관계 | 표시하지 않는 관계 |
|---|---|---|
| `1. rollout` | shared encoder→Actor/Critic, Actor head→logits, 같은 logits→action/old logp, action→environment→reward | GAE 계산, advantage/return 출력, PPO/value loss |
| `2. advantage` | reward+Critic V→GAE→advantage/return target | encoder/head 순전파, action/environment, PPO/value loss |
| `3. PPO update` | new/old logp+advantage→PPO loss→Actor/shared encoder, V+return→value loss→Critic/shared encoder | rollout 수집, environment, GAE 계산 |

실제 DOM도 상태마다 다릅니다. 기존에는 모든 상태가 `29 nodes / 3 lanes`였지만, 개선 후에는 rollout `15 / 1`, advantage `7 / 1`, PPO update `7 / 1`입니다. 실제 Chrome DOM에서 상태별 필수 라벨 누락 0건, 다른 단계의 핵심 node/lane preview 0건을 확인했습니다.

## 실제 렌더 높이 before→after

문서 높이는 동일한 headless Chrome 세션에서 폭을 고정한 iframe의 `documentElement.scrollHeight`로 측정했습니다. 숫자는 실제 렌더 측정이며 CSS 추정값이 아닙니다.

| 폭 | 기존: 세 상태 공통 | rollout | 감소 | advantage | 감소 | PPO update | 감소 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 360px | 2249px | 1327px | 41.0% | 646px | 71.3% | 887px | 60.6% |
| 768px | 1400px | 714px | 49.0% | 462px | 67.0% | 564px | 59.7% |
| 1200px | 1202px | 700px | 41.8% | 462px | 61.6% | 403px | 66.5% |

9개 폭×상태 조합에서 document와 active panel의 가로 overflow는 모두 0이었습니다. 360px rollout, 768px PPO update, 1200px advantage를 실제 캡처로 열어 텍스트 충돌·잘림·내부 scroll이 없음을 확인했습니다. 글자를 줄이는 CSS는 추가하지 않았고, 중복 DOM과 미래 lane을 제거해 높이를 낮췄습니다.

## BRIEF·notes의 설계 기록

- `BRIEF.md:40-57`: 사용자 목표, 기존 실제 높이, 보호 관계, 대상 단일 생성 범위, design-first 4문항과 구현 후 기준을 기록했습니다.
- `notes.md:134-152`: 난점 스캔→경로 A 선택 근거→상태별 storyboard→관찰 뒤 판단, 실제 DOM/높이/캡처 결과를 기록했습니다.

## 직전 PASS 보호

- Actor head만 trainable module이고 Actor logits는 signal tensor라는 R4 역할·색 구분을 보존했습니다.
- old log-probability는 Actor logits에서 행동과 함께 만들어지며, 환경 경로는 reward에서 끝난다는 R3 계보를 보존했습니다.
- GAE와 두 loss의 입력 합류선·업데이트 소유권, Bellman/RLHF·DPO 자산, §10.4 본문 15분 예산을 되돌리지 않았습니다. staging visual 해설은 458자로 직전 461자보다 짧습니다.
- canonical `concept.json`, visualization `index.json`, frontend mirror는 수정하지 않았습니다.

## 생성 범위와 검증

- 공용 `__main__`의 `build_critic()`→`build_policy()`→`build_actor_critic()`→`build_rlhf_dpo()` 4개 생성 계약은 그대로입니다.
- 이번에는 import 후 `build_actor_critic()`만 호출해 `actor-critic-architecture.html` 하나만 재생성했습니다.
- 비대상 신규 자산 SHA-256 전후 동일:
  - `critic-bellman-target-flow.html` — `3f24afbd7761da5fdf07ff321a97c0eccb3d05d5ed518da0f88d0c514a9aa44d`
  - `policy-network-feedback.html` — `29d5adb8139fa7defca33187f17481701a5651ac3c2608278f65d2454a8cb1a5`
  - `rlhf-vs-dpo-update-paths.html` — `83da25c5c13b6ec8b087461dcfc2a21aa4c931986401f7639a1e6857a096b59f`
- 대상 단일 생성 연속 2회 SHA-256 동일 — 최종 `1fb8ab562cb47e7fd357ffdfb7b3ced20a5b5df2f00a5254680e3e115a6f930a`.
- `python3 tools/viz/mathcheck.py actor-critic-architecture.html`: **1/1 PASS**.
- staging JSON `jq empty`, 생성 원본 `py_compile`, 담당 경로 `git diff --check`: **PASS**.
- `Math.random`·`Date.now`·`new Date`·외부 `http(s)://` 참조 0, ARIA·`data-en`·토큰 색 문법 유지.

## 판정 준비 상태

버튼은 더 이상 강조 모드가 아니라 실제 단계 교체 장치입니다. 각 panel은 현재 단계의 출처→연산→출력 또는 업데이트를 단독으로 완결하며, 360·768·1200px에서 기존보다 41.0~71.3% 짧아졌습니다. 독립 검증은 보호 관계와 실제 상태별 DOM 분리, 360px rollout의 두 열 가독성을 우선 확인할 수 있습니다.
