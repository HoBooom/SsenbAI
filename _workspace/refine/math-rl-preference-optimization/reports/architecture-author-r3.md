# 10장 모델 구조 시각자료 개선 — 저작자 Round 3

## R2 독립 검증 결함 해결

독립 검증에서 `행동 a_t → 환경 → 보상 r_t → 옛 log π_old`로 읽히던 rollout 계보 한 건을 수정했습니다. 이 연결은 환경 보상이 옛 정책 log-probability를 만든다고 오해하게 하므로 실제 PPO rollout의 출처와 맞지 않았습니다.

- 생성 원본 `visualizations/src/build_architecture_v3.py:219-222`: Actor branch의 끝을 `Actor logits [B,T,A]`로 명시했습니다.
- 같은 원본 `:220`: 동일한 Actor logits에서 `행동 a_t [B,T]`와 `옛 log π_old [B,T]`가 각각 나오는 두 개의 실선 분기를 추가했습니다. 옛 log-확률은 “행동을 뽑을 때 함께 저장”되는 frozen 기록으로 표시했습니다.
- 같은 원본 `:221`: 환경 경로는 `행동 a_t → 환경 → 보상 r_t`에서 끝납니다. 환경이 만드는 것은 보상뿐이며 옛 log-확률과 연결되지 않습니다.
- staging §10.4 `04-actor-critic-and-ppo.json:75`: “같은 logits에서 옛 log-확률을 기록하고, 환경은 보상을 돌려준다”로 출처를 문장에서도 분리했습니다.

## R1·R2 해결 사항 보호

- rollout·advantage·PPO update 세 상태는 여전히 같은 전체 토폴로지를 렌더하고 현재 lane만 강조합니다. 높이 강제 JS나 상태별 빈 panel은 다시 넣지 않았습니다.
- `reward [B,T] + critic value [B,T] → GAE`, `new logp + old logp + advantage → PPO loss`, `V + return target → value loss` 합류선과 두 head 업데이트 소유권을 그대로 보존했습니다.
- Critic reward `[B,1]`, RLHF/DPO loss 입력선, trainable/frozen 색·선 문법을 변경하지 않았습니다.
- §10.4 신규 visual 해설은 R3 정정 후 461자입니다. R2의 469자보다 짧아 약 15분 이내 분량 예산을 유지합니다.
- canonical `concept.json`, visualization `index.json`, frontend mirror, `notes.md`, 기존 14개 HTML은 수정하지 않았습니다.

## 검증 증거

- `python3 tools/viz/mathcheck.py` 신규 HTML 4개: **4/4 PASS**.
- staging section JSON 4개 `jq empty`: **4/4 PASS**.
- 생성기 연속 2회 실행 뒤 신규 HTML 4개 SHA-256: **4/4 byte-identical**.
- R1 기준선 대비 기존 HTML 14개 `shasum -c`: **14/14 OK**.
- 담당 경로만 대상으로 한 `git diff --check`: **PASS**. 저장소 전체 검사는 다른 작업 중인 9장 matplotlib SVG의 기존 trailing whitespace 때문에 실패하므로 R3 결함으로 계산하지 않았습니다.
- headless Chrome 데스크톱 렌더에서 Actor logits의 두 출처 분기와 독립 환경 보상 경로를 확인했습니다. 좁은 CLI 렌더에서도 R2가 해결한 대형 하단 공백은 재발하지 않았습니다. CLI Chrome의 최소 layout viewport 제한 때문에 실제 360px overflow 계측은 독립 검증 환경에서 다시 확인해야 합니다.

## R3 판정 준비 상태

옛 log-확률은 정책 출력에서, 보상은 환경에서 온다는 두 출처가 상자·실선·해설에서 일치합니다. R2 독립 검증의 유일한 major 결함을 좁게 수정했으며, 앞선 다섯 해결 사항과 분량 예산은 보존했습니다.
