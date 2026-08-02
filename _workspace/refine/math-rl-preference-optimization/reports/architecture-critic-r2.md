# 10장 모델 구조 시각자료 개선 — 독립 검증 Round 2

## 판정: FAIL

R1의 다섯 major 결함은 소스·staging·산술 검증에서 모두 해소됐다. 그러나 `actor-critic-architecture`의 rollout 경로가 `행동 → 환경 → 보상 → 옛 log π_old`라는 단일 인과 사슬로 표시된다. 옛 정책 log-probability는 환경이나 보상에서 생기는 값이 아니라 행동을 표본화한 정책에서 함께 기록되는 값이다. PPO 확률비의 두 입력 중 하나의 출처를 반대로 가르치는 신규 major 결함이므로 이번 개선본은 아직 확정본에 병합할 수 없다.

## R1 major 결함 해소표

| R1 결함 | 직접 확인한 R2 상태 | 판정 |
|---|---|---|
| Bellman target shape `[B] + [B,1]` | reward·`γV(s′)`·TD target이 모두 `[B,1]`이고, 두 열벡터의 원소별 합이라고 화면과 해설에 명시됐다 | 해소 |
| Actor–Critic 분기·GAE·PPO 입력선 단절 | `h→Actor/Critic`, `reward+value→GAE`, `new/old logp+advantage→PPO loss`, `value+return target→value loss` 합류선이 생겼다 | 해소 |
| RLHF/DPO loss 입력선 단절 | RLHF의 reward·policy logp·reference logp와 DPO의 policy/reference pair logp가 각각 loss로 합류한다 | 해소 |
| 모바일 대형 빈 패널 | `max(scrollHeight)→min-height` 강제 코드가 제거됐고, 상태별 동일 토폴로지에서 선택 lane만 강조한다 | 해소(소스·DOM 구조 확인) |
| §10.4·§10.5 분량 초과 | 주 흐름 직접 계산에서 §10.4 약 14.34분, §10.5 약 14.20분이다. §10.5 구형 RLHF visual은 staging에서만 노출 해제됐다 | 해소 |

## 이전 확정본 보호 항목 확인표

| 보호 항목 | 직접 확인 결과 | 판정 |
|---|---|---|
| §10.2 전진 0.8·정지 0.2·γ=0.9 fixture와 0.72 갱신 | 기존 블록은 그대로이고 신규 visual 해설만 압축됐다 | 보존 |
| §10.4 ratio→advantage→곱→clip→min 및 음수 advantage collapse | 기존 text·formula·collapse·code는 유지되고 신규 해설만 469자로 줄었다 | 보존 |
| §10.5 reward model/RLHF/DPO 경계 | 기존 경계 문면은 유지됐다. 구형 visual의 생성→채점→PPO+KL 정보는 신규 비교도의 RLHF lane에 남아 있다 | 보존 |
| §10.6의 앞 절 회수 | 변경 범위 밖이며 하류 인용 문자열 손실이 없다 | 보존 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- R2는 전용 생성기와 신규 HTML 4개, staging §10.2~§10.5를 바꿨다. canonical `concept.json`, `index.json`, frontend mirror, `notes.md`는 수정하지 않았다.
- Critic은 reward shape를 `[B,1]`로 통일하고 prediction·target·TD loss 전체 경로를 두 상태에 반복 배치했다.
- Policy는 forward와 reward-weighted loss 경로를 두 상태에 반복 배치하고 선택 lane만 강조한다.
- Actor–Critic은 rollout·GAE·PPO/value loss 세 lane을 세 상태에 반복 배치했다. R1의 누락된 합류선은 복구됐지만 rollout tail의 신규 잘못된 인과선이 남았다.
- RLHF/DPO는 두 알고리즘의 입력·고정 모듈·loss·정책 업데이트를 같은 토폴로지에서 비교한다.
- §10.5 staging에서 `rlhf-pipeline-states`만 노출 해제됐고 source·HTML·index entry는 삭제되지 않았다.

## 접힘 통독 검사

기존 collapse는 추가·삭제·이동되지 않았다. §10.4의 음수 advantage 계산을 열지 않아도 actor/critic 역할, GAE의 reward·value 입력, PPO의 새/옛 logp·advantage 입력, 두 loss의 소유권까지 주 흐름에서 읽힌다. §10.5의 RLHF/DPO 핵심 비교도 collapse 밖에 남아 있어 접힘 통독 계약은 보존됐다.

## 하류 인용 보존 확인

기존 문장은 삭제되지 않았다. §10.4의 10.2절 value function 회수, §10.5의 reward model/RLHF/DPO 경계, §10.6의 MDP→value→policy gradient→Actor–Critic/PPO→RLHF/DPO 회수를 대조했고 사라진 앵커를 부르는 하류 문면은 없다. §10.5에서 노출 해제된 구형 visual의 네 단계 정보도 신규 RLHF lane에서 생성→reward/reference 분기→PPO+KL→policy update로 보존된다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓**: 신규 재발. Actor rollout의 옛 log-probability 출처가 환경 보상 뒤로 연결된다.
2. **목록 판본 어긋남**: 재발 없음. 신규 9개 상태 label과 staging 설명이 대응한다.
3. **인용 문자열 화면 부재**: 학습을 깨는 재발 없음. `stopgrad`, frozen, trainable이 화면에 노출된다.
4. **결론 변수 미노출**: R1 결함 해소. GAE·PPO·value loss·RLHF·DPO의 판별 입력이 합류 블록에 보인다.
5. **공백·잘림·내부 스크롤**: R1의 높이 강제 원인은 제거됐고 전 상태 DOM 토폴로지가 자산별로 동일하다. 360/768/1200px 실제 브라우저 전 상태 재계측은 리더의 즉시 종료 요청으로 완료하지 못했다.
6. **같은 문자열의 색 충돌**: 재발 없음. trainable/frozen/signal/loss 문법이 네 자산에서 일관된다.
7. **무출처 빈도·최상급 단정**: 신규 재발 없음.
8. **근거 없는 순서 주장**: 신규 재발. rollout 순서가 `reward→old logπ`의 생성 순서를 주장한다.
9. **자산 간 상호작용**: 신규 4개 6쌍과 같은 절 기존 자산 9쌍을 소스·staging으로 대조했다. 용어·색·fixture 결론의 충돌은 없으나 Actor rollout은 §10.4 본문의 “행동·보상·당시 log-probability를 함께 저장”과 인과가 어긋난다.
10. **자가신고와 실제 불일치**: R1의 다섯 해소 신고는 사실이다. 다만 “rollout이 action·reward·old logp를 저장한다”는 신고와 달리 화면 연결은 세 값을 병렬 기록이 아니라 앞 값이 뒤 값을 만드는 직렬 경로로 읽힌다.

## 아쉬운 점

### [심각도: major] rollout이 옛 정책 log-probability의 출처를 환경 보상으로 가르칩니다

- 위치: `visualizations/src/build_architecture_v3.py:220`, `actor-critic-architecture` 전 상태의 rollout lane
- 무엇이 아쉬운가: 화면의 실선은 `행동 a_t → 환경 → 보상 r_t → 옛 log π_old`를 하나의 순전파 사슬로 잇는다. 같은 절 staging 해설은 행동·보상·당시 log-probability를 “함께 저장”한다고 설명하므로 본문과 그림의 데이터 계보도 서로 다르다.
- 왜 문제인가: `old log π`는 행동을 뽑은 당시 정책의 출력에서 기록되는 값이며 환경 보상의 산출물이 아니다. 학습자가 그림대로 구현하면 PPO ratio의 분모가 어디에서 오는지 이해하지 못하고, 환경이 정책 확률을 돌려준다는 구조 오개념을 갖게 된다. 이는 PPO 업데이트 구조를 읽는 핵심 학습 목표를 직접 훼손한다.

## 남은 관찰 (PASS 사유 아님)

- 자산별 전 상태의 HTML 토폴로지는 정규화 후 동일했고, 높이 강제 JS와 `min-height` 측정 코드는 제거됐다. 다만 이번 R2 보고서의 반응형 근거는 소스·DOM 구조에 한정되며 360/768/1200px 전 상태의 최종 실제 렌더 실측은 미완료다.
- 상태 1에서도 전체 토폴로지가 보이고 outline만 이동한다. 구조 전체를 비교하는 목적에는 부합하지만, 순차 공개 자료로 읽는 학습자에게는 이후 단계가 선노출될 수 있다. 현재는 학습을 깨는 수준으로 확정하지 않았다.
- 신규 HTML 4개는 `mathcheck.py` 4/4 PASS했고, 전용 생성기를 임시 실행한 결과 현재 HTML과 4/4 byte-identical이었다. 기존 14개 HTML과 index 17개 항목은 변경되지 않았다.
- 직접 계산한 주 흐름 분량은 §10.2 약 13.53분, §10.3 약 14.32분, §10.4 약 14.34분, §10.5 약 14.20분이다. 저자 보고와 계산법은 다르지만 네 절 모두 15분 이내라는 결론은 같다.

## 자가신고 12건에 대한 판단

1. **R1 shape 오류 해소**: 사실.
2. **Actor/GAE/PPO 입력선 복구**: 사실. 단 rollout의 old logp 계보는 새 결함이다.
3. **RLHF/DPO loss 입력선 복구**: 사실.
4. **높이 강제 제거·동일 토폴로지 적용**: 소스와 9개 상태 DOM에서 사실.
5. **§10.4 469자, §10.5 361자로 압축**: 사실.
6. **§10.5 구형 RLHF visual만 staging에서 노출 해제**: 사실.
7. **구형 RLHF source/index 보존**: 사실.
8. **canonical·frontend·notes 미수정**: 사실.
9. **기존 fixture·formula·code·collapse 보존**: 사실.
10. **mathcheck 4/4·결정론 4/4**: 직접 재실행에서 사실.
11. **기존 14 HTML·index 17 items 불변**: git 상태와 생성기 경계에서 사실.
12. **rollout이 action·reward·old logp를 저장 관계로 보여 줌**: 불일치. 문면은 저장을 말하지만 실선은 reward가 old logp를 생성하는 직렬 인과로 보인다.

## 잘 된 점 (되돌리지 말 것)

- Bellman target의 reward·next value·target을 `[B,1]`로 통일하고 원소별 합을 명시한 shape 수정.
- 공유 encoder의 Actor/Critic 분기, reward·value의 GAE 합류, PPO/value loss의 입력과 소유권을 명시한 구조 보강.
- RLHF의 reward·두 logp→PPO+KL, DPO의 두 pair logp→DPO loss를 선으로 연결하고 trainable/frozen을 구분한 비교 구조.
- R1의 대형 공백을 만들던 높이 강제 로직을 제거하고 상태별 동일 토폴로지·focus 이동으로 바꾼 설계.
- §10.4·§10.5를 15분 이내로 압축하면서 기존 계산·collapse·경계 문면을 보존한 점.
- §10.5 구형 visual을 삭제하지 않고 staging에서만 노출 해제하며 핵심 정보를 신규 비교도에 보존한 점.
- 신규 4개만 쓰는 전용 생성기 경계, 4/4 byte 결정론, 기존 자산·index 비접촉.
