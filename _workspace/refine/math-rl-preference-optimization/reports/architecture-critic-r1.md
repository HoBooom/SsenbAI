# 10장 모델 구조 시각자료 개선 — 독립 검증 Round 1

## 판정: FAIL

네 자료의 핵심 주제 선택과 학습 모듈/고정 모듈 구분은 유효하지만, 화면이 가르치려는 텐서 shape 한 곳이 실제 연산과 다르고, Actor–Critic 및 RLHF/DPO의 입력·손실·업데이트 경로가 선으로 이어지지 않는다. 실제 360px 렌더에서는 상태 높이를 최대값으로 고정한 결과 240~418px의 빈 패널이 생겼다. 이 세 항목은 각각 shape 오개념, 구조 관계의 오독, 시각적 학습 흐름 단절을 만들므로 현재 개선본을 확정본에 병합할 수 없다.

## 이전 확정본 보호 항목 확인표

| 직전 확정본의 통과 항목 | 직접 확인 결과 | 판정 |
|---|---|---|
| §10.2의 전진 0.8·정지 0.2·γ=0.9 fixture 및 0.72 갱신 | canonical과 staging의 해당 블록이 동일하다 | 보존 |
| §10.4의 ratio → advantage → 곱 → clip → min 설명과 음수 advantage collapse | 기존 text·formula·collapse·code가 동일하고 visual 1개만 추가됐다 | 보존 |
| §10.5의 reward model/RLHF/DPO 경계 | 기존 경계 문면과 기존 `rlhf-pipeline-states`가 동일하다 | 보존 |
| §10.6의 MDP→value→policy gradient→Actor-Critic/PPO→RLHF/DPO 회수 | 이번 변경 범위 밖이며 canonical 그대로다 | 보존 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 대조군은 HEAD와 byte 차이가 없는 canonical `_workspace/content/math/rl-preference-optimization/concept.json`의 §10.2~§10.5이다.
- staging 4개를 canonical section 객체와 전량 diff한 결과, 각 절에 신규 visual 블록 1개만 삽입됐다. section id/title/citations, 기존 text/formula/collapse/code/visual 블록은 바뀌지 않았다.
- 삽입 위치는 §10.2 flow 23 `critic-bellman-target-flow`, §10.3 flow 12 `policy-network-feedback`, §10.4 flow 10 `actor-critic-architecture`, §10.5 flow 23 `rlhf-vs-dpo-update-paths`이다.
- 신규 HTML 4개와 전용 `src/build_architecture_v3.py`가 추가됐다. canonical index·notes·frontend mirror는 수정되지 않았다. index 미등록은 leader 병합 전 staging 조건이므로 반려 사유로 삼지 않았다.
- 전용 생성기를 임시 디렉터리에서 실행한 산출물 4개는 현재 HTML과 4/4 byte-identical이었다. 기존 14개 HTML을 호출하거나 index를 쓰는 경로도 소스에 없다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표 도달 여부)

이번 변경은 collapse를 추가·삭제·이동하지 않았다. §10.4의 기존 `두 번째 계산 — advantage가 음수일 때도 clip이 필요한 이유`를 닫고 읽어도 actor/critic의 역할, advantage의 의미, PPO의 확률비·clip·min 결론은 주 흐름에 남는다. 신규 visual 해설도 collapse 밖의 주 흐름에 있어 접힌 내용을 전제로 하지 않는다. 접힘 통독 계약은 보존됐다.

## 하류 인용 보존 확인

기존 문장은 하나도 삭제되지 않았다. §10.4의 “10.2절에서 배운 value function”, §10.5의 reward model/RLHF/DPO 경계, §10.6의 앞 절 회수 문면을 직접 대조했고 모두 남아 있다. 신규 자료를 전제로 뒤 절이 바뀐 곳도 없다. 하류 인용 손실은 없다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓**: 재발. `critic-bellman-target-flow`는 `r [B]`와 `V(s′) [B,1]`을 더해 target `[B,1]`이 된다고 표시하지만 일반 tensor broadcasting 결과는 `[B,B]`이다.
2. **목록 판본 어긋남**: 재발 없음. 신규 9개 상태의 버튼 label과 visual 해설의 `**[label]**`은 9/9 verbatim 일치한다.
3. **인용 문자열 화면 부재**: 학습을 깨는 재발 없음. `stop-gradient`는 화면에서 `stopgrad`·“기울기 중단”으로 표현돼 exact 문자열은 다르지만 의미는 노출된다.
4. **결론 변수 미노출**: 재발. Actor–Critic의 GAE에는 critic value 입력선이 없고, DPO loss에는 정책 LM과 기준 LM의 두 출력이 함께 들어오는 선이 없다. 결론을 가르는 입력 관계가 화면에서 추적되지 않는다.
5. **공백·잘림·내부 스크롤**: 재발. 360px 실제 렌더에서 가로 overflow는 4/4 자료 전 상태 0이었으나, `critic` 예측 418px, `actor-critic` advantage 240px, `DPO` 298px의 패널 하단 공백이 실측됐다. critic과 actor 자료는 상태 간 전체 높이도 각각 6px 변했다.
6. **같은 문자열의 색 충돌**: 재발 없음. 신규 4개 자료에서 trainable=primary, frozen=faint dashed, signal=orange, loss/update=accent 문법이 일관된다.
7. **무출처 빈도·최상급 단정**: 신규 문면에서 학습을 깨는 재발 없음.
8. **근거 없는 순서 주장**: 재발 없음. rollout→advantage→PPO 및 RLHF/DPO 비교 순서는 알고리즘 인과와 맞는다.
9. **자산 간 상호작용**: 신규 4개끼리 6쌍, 각 신규 자료와 같은 절 기존 자료 사이 9쌍, 총 15쌍을 대조했다. 색·용어·fixture 결론의 직접 충돌은 없고 구조도→기존 계산 자료의 역할 구분도 성립한다. 다만 새 구조도 자체의 끊긴 연결은 아래 필수 결함이다.
10. **“반영됨”과 실제 불일치**: 재발. 4/4 mathcheck와 byte 결정론 주장은 사실이지만, 저자의 “360px에서 상태 높이를 맞춘다”는 구현은 240~418px 공백을 만들었고, “gradient/update는 accent 점선 역방향”이라는 주장은 실제 노드 간 연결이 아닌 분리된 짧은 점선 설명선으로 렌더된다.

## 아쉬운 점

### [심각도: major] Bellman target의 shape가 실제 tensor 연산과 다릅니다
- Where: `src/build_architecture_v3.py:185-188`, `critic-bellman-target-flow`의 `2. 목표·갱신`
- What falls short: 화면은 보상 `r [B]`와 다음 가치 `V(s′) [B,1]`을 더해 TD target `[B,1]`을 만든다고 표시한다. PyTorch/NumPy식 broadcasting에서는 `[B] + [B,1]`이 `[B,B]`가 된다. 화면과 staging 해설에는 이 차원을 맞추는 연산이 없다.
- Why it matters: 학습자는 shape 배지를 실제 코드로 옮겼을 때 배치별 scalar target이 아니라 배치끼리 섞인 행렬을 만들고도, 그림대로 구현했다고 믿게 된다. 이번 자료가 명시적으로 가르치려는 “tensor 의미” 자체가 틀어진다.

### [심각도: major] Actor–Critic의 분기와 GAE 입력 관계가 화면에서 끊깁니다
- Where: `src/build_architecture_v3.py:210-215`, `actor-critic-architecture` 전 상태
- What falls short: 실제 360px 화면에서 공유 encoder 아래 Actor/Critic 분기는 별도 상자로 놓이지만 encoder에서 두 head로 가는 선이 없다. advantage 상태는 `r→GAE→Â`와 별도로 `Critic V→return target`만 보여, critic value가 GAE에 들어오는 연결이 없다. PPO update 상태도 현재/옛 정책 출력과 advantage가 PPO loss에 합류하는 선이 없다.
- Why it matters: 학습자는 “공유 표현에서 두 head가 갈라진다”, “reward와 value가 함께 advantage를 만든다”, “새·옛 정책 비율에 advantage를 곱한다”는 세 관계를 구조에서 읽을 수 없다. 본문이 말한 소유권을 상자 위치로 추측해야 하므로 실제 모델 구조를 이해시키려는 개선 목표가 무너진다.

### [심각도: major] RLHF/DPO 비교에서 loss의 입력 경로가 화면상 성립하지 않습니다
- Where: `src/build_architecture_v3.py:224-227`, `rlhf-vs-dpo-update-paths`의 RLHF·DPO 상태
- What falls short: RLHF 상태는 생성 답변에서 reward model·기준 LM으로 이어지는 선과 두 출력에서 PPO+KL로 합류하는 선이 없다. DPO 상태는 선호쌍이 정책 LM에만 연결되고 기준 LM 입력은 끊겨 있으며, 정책 LM 출력도 DPO loss에 연결되지 않는다. 화면상 유일한 loss 입력선은 기준 LM→DPO loss처럼 읽힌다.
- Why it matters: “RLHF는 scalar reward와 PPO를 거치고 DPO는 두 모델의 chosen/rejected log-prob를 비교한다”는 핵심 차이를 상자 이름으로 암기하게 되고, 데이터가 어디에서 만들어져 어느 loss로 들어가는지 판단할 수 없다. 특히 DPO loss가 정책·기준 두 상대 log-prob를 함께 사용한다는 핵심을 반대로 오독할 수 있다.

### [심각도: major] 상태 높이 고정이 모바일에서 대형 빈 패널을 만듭니다
- Where: `src/build_architecture_v3.py:44-45,153-157`; 360px 렌더의 critic `1. 예측`, actor-critic `2. advantage`, `DPO`
- What falls short: 가장 긴 상태의 `scrollHeight`를 모든 상태의 `min-height`로 설정한다. 실제 Chrome 360px에서 마지막 범례 아래 빈 공간이 각각 418px, 240px, 298px였다. 가로 overflow는 없지만, 짧은 상태의 실제 도형이 패널 상단에 몰리고 화면 절반가량이 비었다.
- Why it matters: 상태를 전환할수록 관계를 비교해야 하는 학습자가 도식의 끝과 해설을 멀리 떨어뜨려 읽게 된다. 모바일에서 한 자료가 불필요하게 여러 화면을 차지해 시각자료가 설명의 리듬을 끊고, 빈 공간을 다음 단계로 오인할 가능성도 생긴다.

### [심각도: major] 시각자료 고정비를 더한 두 절이 분량 예산을 넘습니다
- Where: staging §10.4·§10.5 및 `architecture-author-r1.md` 분량 표
- What falls short: 직전 확정본의 §10.4 약 13.0분, §10.5 약 14.7분에 각각 visual 1분과 해설 829/600분, 651/600분이 그대로 더해져 약 15.4분과 16.8분이 된다. 기존 중복을 삭제하거나 접지 않았다는 자가신고와 일치한다.
- Why it matters: 특히 §10.5는 기존 visual 3개와 code 1개의 고정비가 이미 5.5분인데 네 번째 자료가 추가됐다. 중학생 수준에서 다시 시작하는 학습자는 reward model→RLHF→DPO의 새 경계를 이해하기 전에 한 절의 비교 자료를 연속 처리해야 해, 10~15분짜리 작은 강의라는 완결 단위가 깨진다.

## 남은 관찰 (PASS 사유 아님)

- `policy-network-feedback`의 순전파와 `-R log π(a|s)` 의미는 정확하며 reward를 미분 대상이 아닌 가중치로 설명한다. 다만 빨간 점선은 loss와 정책망을 실제로 잇지 않는 짧은 설명선이라, 위의 공통 구조 연결 결함과 같은 시각 문법 한계가 있다.
- 네 HTML은 `mathcheck.py` 4/4 PASS이고, 외부 URL·토큰 밖 hex를 넣은 변이본은 기대대로 FAIL했다. 그러나 `role="img"`를 제거한 변이본은 PASS해, mathcheck 통과만으로 ARIA를 보증할 수는 없다. 현재 원본의 role/aria-label/aria-pressed는 소스와 브라우저에서 직접 확인했다.
- 실제 브라우저 검증은 Chrome 360×900에서 신규 4개·9상태를 수행했다. 태블릿·데스크톱은 소스의 breakpoint를 읽었지만 별도 실측하지 않았으므로 렌더 확인 범위는 360px로 한정한다.

## 자가신고 14건에 대한 판단

1. **P0/P1 신규 4개 생성**: 사실.
2. **canonical concept/index/frontend/notes 미수정, staging에만 배치**: 사실.
3. **전용 생성기가 신규 4개만 생성하고 index writer를 호출하지 않음**: 사실.
4. **critic이 stop-gradient target과 예측 critic의 update 대상을 보여 줌**: 부분 사실. update 문면은 맞지만 reward shape가 틀리고 target의 `V(s′)` 계산 모듈 및 실제 역전파 연결이 보이지 않는다.
5. **policy가 reward 비미분·정책 확률 update를 보여 줌**: 의미는 사실. forward shape와 loss 문면은 맞는다.
6. **actor/critic 두 loss·old policy frozen·공유 encoder update를 보여 줌**: 문면과 상태 표시는 사실이나, 화면의 연결선이 그 관계를 구성하지 못한다.
7. **RLHF의 reward model/PPO/KL과 DPO의 reward model/PPO 부재 및 train/frozen을 보여 줌**: 모듈 존재·상태 표시는 사실이나, loss 입력 경로는 화면에서 끊긴다.
8. **공통 색·선 문법 적용**: 색과 테두리는 사실. gradient/update가 accent 점선 “역방향 경로”라는 부분은 실제 노드 연결이 아니어서 과장됐다.
9. **상태별 최대 높이 정렬**: CSS 수치상 사실이지만, 360px 대형 공백과 6px 전체 높이 변화가 있어 품질 결론은 거짓이다.
10. **배치 위치·상태 해설 label 일치**: 사실. 4개 위치와 9/9 label을 확인했다.
11. **기존 visual/section/formula/code/collapse 무변경**: 사실. 전량 diff에서 신규 블록 4개 외 변경이 없다.
12. **분량 증가 541/505/829/651자와 +1.90/+1.84/+2.38/+2.09분**: 문자 수와 산술은 사실. 최종 §10.4·§10.5가 15분을 넘는 결과를 해소하지 못했다.
13. **mathcheck 4/4·결정론 4/4·기존 14 HTML 불변**: 신규 mathcheck와 임시 재생성 byte 일치는 사실이며, 전용 생성기상 기존 HTML을 쓰지 않는다.
14. **외부 URL/랜덤/Date 0, 한글/data-en, MathML, ARIA 존재**: 현재 소스와 렌더에서 사실. 단 mathcheck가 ARIA 부재를 잡는 게이트는 아니다.

## 잘 된 점 (되돌리지 말 것)

- canonical을 직접 수정하지 않고 네 staging section에 visual 블록만 추가한 범위 제한.
- 기존 §10.2 fixture, §10.4 PPO 연산 순서와 collapse, §10.5 reward model/RLHF/DPO 경계, 기존 코드·static_output을 바이트 보존한 점.
- `policy-network-feedback`에서 `s [B,d_s] → logits [B,A] → π [B,A] → a [B] → R [B]`와 reward 비미분/정책 확률 update 의미를 함께 노출한 점.
- Actor/PPO 화면에서 trainable current actor·critic과 frozen old policy·return target을 서로 다른 테두리로 구분하고, PPO loss와 value loss의 소유권을 텍스트로 분리한 점.
- RLHF/DPO 화면에서 RLHF의 scalar reward `[B]`, token log-prob `[B,T_y]`, DPO 선호쌍 `[B,2,T_y]`, reward model/PPO의 유무를 같은 시각 문법으로 비교한 점.
- 신규 4개끼리와 기존 같은 절 자산 사이에서 색·용어·fixture 결론이 충돌하지 않는 점.
- 전용 생성기의 4/4 byte 결정론과 index·기존 자산 비접촉 경계.
