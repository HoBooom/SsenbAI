# 개선 브리프 — math.rl-preference-optimization (챕터 10)

## 대상과 목표
- 대상: 수학 배경을 중학생 수준부터 다시 설명해야 하지만 AI 엔지니어를 희망하는 대학생.
- 6개 섹션을 작은 강의로 보고 도입 훅 → 직관 → 정의·공식 → 판단·활용 → 구체적 AI 연결 → 마무리의 완결성을 검증·개선한다.
- 수식은 기호·연산 순서·결과의 의미를 본문에서 먼저 설명한다. 긴 유도·두 번째 계산·경계 사례만 구체적 제목의 접기에 둔다. 접기를 열지 않아도 핵심 목표에 도달해야 한다.
- 코드가 있으면 학습 포인트를 설명하는 주석과 실제 `static_output`을 점검하고, 그래프·표가 결과 이해에 필요하면 typed output 또는 본문 시각자료로 연결한다.

## 2026-08-01 추가 목표 — 실제 모델 구조를 눈으로 읽기
- 정책망(actor)·가치망(critic)·환경·PPO objective의 연결을 입력/출력과 tensor 의미까지 포함한 구조도로 보여 준다.
- RLHF와 DPO는 데이터 수집, 생성, 선호 채점, 업데이트 대상이 서로 어떻게 다른지 동일한 시각 문법으로 비교한다.
- 그림을 본 학습자는 “현재 업데이트되는 모델이 무엇이며, 보상·advantage·선호쌍이 어디에서 만들어져 어디로 되돌아가는가”를 판단할 수 있어야 한다.
- 기존 확률·클리핑 플롯을 무조건 늘리지 않고, 구조 난점을 해결하는 자료만 추가·교체한다.
- 공통 시각 문법: 관측/데이터=`paper·ink`, 학습 모듈=`primary`, advantage·reward·중간표현=`orange`, 행동·답변·판단=`accent`, gradient/update=`accent` 점선 역방향. shape 배지는 batch·time·action 축을 숨기지 않는다.

## 시각자료 규율
- 각 자료가 무엇을 관찰시키고 어떤 판단을 남기는지 재정의한다. 장식성 자료는 보호하지 않는다.
- 360px·태블릿·데스크톱에서 과도한 빈 공간, 잘림, 내부/외부 스크롤, 상태별 높이 변화가 없어야 한다.
- 콘텐츠 폭에 맞게 실제 도형이 캔버스를 사용하며, 공백을 없애기 위해 라벨을 압착하거나 관계를 왜곡하지 않는다.
- 플롯은 mplsvg, 3D는 공간 격자·원근과 단일 재생/일시정지·리셋 규약, 행렬·파이프라인은 직접 HTML을 사용한다.
- 상태 2~4개, 상태 라벨과 해설 문단 일치, 전 상태 MathML·ARIA·수치·본문 정합, `mathcheck` 통과.

## 보호·작업 규율
- `_workspace/content/math/rl-preference-optimization/notes.md`의 검수 반영분, section id/title, fixture, 하류 인용 앵커를 보존한다.
- 개선은 `_workspace/refine/math-rl-preference-optimization/sections/`에서 수행하고 canonical 병합은 리더만 한다.
- 다른 챕터와 frontend mirror를 수정하지 않는다. 공유 파일을 되돌리거나 전체 재직렬화하지 않는다.
- 검증자는 수정법을 제시하지 않고 위치·현상·학습상 문제의 인과만 기록한다.

## 결함 게이트
- 개념 정확성, 접근성, 왜 배우는지, AI 사용 지점, 기승전결, 앞뒤 연결, 분량 10~15분, 접힘 통독, 본문↔수식↔코드↔시각자료 정합.
- 시각자료의 목적 전달, 화면 점유율, 축·격자·공간감, 모바일 overflow, 고정 높이 잘림, 상태 전환·레이아웃 점프, 접근성.
## 2026-08-02 엄격 렌더 재검수 — 10.5

- 사용자 확정 목표: `rlhf-vs-dpo-update-paths`의 과밀·중복·과도한 세로 길이를 해소해 한 상태에서 현재 방법의 핵심 경로만 읽게 한다.
- 보호 항목: RLHF의 policy LM·reward model·reference LM·PPO+KL과 scalar reward/token log-prob shape, DPO의 chosen/rejected pair·policy/reference pair log-prob·직접 DPO loss, 학습/고정 모듈과 policy LM 업데이트 대상.
- 현재 772px 학습 pane 높이 약 967px를 기준선으로 삼는다. 회색으로 다른 방법 전체를 동시에 남기는 방식은 정보량 감소로 보지 않는다.
- visual 수·section id/title·본문의 RLHF/DPO 경계는 유지한다.
- 렌더 게이트: 360/772/1200px 실제 캡처에서 경로 교차·텍스트 충돌·내부 스크롤 없이 입력→모듈→손실→업데이트가 한눈에 읽혀야 한다.

## 2026-08-02 추가 목표 — §10.4 버튼별 실제 패널 교체

- 사용자 확정 목표: `actor-critic-architecture`의 `1. rollout`·`2. advantage`·`3. PPO update` 버튼은 유지하되, 버튼마다 해당 단계의 완결 subgraph 하나만 DOM에 표시한다. 세 단계를 모두 쌓고 윤곽만 바꾸는 reading mode는 폐기한다.
- 실제 기준선: headless Chrome iframe에서 세 상태 모두 29 nodes·3 lanes였고 문서 높이는 360px에서 2249px, 768px에서 1400px, 1200px에서 1202px였다. 상태별 미래 lane을 제거해 각 폭의 실제 높이를 유의미하게 낮춘다.
- 보호 관계: rollout의 shared encoder→Actor/Critic, 같은 Actor logits→action/old logp, action→environment→reward; advantage의 reward+value→GAE→advantage/return target; PPO update의 new/old logp+advantage→PPO loss→Actor/shared encoder와 value+return target→value loss→Critic/shared encoder. old policy/logp는 고정이고 Actor head는 학습 모듈, Actor logits는 signal tensor다.
- 생성 범위: `build_actor_critic()`만 단일 호출해 `actor-critic-architecture.html` 하나만 재생성한다. 공용 `__main__`의 4개 생성 계약은 바꾸지 않고, 다른 세 신규 자산의 SHA-256을 전후 대조한다.

### design-first 4문항

1. **난점 스캔** — 버튼을 바꿔도 세 단계가 모두 남아 있어 현재 단계의 시작·끝을 찾기 어렵고, 특히 360px에서 미래 단계가 2,000px가 넘는 스크롤을 만든다.
2. **표현 선택과 근거** — 자유 배치 모델 흐름이므로 경로 A 박스-화살표를 유지하되, 상태마다 필요한 입력→연산→출력·업데이트만 담은 서로 다른 panel DOM으로 교체한다. 작은 글씨나 흐리게 남긴 preview로 높이를 줄이지 않는다.
3. **스토리보드** — rollout은 역할 분기와 데이터 수집, advantage는 GAE의 두 입력과 두 출력, PPO update는 두 loss의 입력과 업데이트 소유권만 각각 보여 준다. 버튼은 임의 순서로 점프·복귀하며 다른 단계의 답을 미리 노출하지 않는다.
4. **관찰 뒤의 결정** — 학습자는 각 버튼에서 “지금 만들어지는 tensor는 무엇인가”, “그 tensor의 출처는 어디인가”, “어느 loss가 어느 모듈만 갱신하는가”를 한 화면 안에서 판단할 수 있어야 한다.

### 구현 후 실제 렌더 기준

- 실제 panel DOM은 rollout 15 nodes·1 lane, advantage 7 nodes·1 lane, PPO update 7 nodes·1 lane으로 서로 다르다. 각 panel에서 다른 단계의 핵심 node/lane은 0건이다.
- 문서 높이: 360px `1327 / 646 / 887`, 768px `714 / 462 / 564`, 1200px `700 / 462 / 403`(버튼 순서대로). 모든 경우 문서·panel 가로 overflow는 0이다.
