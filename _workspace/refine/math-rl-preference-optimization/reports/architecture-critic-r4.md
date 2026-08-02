# 10장 모델 구조 시각자료 개선 — 독립 검증 Round 4

## 판정: PASS

R3의 유일한 major였던 Actor logits 타입 오류는 source·artifact·staging·실제 렌더에서 해소됐다. Actor head만 파란 `학습 중` 모듈로 남고, 같은 head가 만든 Actor logits 세 표현은 모두 주황 signal tensor이며 상태 배지가 없다. R1~R3에서 해소된 shape·계보·합류선·분량·모바일 공백·§10.5 정보 보존도 회귀하지 않았다. 4개 자산 9개 상태를 360·768·1200px에서 전환한 27건, mathcheck 4/4, byte 결정론 4/4까지 모두 통과했으며 새로 학습을 깨는 결함은 발견되지 않았다.

## R3 결함 해소표

| R3 major | source 확인 | artifact 확인 | staging·render 확인 | 판정 |
|---|---|---|---|---|
| `Actor logits`가 출력 tensor가 아니라 별도 trainable module로 표시됨 | `build_architecture_v3.py:219-220`의 Actor logits 세 표현이 모두 `kind="signal"`이며 `state="trainable"`이 없다. Actor head만 `kind="module", state="trainable"`이다 | 생성 HTML의 Actor logits 9개(3상태×3표현)는 전부 `class="node signal"`, 상태 배지 0개다. Actor head 3개는 `node module`+`학습 중`이다 | §10.4는 같은 logits에서 행동과 old logp가 나온다고 유지하며, 실제 360px 화면에서 Actor head는 파란 모듈, Actor logits는 주황 tensor로 렌더됐다 | **해소** |

## 앞선 라운드 해소 항목 회귀표

| 이전 결함·보호 항목 | R4 직접 확인 결과 | 판정 |
|---|---|---|
| R2: old logp가 환경 보상 뒤에 연결됨 | `Actor logits→행동`, `Actor logits→old logp`, `행동→환경→보상` 세 경로가 source와 render에서 분리돼 있다 | 회귀 없음 |
| R1: Bellman target shape 오류 | reward·`γV(s′)`·target이 모두 `[B,1]`이고 원소별 합 문면이 남아 있다 | 회귀 없음 |
| R1: Actor/Critic·GAE·PPO 입력선 단절 | `h→두 head`, `reward+value→GAE`, `new/old logp+advantage→PPO loss`, `value+target→value loss`가 유지됐다 | 회귀 없음 |
| R1: RLHF/DPO loss 입력선 단절 | RLHF의 reward·두 logp와 DPO의 policy/reference pair logp가 각 loss에 합류한다 | 회귀 없음 |
| R1: 모바일 대형 빈 패널 | 높이 강제 JS가 없고 27건에서 상태 높이 변화·범례 뒤 공백·내부 scroll이 모두 0이다 | 회귀 없음 |
| R1: §10.4·§10.5 분량 초과 | §10.4 14.328분, §10.5 14.195분으로 15분 이내다 | 회귀 없음 |
| §10.5 구형 RLHF visual 정보 보존 | 구형 자산은 staging에서만 unplace됐고 HTML·index entry가 남아 있다. 생성·채점·PPO·KL 정보는 본문과 신규 RLHF lane에 보존된다 | 보존 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- R4의 변경 범위는 `build_architecture_v3.py:219-220`과 재생성된 `actor-critic-architecture.html`이다. staging §10.4 해설은 R3 문면을 그대로 유지한다.
- `Actor head`는 trainable module이고 `Actor logits`는 그 출력 tensor라는 역할을 source·class·색·상태 배지·설명 문면이 같은 방식으로 말한다.
- Actor logits를 행동과 old logp 분기에서 다시 노출하는 두 상자는 각각 “현재 정책의 출력 tensor”, “같은 출력 tensor”라고 적혀 있어 새 모듈이 아니라 동일 데이터의 재노출임이 화면에 드러난다.
- canonical `concept.json`, visualization `index.json`, frontend mirror, `notes.md`, 기존 tracked visual은 바뀌지 않았다. index는 17 items다.
- Critic·Policy·RLHF/DPO 신규 자산과 §10.2·§10.3·§10.5 staging에는 R4 변경이 없다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표 도달 여부)

기존 collapse는 추가·삭제·이동되지 않았다. §10.4의 음수 advantage 계산을 열지 않아도 module→tensor→행동/old logp의 계보, 환경 reward, GAE, PPO/value loss의 입력과 업데이트 소유권을 주 흐름에서 읽을 수 있다. §10.5의 RLHF/DPO 비교도 collapse 밖에 있다. 접힘 통독만으로 각 절의 학습 목표에 도달한다.

## 하류 인용 보존 확인

§10.2 value function, §10.4 PPO 연산 순서, §10.5 reward model/RLHF/DPO 경계, §10.6의 앞 절 회수 문면은 모두 남아 있다. 사라진 문장을 부르는 하류 인용은 없다. §10.5에서 unplace된 `rlhf-pipeline-states`의 `1. 생성`, `2. 채점`, `3. PPO 업데이트`, `4. KL 비교`는 본문과 신규 RLHF lane의 생성→Reward model/reference LM→PPO+KL→policy update에 보존된다.

## 반응형·상태 전환 실측

실제 Chrome에서 4개 자산 9개 상태를 360·768·1200px로 전환해 총 27건을 계측했다.

| 자산 | 상태 수 | body 높이 360 / 768 / 1200 | 가로 overflow | 내부 scroll | 상태 높이 변화 | 범례 뒤 공백 | 활성 panel |
|---|---:|---:|---:|---:|---:|---:|---:|
| Critic | 2 | 1332 / 730 / 730px | 0 | 0 | 0 | 0px | 항상 1 |
| Policy | 2 | 1134 / 518 / 503px | 0 | 0 | 0 | 0px | 항상 1 |
| Actor–Critic | 3 | 2251 / 1400 / 1202px | 0 | 0 | 0 | 0px | 항상 1 |
| RLHF/DPO | 2 | 1844 / 965 / 917px | 0 | 0 | 0 | 0px | 항상 1 |

각 클릭에서 `aria-pressed`가 선택 label 하나로 이동했고 활성 panel은 항상 1개였다. 브라우저 console error는 0건이다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓**: 재발 없음. module/tensor 역할과 old logp·reward 계보가 본문·그림에서 일치한다.
2. **목록 판본 어긋남**: 재발 없음. 9개 상태 label과 visual 해설 label이 일치한다.
3. **인용 문자열 화면 부재**: 재발 없음. source·staging이 부르는 Actor head/logits/행동/old logp/환경/보상이 실제 렌더에 보인다.
4. **결론 변수 미노출**: 재발 없음. Critic·Policy·Actor–Critic·RLHF/DPO의 판단 입력이 각 merge에 노출된다.
5. **공백·잘림·내부 스크롤**: 재발 없음. 27건에서 overflow·내부 scroll·상태 점프·범례 뒤 공백이 0이다.
6. **같은 문자열의 색 충돌**: R3 결함 해소. Policy logits와 Actor logits가 모두 주황 signal 문법을 쓴다.
7. **무출처 빈도·최상급 단정**: 신규 재발 없음.
8. **근거 없는 순서 주장**: 재발 없음. policy output과 환경 output의 두 계보가 분리돼 있다.
9. **자산 간 상호작용**: 신규 4개 6쌍과 같은 절 기존 자산 9쌍, 총 15쌍을 재대조했다. logits 색·타입을 포함해 shape·fixture·trainable/frozen·loss 소유권의 충돌이 없다.
10. **“반영됨”과 실제 불일치**: 재발 없음. 저자의 source·artifact·render·분량·mathcheck·결정론 보고가 직접 검사와 일치한다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- 360px Actor 자료는 body 높이 2251px로 길다. 그러나 내부 scroll·잘림·빈 패널 없이 세 lane이 연속 배치되고, 이번 변경이 만든 회귀는 아니다.
- 모든 상태에서 전체 토폴로지를 유지하고 focus outline만 이동하므로 이후 lane이 첫 상태부터 보인다. 비교형 구조 안내로는 작동하며 앞 라운드보다 악화되지 않았다.
- §10.3~§10.5 main-flow 문자는 권장 5,000자를 조금 넘지만 visual·cell 고정비를 포함한 직접 계산은 각각 14.317·14.328·14.195분으로 예산 안이다.

## 자가신고 9건에 대한 판단

1. **Actor head만 trainable module로 유지**: source·artifact·render에서 사실.
2. **Actor logits 세 표현을 signal로 변경하고 상태 배지 제거**: 3상태 전체의 HTML 9개 노드에서 사실.
3. **Actor logits를 같은 출력 tensor라고 명시**: source·render에서 사실.
4. **Policy logits와 주황 signal 문법 일치**: 실제 화면과 class에서 사실.
5. **행동/old logp 두 분기와 독립 환경 reward 경로 보존**: 사실.
6. **GAE·PPO/value loss·Critic/RLHF/DPO 해결 사항 보존**: 사실.
7. **§10.4 해설 461자와 15분 이내 분량 유지**: 사실. 직접 계산은 14.328분이다.
8. **canonical/index/frontend/notes/기존 14 HTML 무변경**: git diff와 index 17 items에서 사실.
9. **mathcheck 4/4·JSON 4/4·결정론 4/4·반응형 공백 미재발**: 직접 재실행과 27건 브라우저 계측에서 사실.

## 잘 된 점 (되돌리지 말 것)

- Actor head=학습 가능한 모듈, Actor logits=흐르는 signal tensor라는 색·class·배지·문면의 일치.
- 같은 Actor logits에서 행동과 old logp가 갈라지고 환경은 reward만 반환하는 올바른 rollout 계보.
- Bellman target의 `[B,1]` shape와 원소별 합 문면.
- 공유 encoder의 두 head 분기, reward·value→GAE, 새·옛 logp·advantage→PPO loss, value·target→value loss 연결과 업데이트 소유권.
- RLHF의 reward·두 logp→PPO+KL, DPO의 두 pair logp→DPO loss 경로와 frozen 모듈 구분.
- 높이 강제 없이 동일 토폴로지·focus 이동을 사용해 27건 모두 overflow·내부 scroll·상태 점프·빈 패널을 0으로 유지한 반응형 설계.
- §10.4·§10.5를 15분 이내로 유지하면서 기존 계산·collapse·경계 문면을 보존한 점.
- §10.5 구형 RLHF visual을 삭제하지 않고 staging에서만 unplace하며 핵심 정보를 신규 비교도와 본문에 보존한 점.
- 신규 4개만 쓰는 생성기 경계, mathcheck 4/4, 결정론 4/4, 기존 자산·index 비접촉.
