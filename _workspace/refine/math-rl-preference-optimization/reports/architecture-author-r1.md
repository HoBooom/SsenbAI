# 10장 모델 구조 시각자료 개선 — 저작자 Round 1

## 결과 요약

- P0 `actor-critic-architecture`, `rlhf-vs-dpo-update-paths`와 P1 `critic-bellman-target-flow`, `policy-network-feedback`까지 신규 경로 A 자산 4개를 생성했습니다.
- canonical `concept.json`, `visualizations/index.json`, frontend mirror, `notes.md`는 수정하지 않았습니다. 신규 자료는 staging §10.2~§10.5에만 각각 visual block 1개로 배치했습니다.
- 별도 생성기 `visualizations/src/build_architecture_v3.py`는 신규 4개만 생성하며 기존 `build_v3.py`와 index writer를 호출하지 않습니다.

## 설계 우선 판단

| asset | 막히는 지점 | 관찰 | 관찰 뒤 판단 | 경로 |
|---|---|---|---|---|
| `critic-bellman-target-flow` | Bellman 식을 알아도 critic의 예측과 TD target 중 어느 쪽이 학습되는지 안 보임 | `s [B,d_s] → critic → V(s) [B,1]`, `r+γV(s′)` stop-gradient, TD-loss 점선 | 목표 경로가 아니라 예측 critic만 갱신된다고 판단 | A |
| `policy-network-feedback` | policy gradient를 가치 예측이나 보상 미분으로 오해함 | `s → logits [B,A] → π [B,A] → a [B] → R [B]`, `−R logπ` 점선 | 보상은 미분 대상이 아니라 정책 확률 업데이트의 가중치라고 판단 | A |
| `actor-critic-architecture` | actor·critic·옛 정책·GAE·두 loss의 소유권이 섞임 | rollout → advantage → PPO update 3상태, actor/critic head와 `[B,T,*]` shape | PPO loss는 actor, value loss는 critic, old policy는 frozen이라고 판단 | A |
| `rlhf-vs-dpo-update-paths` | RLHF와 DPO 모두 “선호로 학습”한다는 말 때문에 내부 경로를 같다고 봄 | RLHF의 scalar reward `[B]`+PPO+KL과 DPO의 chosen/rejected log-prob `[B,2,T_y]` 비교 | 둘 다 policy만 갱신하지만 DPO에는 reward model/PPO 단계가 없다고 판단 | A |

공통 문법은 데이터=`paper/ink`, 학습 모듈=`primary`, 보상·advantage·중간표현=`orange`, 행동·loss·업데이트=`accent`를 사용했습니다. 순전파는 검은 실선, gradient/update는 accent 점선, trainable은 primary 실선 테두리, frozen은 옅은 점선 테두리입니다. 상태 전환 때 높이가 바뀌지 않도록 각 자산이 모든 panel 높이를 계산해 최대값으로 맞춥니다.

## staging 배치와 해설

| section | flow index | 신규 asset | 배치 이유 | 상태 해설 |
|---|---:|---|---|---|
| §10.2 `value-function-and-bellman-equation` | 23 | `critic-bellman-target-flow` | “표 대신 critic 신경망으로 근사” 설명 직후 | `1. 예측`, `2. 목표·갱신` 각 1문단 |
| §10.3 `policy-gradient` | 12 | `policy-network-feedback` | log-derivative 의미 설명 뒤, 한 줄 정리 전 | `1. 순전파`, `2. 보상 업데이트` 각 1문단 |
| §10.4 `actor-critic-and-ppo` | 10 | `actor-critic-architecture` | actor/critic/advantage 요약 뒤, PPO 진입 전 | `1. rollout`, `2. advantage`, `3. PPO update` 각 1문단 |
| §10.5 `reward-model-and-rlhf-dpo` | 23 | `rlhf-vs-dpo-update-paths` | DPO 경계 설명 직후 | `RLHF`, `DPO` 각 1문단 |

기존 visual block의 id·caption·body_md, section id/title, formula, code, collapse는 수정하지 않았습니다. 기존 Bellman 수치 자료, 정책 확률 막대, advantage/clip plot, RLHF 파이프라인도 유지했습니다.

## index 제안 — 리더 병합용 JSON

아래 4개 item을 해당 section의 기존 노출 자산 뒤에 추가하는 것을 제안합니다. 이 보고서 작성 시 canonical index는 17 items 그대로입니다.

```json
[
  {
    "id": "critic-bellman-target-flow",
    "title": "Critic 학습 — 예측과 Bellman 목표",
    "type": "interactive",
    "bound_section": "value-function-and-bellman-equation",
    "asset": "critic-bellman-target-flow.html",
    "sandbox": {
      "iframe_attrs": "allow-scripts",
      "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
      "max_height_px": 600
    }
  },
  {
    "id": "policy-network-feedback",
    "title": "Policy network — 행동 선택과 보상 피드백",
    "type": "interactive",
    "bound_section": "policy-gradient",
    "asset": "policy-network-feedback.html",
    "sandbox": {
      "iframe_attrs": "allow-scripts",
      "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
      "max_height_px": 600
    }
  },
  {
    "id": "actor-critic-architecture",
    "title": "Actor–Critic과 PPO — 두 head의 다른 업데이트",
    "type": "interactive",
    "bound_section": "actor-critic-and-ppo",
    "asset": "actor-critic-architecture.html",
    "sandbox": {
      "iframe_attrs": "allow-scripts",
      "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
      "max_height_px": 600
    }
  },
  {
    "id": "rlhf-vs-dpo-update-paths",
    "title": "RLHF vs DPO — 동일한 선호, 다른 업데이트 경로",
    "type": "interactive",
    "bound_section": "reward-model-and-rlhf-dpo",
    "asset": "rlhf-vs-dpo-update-paths.html",
    "sandbox": {
      "iframe_attrs": "allow-scripts",
      "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
      "max_height_px": 600
    }
  }
]
```

권장 index 순서는 §10.2 기존 `bellman-backup-states` 뒤, §10.3 `pg-formula-code-map` 뒤, §10.4 `advantage-baseline-states` 뒤, §10.5 `rlhf-pipeline-states` 뒤입니다.

## 분량 변화

| section | 신규 해설 문자 | visual 고정비 | 해설 추정 | 합계 증가 |
|---|---:|---:|---:|---:|
| §10.2 | 541 | +1.00분 | +0.90분 | **+1.90분** |
| §10.3 | 505 | +1.00분 | +0.84분 | **+1.84분** |
| §10.4 | 829 | +1.00분 | +1.38분 | **+2.38분** |
| §10.5 | 651 | +1.00분 | +1.09분 | **+2.09분** |

계산은 `visual 1개 × 1.0 + visual.body_md 문자/600`으로 보수적으로 잡았습니다. 기존 산문을 삭제하거나 collapse로 이동하지 않았습니다. 리더의 전체 절 분량 게이트에서 목표 10~15분을 넘는다면, 먼저 기존 중복 설명과 신규 visual 해설이 실제 화면과 겹치는지 확인한 뒤 조정해야 합니다.

## 보호 항목과 검증 증거

- `jq empty` — staging JSON 4/4 PASS.
- `python3 tools/viz/mathcheck.py ...` — 신규 HTML 4/4 PASS.
- 신규 생성기를 연속 실행한 전후 SHA-256 — 4/4 byte-identical.
- 기존 HTML 14개 전후 SHA-256 — 14/14 byte-identical.
- canonical index 미수정, 기존 17 items 및 순서 불변.
- 외부 URL, `Math.random`, `Date.now`, `new Date` 0건. hex는 `:root` 토큰 선언에만 존재합니다.
- HTML 안의 learner-facing label은 한국어이며 `data-en`으로 영어 원문을 보존했습니다. 전 자산에 MathML, panel `role="img"`/`aria-label`, state button `aria-pressed`가 있습니다.

## 저자 자체 점검과 남은 위험

- 본문 claim과 도식: TD target stop-gradient, policy loss, PPO/value loss 소유권, RLHF/DPO 업데이트 대상이 화면과 일치합니다.
- list-version mismatch: 상태 label과 staging의 `**[label]**`을 verbatim으로 맞췄습니다.
- shape: batch·time·action·token 축을 숨기지 않았습니다. scalar reward `[B]`와 token log-prob `[B,T_y]`를 구분했습니다.
- asset pair: 신규 자료는 기존 계산 plot을 대체하지 않으며, 구조도→기존 수치 자료 또는 기존 수치 자료→구조도 관계로 역할이 겹치지 않습니다.
- **남은 위험:** 실제 Chromium 360px·tablet·desktop 클릭 검사는 이 라운드에서 수행하지 못했습니다. CSS는 620px 아래에서 파이프라인을 세로로 전환하고 JS가 상태별 최대 높이를 맞추지만, 리더/critic은 실제 iframe에서 4개 모든 상태의 overflow·layout jump·내부 scroll·연결선 가독성을 확인해야 합니다.
