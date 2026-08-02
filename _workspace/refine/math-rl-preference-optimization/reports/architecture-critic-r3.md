# 10장 모델 구조 시각자료 개선 — 독립 검증 Round 3

## 판정: FAIL

R2의 유일한 major였던 `보상 → 옛 log π_old`의 잘못된 계보는 source·HTML·staging·실제 렌더에서 해소됐다. R1에서 해소된 다섯 결함, 분량, 반응형, 결정론, §10.5 정보 보존도 회귀하지 않았다. 다만 이 수정 과정에서 `Actor logits`를 신호가 아니라 `학습 중` 모듈로 세 번 표시하는 신규 major가 생겼다. 같은 장의 policy 자료에서는 logits가 주황색 tensor 신호인데 Actor–Critic 자료에서는 파란색 trainable module이므로, 학습자가 출력 tensor를 별도 학습 계층으로 오해한다. 모델 구조와 업데이트 소유권을 가르치는 자료의 핵심 시각 문법이 깨져 현재 판본은 확정할 수 없다.

## R2 결함 해소표

| R2 major | source 확인 | artifact·render 확인 | staging 확인 | 판정 |
|---|---|---|---|---|
| rollout이 `행동 → 환경 → 보상 → 옛 log π_old`로 이어져 old logp의 출처를 잘못 가르침 | `build_architecture_v3.py:220`에서 같은 Actor logits가 행동과 old logp로 각각 분기하고, `:221`의 환경 경로는 행동→환경→보상에서 끝난다 | 실제 360px 렌더에서 `Actor logits → 행동 표본`, `Actor logits → 확률 기록`, `행동 → 환경 → 보상`이 세 경로로 분리됐다 | §10.4 해설이 “같은 logits에서 옛 log-확률을 기록하고, 환경은 보상을 돌려준다”고 출처를 분리한다 | **해소** |

## R1 해소 5건 회귀표

| R1 결함 | R3 직접 확인 결과 | 판정 |
|---|---|---|
| Bellman target shape 오류 | reward·`γV(s′)`·target이 `[B,1]`이고 원소별 합 문면이 source·render에 남아 있다 | 회귀 없음 |
| Actor–Critic 분기·GAE·PPO 입력선 단절 | `h→Actor/Critic`, `reward+value→GAE`, `new/old logp+advantage→PPO loss`, `value+target→value loss`가 전 상태에 남아 있다 | 회귀 없음 |
| RLHF/DPO loss 입력선 단절 | RLHF의 reward·두 logp와 DPO의 두 pair logp가 각각 loss로 합류한다 | 회귀 없음 |
| 모바일 대형 빈 패널 | 높이 강제 JS가 없고 자산별 전 상태 높이가 360/768/1200px에서 각각 완전히 같다. 범례 뒤 공백도 전 27건 0px이다 | 회귀 없음 |
| §10.4·§10.5 분량 초과 | 직접 재계산 결과 §10.4 14.328분, §10.5 14.195분이다 | 회귀 없음 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- R3의 의도된 변경은 `build_architecture_v3.py:219-222`, 생성된 `actor-critic-architecture.html`, staging §10.4 visual 해설이다.
- R2의 직렬 `행동→환경→보상→old logp`는 사라졌다. policy output에서 행동과 old logp가 갈라지고, 환경은 reward만 반환한다.
- R2에서 이미 해소된 Critic shape, GAE/PPO 합류선, RLHF/DPO loss 입력선, 동일 토폴로지 상태, §10.5 visual unplacement는 유지됐다.
- canonical `concept.json`, visualization `index.json`, frontend mirror, `notes.md`, 기존 tracked HTML은 이번 범위에서 바뀌지 않았다. index는 17 items 그대로다.
- R3가 추가한 `Actor logits` 노드는 source에서 `kind="module", state="trainable"`이고, 생성 HTML과 실제 화면에서도 파란 테두리와 `학습 중` 배지로 노출된다. 이 변경이 아래 신규 결함이다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표 도달 여부)

기존 collapse는 추가·삭제·이동되지 않았다. §10.4의 음수 advantage 계산을 열지 않아도 rollout의 두 출처, reward·value→GAE, 새·옛 logp·advantage→PPO loss, value·target→value loss가 주 흐름에 남는다. §10.5 RLHF/DPO 비교도 collapse 밖이다. 접힘 통독 계약은 보존됐지만, Actor logits의 시각적 타입 오표기는 열린 주 흐름 자체에 있어 접힘 여부와 무관하게 노출된다.

## 하류 인용 보존 확인

§10.2 value function, §10.4 PPO 연산 순서, §10.5 reward model/RLHF/DPO 경계, §10.6의 앞 절 회수 문면은 모두 남아 있다. 삭제된 문장을 부르는 하류 인용은 없다. §10.5에서 unplace된 `rlhf-pipeline-states`의 생성·채점·PPO 업데이트·KL 비교 네 단계는 본문과 신규 RLHF lane의 생성→Reward model/reference LM→PPO+KL→policy update에 보존된다. 구형 HTML·source·index entry도 삭제되지 않았다.

## 반응형·상태 전환 실측

실제 Chrome에서 4개 자산의 9개 상태를 360·768·1200px로 전환해 총 27건을 계측했다.

| 자산 | 상태 수 | body 높이 360 / 768 / 1200 | 가로 overflow | 상태 높이 변화 | 범례 뒤 공백 | 활성 panel |
|---|---:|---:|---:|---:|---:|---:|
| Critic | 2 | 1332 / 730 / 730px | 0 / 0 / 0 | 0 / 0 / 0 | 0px | 항상 1 |
| Policy | 2 | 1134 / 518 / 503px | 0 / 0 / 0 | 0 / 0 / 0 | 0px | 항상 1 |
| Actor–Critic | 3 | 2282 / 1385 / 1202px | 0 / 0 / 0 | 0 / 0 / 0 | 0px | 항상 1 |
| RLHF/DPO | 2 | 1844 / 965 / 917px | 0 / 0 / 0 | 0 / 0 / 0 | 0px | 항상 1 |

모든 경우 `document.scrollWidth == document.clientWidth`, `panel.scrollWidth == panel.clientWidth`, `panel.scrollHeight == panel.clientHeight`였다. console error도 0건이었다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓**: 신규 재발. staging은 같은 logits를 출력 tensor로 말하지만 그림은 `Actor logits` 자체를 `학습 중` 모듈로 표시한다.
2. **목록 판본 어긋남**: 재발 없음. 9개 상태 label과 해설 label이 일치한다.
3. **인용 문자열 화면 부재**: 재발 없음. source와 staging의 Actor logits·행동·old logp·환경·보상이 실제 렌더에 모두 보인다.
4. **결론 변수 미노출**: 재발 없음. R2의 두 출처와 R1의 loss 입력 변수가 모두 노출된다.
5. **공백·잘림·내부 스크롤**: 재발 없음. 27건 실측에서 overflow·내부 scroll·상태 점프·범례 뒤 공백이 모두 0이다.
6. **같은 문자열의 색 충돌**: 신규 재발. `policy-network-feedback`의 logits는 주황색 signal인데 `actor-critic-architecture`의 Actor logits는 파란색 trainable module이다.
7. **무출처 빈도·최상급 단정**: 신규 재발 없음.
8. **근거 없는 순서 주장**: R2 결함 해소. 환경 경로가 보상에서 끝나 old logp를 산출하는 순서를 더는 주장하지 않는다.
9. **자산 간 상호작용**: 신규 4개 6쌍과 같은 절 기존 자산 9쌍, 총 15쌍을 재대조했다. policy logits와 Actor logits의 타입·색·학습 상태가 충돌한다. 나머지 fixture·shape·loss 소유권은 충돌하지 않는다.
10. **“반영됨”과 실제 불일치**: R2 major 해결 신고와 반응형·mathcheck·결정론 신고는 사실이다. “trainable/frozen 색·선 문법을 변경하지 않았다”는 신고는 Actor logits에 trainable 모듈 문법을 부여한 실제와 맞지 않는다.

## 아쉬운 점

### [심각도: major] Actor logits가 출력 tensor가 아니라 별도 trainable module로 표시됩니다

- 위치: `visualizations/src/build_architecture_v3.py:219-220`, `actor-critic-architecture` 전 상태의 Actor branch와 두 policy-output branch
- 무엇이 아쉬운가: `Actor head` 뒤의 `Actor logits`와 행동·old logp 분기 시작점의 `Actor logits` 두 개가 모두 `kind="module", state="trainable"`이다. 실제 화면에서는 세 상자가 파란 모듈 테두리와 `학습 중` 배지를 갖는다. 같은 장의 `policy-network-feedback`에서는 logits가 `[B,A]` 주황 signal로 표시돼 동일 개념의 타입과 색도 충돌한다.
- 왜 문제인가: logits는 Actor head가 계산한 tensor이지 별도 파라미터 모듈이 아니다. 현재 구조는 학습자에게 `공유 encoder → Actor head → trainable Actor logits 계층`이라는 존재하지 않는 모듈을 만들고, 분기마다 다시 학습되는 세 구성요소처럼 보이게 한다. 이 장이 강조하는 “어느 상자가 학습되고 어느 tensor가 흐르는가”라는 모델 소유권을 잘못 학습시키므로 구조 이해를 직접 훼손한다.

## 남은 관찰 (PASS 사유 아님)

- 360px Actor 자료의 body 높이는 2282px로 길지만 내부 scroll·잘림·빈 패널은 없고, 세 lane이 한 흐름으로 연속 배치된다. 이번 라운드에서는 학습을 깨는 결함으로 판정하지 않았다.
- 상태 전환은 전체 토폴로지를 유지하고 focus outline만 이동한다. 비교형 구조 안내에는 작동하지만 이후 lane이 첫 상태부터 보인다는 점은 남는다. R2에서 이미 관찰로 분류된 항목이며 이번 변경으로 악화되지 않았다.
- `mathcheck.py`는 신규 HTML 4/4 PASS, staging JSON은 4/4 parse PASS, 전용 생성기 임시 재생성은 4/4 byte-identical이었다. index는 17 items이고 기존 tracked visual/index diff는 0이다.
- 분량은 §10.2 13.533분, §10.3 14.317분, §10.4 14.328분, §10.5 14.195분이다. §10.3~§10.5 main-flow 문자는 권장 5,000자를 조금 넘지만 10~15분 예산 안이며 이번 변경이 만든 학습 손실은 아니다.

## 자가신고 10건에 대한 판단

1. **Actor logits에서 행동과 old logp가 각각 분기**: source·artifact·render에서 사실.
2. **환경 경로가 행동→환경→보상에서 끝남**: 사실.
3. **staging이 같은 logits와 환경 reward 출처를 분리**: 사실.
4. **세 Actor 상태의 동일 토폴로지·focus-only 전환 보존**: 사실. 360/768/1200 전 상태 높이도 동일하다.
5. **GAE·PPO·value loss 합류선 보존**: 사실.
6. **Critic `[B,1]`과 RLHF/DPO loss 경로 보존**: 사실.
7. **trainable/frozen 색·선 문법 보존**: 부분 불일치. frozen old logp는 맞지만 Actor logits가 trainable module로 오표기됐다.
8. **§10.4 해설 461자와 15분 이내 예산**: 사실. 직접 계산은 14.328분이다.
9. **canonical/index/frontend/notes/기존 14 HTML 무변경**: 현재 git diff와 index 17 items에서 사실.
10. **mathcheck 4/4·JSON 4/4·결정론 4/4·좁은 화면 공백 미재발**: 직접 재실행·27건 브라우저 실측에서 사실.

## 잘 된 점 (되돌리지 말 것)

- policy output에서 행동과 old logp가 함께 나오고, 환경은 reward만 반환하도록 source·artifact·staging을 일치시킨 R2 major 해결.
- Bellman target의 `[B,1]` shape와 원소별 합 문면.
- 공유 encoder의 Actor/Critic 분기, reward·value→GAE, 새·옛 logp·advantage→PPO loss, value·target→value loss 연결과 소유권.
- RLHF의 reward·두 logp→PPO+KL, DPO의 두 pair logp→DPO loss 경로와 frozen 모듈 구분.
- 높이 강제 없이 동일 토폴로지·focus 이동을 사용해 27건 모두 overflow·내부 scroll·상태 점프·빈 패널을 0으로 유지한 반응형 설계.
- §10.4·§10.5를 15분 이내로 유지하면서 기존 계산·collapse·경계 문면을 보존한 점.
- §10.5 구형 RLHF visual을 삭제하지 않고 staging에서만 unplace하며 생성·채점·PPO·KL 정보를 신규 비교도와 본문에 보존한 점.
- 신규 4개만 쓰는 생성기 경계, mathcheck 4/4, 결정론 4/4, 기존 자산·index 비접촉.
