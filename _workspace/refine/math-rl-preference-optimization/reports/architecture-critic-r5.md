# 10장 모델 구조 시각자료 개선 — 독립 검증 Round 5

## 판정: PASS

R4에서 남은 관찰이었던 “버튼을 눌러도 세 단계 전체가 계속 보이는 3-lane 강조형 구조”는 해소됐다. 공식 학습 앱을 새 탭에서 hard reload한 뒤 360·768·1200px × 3상태를 다시 전환한 결과, 화면에는 매번 완결 패널 하나만 렌더됐고 활성 payload는 rollout `15 nodes / 1 lane`, advantage `7 / 1`, PPO update `7 / 1`로 실제로 달랐다. 다른 단계의 미래 lane preview는 9건 모두 0이었다. 360px rollout은 공식 앱의 실제 iframe 폭 297px에서 1406px로, 같은 조건의 직전 2468px보다 43.0% 짧아졌다. 상단과 하단을 직접 캡처해 보상까지 이어지는 한 경로가 텍스트 충돌·잘림·빈 패널 없이 완결됨을 확인했다.

rollout·advantage·update의 보호 계약, `Actor head` 모듈과 `Actor logits` 신호의 역할 구분, staging 첫 문장, 결정론, mathcheck, 비대상 3개 자산 해시에도 회귀가 없다. 이번 변경이 새로 만든 학습 방해 결함은 발견되지 않았다.

## R4 남은 관찰 해소표

| R4 남은 관찰 | R5 직접 확인 | 판정 |
|---|---|---|
| 360px Actor 자료가 3-lane 전체를 보여 2251px로 길었음 | 공식 앱 like-for-like 측정에서 기존 iframe 2468px → rollout 1406px, advantage 684px, PPO update 962px. 각 상태는 1 lane만 렌더됨 | **해소** |
| 모든 버튼에서 전체 토폴로지가 남고 focus outline만 이동함 | 버튼별 활성 node 제목이 `15/7/7`로 달랐고, 활성 panel은 항상 1개, 다른 단계 preview는 0개였다 | **해소** |
| Actor head와 Actor logits 역할을 보호해야 함 | Actor head만 파란 trainable module이고 Actor logits 세 표현은 주황 signal tensor이며 상태 배지가 없다 | **보존** |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- `build_architecture_v3.py`의 종전 `topology(focus)`가 사라지고 `rollout`, `advantage`, `update`가 서로 다른 완결 subgraph로 구성됐다. 공통 `write_asset()`은 세 panel을 보유하되 `.panel.on` 하나만 표시하고, 클릭 시 `aria-pressed`와 활성 panel을 함께 바꾼다.
- rollout은 `상태→공유 encoder→Actor/Critic 분기`, `Actor head→Actor logits`, 동일 logits의 `행동/옛 log π_old` 분기, `행동→환경→보상`만 포함한다.
- advantage는 `보상+Critic V→GAE→advantage/return target`만 포함한다.
- PPO update는 `new/old logp+advantage→PPO clipped loss→Actor head/공유 encoder`와 `Critic V+return target→value loss→Critic head/공유 encoder`만 포함한다. old logp와 return target의 고정 표기가 남아 있다.
- 생성 artifact의 활성 payload는 rollout `15 nodes / 1 lane`, advantage `7 / 1`, update `7 / 1`이다. 각 활성 panel에서 다른 단계의 핵심 node/lane은 노출되지 않았다.
- §10.4 staging visual 해설 첫 문장은 `버튼을 누르면 해당 단계의 완결 패널로 교체됩니다.`로 바뀌었다. 세 해설 label과 실제 버튼 label `1. rollout`·`2. advantage`·`3. PPO update`가 일치한다.
- BRIEF와 notes에는 기존 높이, 보호 관계, 상태별 storyboard, 관찰 후 판단, 실제 렌더 결과가 기록됐다.
- 비대상 신규 자산 3개는 byte 단위로 바뀌지 않았다. 대상 artifact SHA-256은 `1fb8ab562cb47e7fd357ffdfb7b3ced20a5b5df2f00a5254680e3e115a6f930a`다.
- 루트 통합 뒤 canonical body와 공식 앱에도 staging의 새 첫 문장이 반영됐다. hard reload snapshot에서 새 문장은 존재하고 종전 `같은 구조에서 읽을 경로만 파랗게 강조합니다`는 존재하지 않았다.

## 접힘 통독 검사

collapse를 열지 않는 경로로 §10.4를 처음부터 읽었다. Actor/Critic의 역할과 advantage 정의, 상태별 완결 구조도, PPO가 필요한 이유, clipping 공식과 부호별 해석이 모두 main flow에 남아 있다. 구조도 아래 설명만으로도 세 버튼의 순서와 각 단계의 입력·출력·업데이트 소유권을 회수할 수 있다. 접힘 안의 음수 advantage 계산을 읽지 않아도 학습 목표에 도달한다.

## 하류 인용 보존 확인

- 구조도 뒤 PPO 본문은 새·옛 정책 확률비와 advantage를 그대로 사용하며, rollout에서 저장한 old logp와 advantage panel의 출력을 정상적으로 이어받는다.
- §10.5의 RLHF/DPO 비교는 PPO·KL·policy/reference logp 경계를 그대로 회수한다. §10.6의 앞 절 회수 문면도 끊기지 않았다.
- hard reload된 공식 앱에는 사라진 “세 lane 전체 강조” 설명이 남아 있지 않았다. 사라진 문장을 부르는 하류 인용도 발견되지 않았다.

## 반응형·상태 전환 실측

공식 앱 `http://127.0.0.1:3013/lessons/math.rl-preference-optimization/s/4`을 새 탭에서 hard reload한 뒤 측정했다. 표의 값은 바깥 문서가 실제로 배정한 iframe 높이다.

| 앱 viewport | 실제 iframe 폭 | rollout | advantage | PPO update | 직전 세 상태 공통 | rollout 감소 |
|---:|---:|---:|---:|---:|---:|---:|
| 360px | 297px | 1406px | 684px | 962px | 2468px | 43.0% |
| 768px | 645px | 772px | 464px | 578px | 1470px | 47.5% |
| 1200px | 772px | 716px | 464px | 566px | 1402px | 48.9% |

- 9회 모두 버튼 `aria-pressed`는 정확히 하나만 `true`, `.panel.on`은 1개였다. 상태별 `role="img"`의 aria-label도 rollout·advantage·PPO update 설명으로 각각 바뀌었다.
- 상태별 node/lane 수는 모든 폭에서 `15/1`, `7/1`, `7/1`로 동일했고 미래 단계 preview는 모두 0이었다.
- 1→2→3→1 전환 뒤 rollout 높이는 360/768/1200에서 각각 1406/772/716px로 정확히 복귀했다. 상태 전환이 누적 DOM이나 높이 잔여물을 만들지 않았다.
- 바깥 문서의 `scrollWidth`와 `clientWidth`는 360/768/1200에서 각각 `345=345`, `753=753`, `1185=1185`로 가로 overflow가 0이었다.
- 360px rollout 상단·하단, 360px PPO update, 768px PPO update, 1200px rollout을 실제 캡처로 읽었다. 텍스트 충돌, 노드 잘림, 내부 스크롤, 범례 뒤 대형 공백은 보이지 않았다. 360px rollout 하단에는 `행동→환경→보상 r_t`가 끝까지 나타났다.
- 360px rollout 1406px은 저자 standalone 360px 측정 1327px보다 79px 길다. 공식 앱에서는 padding 뒤 실제 iframe 폭이 297px이므로 추가 줄바꿈이 생긴 결과다. 같은 공식 앱 조건의 직전 2468px 대비로는 1062px 줄었고, 한 경로의 인과 완결성을 해치지 않는다.
- 앱 origin의 console error는 0건이었다. 관찰된 warning은 브라우저 extension content script에서만 발생했다.

## 보호 계약 재검사

| 계약 | source·artifact·actual render 확인 | 판정 |
|---|---|---|
| 공유 encoder 뒤 Actor/Critic 분기 | rollout panel에 두 branch가 동시에 존재 | 보존 |
| Actor head 모듈 vs Actor logits 신호 | Actor head만 `module + 학습 중`; Actor logits는 `signal`, 상태 배지 없음 | 보존 |
| 같은 logits→행동/old logp | 두 branch가 같은 `Actor logits`를 재노출하고 두 번째는 `동일한 출력 tensor`라고 명시 | 보존 |
| 행동→환경→보상 | 360px 하단 actual render에서 보상까지 완결 | 보존 |
| reward+Critic V→GAE | advantage panel의 두 입력 합류선과 GAE 출력 존재 | 보존 |
| GAE→advantage/return target | Actor 신호와 Critic 목표의 두 출력, return target 고정 표기 존재 | 보존 |
| new/old logp+advantage→PPO loss | 세 입력과 Actor/shared encoder 업데이트 피드백 존재 | 보존 |
| V+return target→value loss | 두 입력과 Critic/shared encoder 업데이트 피드백 존재 | 보존 |
| old/return 고정 | 두 노드 모두 dashed frozen 문법과 `고정` 배지 유지 | 보존 |

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓**: 없음. 세 단계 설명과 활성 패널의 입력·출력이 일치한다.
2. **목록 판본 어긋남**: 없음. source, artifact, staging, official render의 세 label이 일치한다.
3. **인용 문자열 화면 부재**: 없음. 본문이 부르는 Actor logits, Critic V, GAE, advantage, return target, 두 loss가 해당 상태 actual render에 존재한다.
4. **결론 변수 미노출**: 없음. 각 단계의 판단에 필요한 입력과 출력이 활성 패널 안에서 닫힌다.
5. **공백·잘림·내부 스크롤**: 없음. 9개 조합의 높이가 상태별로 수축했고 대표 캡처에서 잘림·충돌·대형 공백이 없었다.
6. **같은 문자열의 색 충돌**: 없음. Actor logits와 policy logits는 주황 signal, Actor head는 파란 module 문법을 유지한다.
7. **무출처 빈도·최상급 단정**: 이번 변경에 새 수치 주장이나 최상급이 추가되지 않았다.
8. **근거 없는 순서 주장**: 없음. rollout→advantage→update의 순서는 저장되는 old logp/reward/value와 뒤 단계 입력선으로 증명된다.
9. **자산 간 상호작용**: 신규 구조 자산 4개의 6쌍과 §10.4 기존 advantage·clipping 자산과 변경 자산의 2쌍을 재대조했다. shape, signal 색, trainable/frozen, loss 소유권 충돌이 없다.
10. **“반영됨”과 실제 불일치**: 없음. hard reload official render, source, artifact, staging, canonical 첫 문장, 해시와 검증 명령이 보고와 일치한다.

## 아쉬운 점

학습을 실제로 방해하는 새 결함은 없다.

## 남은 관찰 (PASS 사유 아님)

- 구현은 세 panel HTML을 모두 보유하고 `.on` 하나만 `display:block`으로 렌더한다. 따라서 “active DOM payload가 상태마다 다르다”는 저자 표현은 맞지만, 클릭마다 전체 DOM을 새로 생성하는 방식은 아니다. 학습자 화면에는 한 완결 패널만 보이고 비활성 panel은 접근성 snapshot에도 나타나지 않아 이번 사용자 결함을 재현하지 않는다.
- 360px rollout은 세 상태 중 가장 길다. 다만 길이는 미래 단계를 미리 보여서 생긴 것이 아니라 shared encoder의 두 head 분기, 동일 logits fan-out, 환경 보상까지 한 번에 보존한 결과이며, 상·하단 actual render에서 인과 경로가 끊기지 않았다.

## 자가신고 10건에 대한 판단

1. **버튼이 강조 모드가 아니라 상태별 완결 패널을 표시**: 사실. 활성 panel 1개와 서로 다른 `15/7/7` node payload로 확인했다.
2. **rollout 포함·제외 관계**: 사실. encoder/head/logits/action/old logp/environment/reward가 있고 GAE·loss는 활성 payload에 없다.
3. **advantage 포함·제외 관계**: 사실. reward/value→GAE→advantage/return만 있고 encoder·환경·loss는 활성 payload에 없다.
4. **PPO update 포함·제외 관계**: 사실. 두 loss와 업데이트 소유권만 있고 rollout·환경·GAE는 활성 payload에 없다.
5. **staging 첫 문장과 버튼 label 동기화**: 사실. hard reload official body에서도 종전 강조 문장은 사라졌다.
6. **standalone 높이 1327/646/887, 714/462/564, 700/462/403 및 41.0~71.3% 감소**: 저자 측정 조건과 source 구조에 일관된다. 독립 판정에는 더 엄격한 공식 앱 실제 폭의 9개 수치와 like-for-like 기존값을 사용했고 같은 개선 방향을 확인했다.
7. **가로 overflow·텍스트 충돌·잘림 없음**: 공식 앱 9개 조합의 page overflow 0과 대표 actual 캡처에서 사실.
8. **R4 보호 관계·비대상 자산 보존**: 사실. Actor head/logits·old logp 계보·GAE·두 loss·Bellman/RLHF/DPO 계약이 남아 있고 비대상 SHA 3개가 일치한다.
9. **대상 단일 생성 결정론·mathcheck·JSON·py_compile·diff-check**: 직접 재확인했다. 대상 SHA는 두 번 동일했고 mathcheck `1/1`, `jq empty`, `py_compile`, `git diff --check`가 통과했다.
10. **랜덤·시간·외부 네트워크 의존성 없음**: source와 생성 artifact에서 `Math.random`, `Date.now`, `new Date`, 외부 `http(s)://` 참조가 없다.

## 잘 된 점 (되돌리지 말 것)

- 한 버튼에 한 단계의 완결 subgraph만 보여 주는 상태 교체와 활성 panel 1개 계약.
- rollout `15/1`, advantage `7/1`, update `7/1`의 payload 경계와 미래 lane preview 0.
- 360px에서도 글자를 새로 축소하지 않고 중복 토폴로지를 제거해 높이를 낮춘 점.
- Actor head=학습 가능한 모듈, Actor logits=흐르는 signal tensor라는 색·class·배지·문면의 일치.
- 같은 Actor logits에서 행동과 old logp가 갈라지고 환경은 reward를 반환하는 올바른 rollout 계보.
- reward·value→GAE→advantage/return target, 두 loss의 입력 합류선과 Actor/Critic/shared encoder 업데이트 소유권.
- old logp와 return target의 frozen 문법.
- native button, 단일 `aria-pressed=true`, 상태별 `role=img` aria-label, 1→2→3→1 높이 복귀.
- staging·canonical·official render의 “완결 패널로 교체” 문면 일치.
- 대상 단일 생성 결정론, mathcheck 통과, 비대상 3개 자산 SHA 보존.
