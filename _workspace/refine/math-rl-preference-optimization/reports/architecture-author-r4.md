# 10장 모델 구조 시각자료 개선 — 저작자 Round 4

## R3 독립 검증 결함 해결

`actor-critic-architecture`에서 Actor logits를 별도 trainable module처럼 표시하던 타입 오류를 수정했습니다.

- 생성 원본 `visualizations/src/build_architecture_v3.py:219`: `Actor head`는 `kind="module", state="trainable"`을 유지하되, 그 출력인 `Actor logits [B,T,A]`는 `kind="signal"`로 바꾸고 `학습 중` 상태를 제거했습니다. 설명도 “Actor head가 낸 점수 tensor”로 명시했습니다.
- 같은 원본 `:220`: 행동 분기와 old log-probability 분기의 시작점으로 다시 노출되는 Actor logits 두 개도 모두 `kind="signal"`로 바꾸고 상태 배지를 제거했습니다. 각각 “현재 정책의 출력 tensor”, “같은 출력 tensor”라고 적어 새 모듈이 아니라 동일 데이터의 재노출임을 명확히 했습니다.
- 공통 시각 문법: 같은 장의 `policy-network-feedback`에서 logits에 쓰는 주황 signal 스타일과 일치시켰습니다. 파란 실선과 `학습 중` 배지는 공유 encoder·Actor head·Critic head처럼 실제 학습 가능한 모듈에만 남습니다.

## 앞선 해결 사항 보호

- R3의 두 출처 분기 `Actor logits → 행동`, `Actor logits → 옛 log π_old`와 독립 환경 경로 `행동 → 환경 → 보상`은 그대로입니다.
- GAE 및 PPO/value loss 합류선, actor/critic 업데이트 소유권, 동일 전체 토폴로지 상태 전환, 빈 높이 강제 JS 제거를 보존했습니다.
- Bellman target `[B,1]`, RLHF/DPO loss 입력선, §10.4 461자 분량, staging placement는 변경하지 않았습니다.
- canonical `concept.json`, visualization `index.json`, frontend mirror, `notes.md`, 기존 14개 HTML은 수정하지 않았습니다.

## 검증 증거

- 생성 HTML 검사: Actor logits가 `node signal`로 렌더되고, `node module` 또는 Actor logits 직후 `학습 중` 배지가 없음을 확인했습니다.
- headless Chrome 데스크톱 렌더: Actor head는 파란 trainable module, Actor logits 세 표현은 주황 signal tensor로 일관되게 표시됨을 확인했습니다.
- `python3 tools/viz/mathcheck.py` 신규 HTML 4개: **4/4 PASS**.
- staging section JSON 4개 `jq empty`: **4/4 PASS**.
- 생성기 연속 2회 실행 신규 HTML 4개 SHA-256: **4/4 byte-identical**.
- R1 기준선 대비 기존 HTML 14개 SHA-256: **14/14 OK**.
- 담당 경로 `git diff --check`: **PASS**.

## R4 판정 준비 상태

화면의 색과 상태 배지가 모델 소유권을 올바르게 나타냅니다. 학습되는 것은 Actor head이고, Actor logits는 그 모듈이 계산해 다음 단계로 흘려보내는 tensor입니다. R3까지 해결한 계보·연결·분량·반응형 구조는 되돌리지 않았습니다.
