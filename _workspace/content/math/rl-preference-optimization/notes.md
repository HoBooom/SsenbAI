# 저작 노트 — math.rl-preference-optimization (개념 전용 레슨, 신규)

- **개념 전용 레슨**(content-schema §3): notebook.json·binds_cells 미사용. 섹션 6개는 curriculum.json의 sub_topics를 그대로 승격(id 케밥, title 동일).
- **신규 저작**: 레거시 body_md 없이 처음부터 `body.flow` [시각→설명] 표준으로 저작(math-track.md).

## 6/6 섹션 완료 (2026-07-07)

- **§1 mdp-state-action-reward(8블록)**: 상태·행동·보상·마르코프 성질, MDP=$(S,A,P,R,\gamma)$. 게임/로봇/LLM alignment(§5 예고) 공통 틀. 코드↔`env.step(action)` gym 인터페이스 대응. **frames `mdp-transition-states`**(2상태: before/after — s→a→r→s' 순환).
- **§2 value-function-and-bellman-equation(8블록)**: $V(s)$=기대 할인 수익률, Bellman $V(s)=R(s)+\gamma\sum P(s'|s)V(s')$ ↔ value iteration 반복 갱신. 체스/바둑 국면 평가, §4 critic 예고. **frames `value-iteration-convergence-states`**(3상태: iter0/iter-mid/iter-converged, 5상태 체인 MDP 수렴).
- **§3 policy-gradient(8블록)**: $\pi_\theta(a|s)$, "보상은 미분 불가" 퍼즐 → log-derivative trick $\nabla_\theta J=E[R\nabla_\theta\log\pi_\theta]$. REINFORCE. **frames `policy-shift-states`**(2상태: before(0.50/0.50)/after(0.91/0.09) — 1-스텝 밴딧 실측).
- **§4 actor-critic-and-ppo(9블록)**: critic=value function이 baseline 제공(§3 분산 문제 해결), advantage $\hat A=Q-V$, PPO clipped objective. **frames `ppo-clipping-states`**(2상태: no-clip(무한 증가)/clip(1.2에서 평평)).
- **§5 reward-model-and-rlhf-dpo(9블록)**: Bradley-Terry $P(A\succ B)=\sigma(r(A)-r(B))$ + cross-entropy(정보이론 챕터 재사용), RLHF=reward model+PPO+KL penalty, DPO=손실 하나로 압축. ChatGPT/Claude 실제 정렬 방법 명시. **frames `preference-probability-states`**(2상태: close(gap0.2→P0.55)/clear(gap3.0→P0.95)).
- **§6 ai-link-game-to-llm-alignment(6블록, 종합)**: 1~5절 인용 회수, 바둑/게임 AI(가치망+정책망)·로봇 제어(연속 행동공간)·LLM alignment(RLHF/DPO)가 "보상 신호로 정책 개선"이라는 공통 뼈대임을 조망. 시각자료 미부착(종합 섹션 원칙).

모든 code 블록 static_output은 실제 python3 실행 결과와 바이트 일치 확인(§3은 표본 대신 결정론 기대 그래디언트로 재현, viz는 별도 표본추출 렌더 — 두 경로 모두 명시). 프론트 미러 동기화는 sync-viz-assets.py로 완료 예정.

## 가독성 리듬 표준 확산 적용 (2026-07-09, math-track §2b readability v1)

챕터1(data-representation) 파일럿에서 확정한 가독성 리듬 표준을 6개 섹션 전체에 확산. **visual/formula/code 자산은 바이트 보존**(자산 지문 6/6 섹션 일치 — 위치 재배치만, 필드 무변경). text(산문) 블록만 재구성: 도입 훅 콜아웃 추가 + `### 소제목` 독립 블록 분할 + `> **한 줄 정리**` 콜아웃 추가. 훅 추가분만큼 중복 정리(예: §1 말미 "기억할 한 문장" → 정리 콜아웃으로 이관, §1 도입 "상상해" 마커 → 예시 서술로 완화). 소제목/콜아웃은 모두 독립 text 블록(산문 블록 `###`/`>` 혼입 0건).

섹션별 요약(훅 O + 소제목 / 정리 콜아웃 / 비유):
- **§1 mdp-state-action-reward** (8→17블록): 소제목5(상태·행동·보상 / 마르코프 성질 / 하나의 틀 / 수학 튜플 vs env.step / 할인율 γ), 정리2, 비유1(체스판=마르코프 성질, 1:1 대응).
- **§2 value-function-and-bellman-equation** (8→17): 소제목5(value function / 게임 AI의 심장 / Bellman / 자기참조 등식 vs 반복 갱신 / critic 신경망), 정리2, 비유0(심장·나침반은 짧은 관용 표현).
- **§3 policy-gradient** (8→17): 소제목5(정책 / 미분 안 되는 보상 퍼즐 / log-derivative trick / 수학은 기대값 코드는 두 줄 / REINFORCE와 분산), 정리2, 비유0.
- **§4 actor-critic-and-ppo** (9→17): 소제목5(높은 분산 / critic·advantage / PPO / clip vs clamp / 실무 ε=0.2), 정리2, 비유1(배우·비평가 극장, 1:1 대응).
- **§5 reward-model-and-rlhf-dpo** (9→18): 소제목5(쌍 비교 / Bradley-Terry / reward model 학습 / RLHF / DPO·실무), 정리2, 비유0(채점관은 짧은 관용).
- **§6 ai-link-game-to-llm-alignment** (6→13, 종합): 소제목5(지나온 길 / 무대1 바둑·게임 / 무대2 로봇 / 무대3 LLM 정렬 / 하나의 엔진), 정리1(종합 섹션 0~1 원칙), 비유0.

자체 검증(python3): 자산 지문 6/6 일치, 훅 6/6, 소제목 섹션당 5(2~5 범위), 정리 콜아웃 2(종합 §6은 1), 산문 `###`/`>` 혼입 0건, 비유 마커 섹션당 ≤1, JSON 파싱 정상.

## 2026-07-18 §1~§6 개선본 이관 (ssenbai_학습자료)

사용자 개선본 md(10.1~10.6) 기준으로 6개 섹션 flow 전면 재저작(conversion-spec 계약 준수). 섹션 id·title·`body.katex`·`body.citations` 유지. 기존 index.json 엔트리 5개 보존(그중 `mdp-transition-states`·`policy-shift-states`·`preference-probability-states` 3개는 새 flow가 참조하지 않아 자동 미노출), 신규 12개 frames 엔트리 추가.

### 섹션별 콘텐츠 축 ①~⑤

- **§1 mdp-state-action-reward(31블록)**: ①도입·상태/행동/보상 소제목 ②훅+"실제 AI" 소제목(게임/로봇/LLM) ③"실제 AI" 소제목에서 수학 $P(s'\mid s,a)$ ↔ `env.step(action)` 대응 ④할인 보상 손 계산 code 1 ⑤보상 설계 난점·관측 한계(흔한 오해).
- **§2 value-function-and-bellman-equation(33블록)**: ①즉시 보상 부족→value 정의 ②훅+critic 소제목(바둑/로봇/PPO) ③자기참조 등식 ↔ 반복 갱신 코드("critic 등장"·code explanation) ④value iteration 손 예시 code 1 ⑤표 불가능→신경망 critic 근사(실무 장면).
- **§3 policy-gradient(34블록)**: ①정책=확률 함수→log-derivative trick ②훅+"실제 AI 사용 장면"(로봇 연속 행동/RLHF) ③"수학은 기대값, 코드는 표본 평균" 소제목 + `loss = -log_prob * reward` 부호 관례 ④기대 그래디언트 REINFORCE code 1 ⑤탐색·분산 실무 유의(흔한 오해).
- **§4 actor-critic-and-ppo(35블록)**: ①분산 문제→advantage→PPO clip ②훅+"실제 AI 사용 장면"(로봇 안전/RLHF 안정화) ③수식 $\operatorname{clip}$ ↔ 코드 `clip()`/`min()` 대응(code explanation) ④clip 손 계산 code 1 ⑤$\epsilon=0.2$ 관행·정책 붕괴 방지 실무 서술.
- **§5 reward-model-and-rlhf-dpo(36블록)**: ①쌍 비교→Bradley-Terry→RLHF→DPO ②훅(ChatGPT/Claude 후학습) ③수식 $\sigma$·$-\log P$ ↔ `math.exp`/`math.log` 대응 ④선호 확률·손실 code 1 ⑤고객지원 챗봇 정렬 시나리오+보상 해킹.
- **§6 ai-link-game-to-llm-alignment(34블록, 종합)**: ①~② 챕터 회수+훅 ③해당 없음(코드 0 — 서사·연결 섹션, 억지 코드화 금지) ④코드 0(동일 사유) ⑤"문제를 만났을 때 던질 질문"(상태·행동·보상·안정화 장치 체크리스트). 한 줄 정리 2개는 md 원문 그대로 유지(§2b '종합 0~1' 권고보다 md 정본 우선 — 검수 판단 요청).

### viz별 설계(난점→표현→상태 구성)

1. **mdp-step-cycle-states**(§1, 4상태, 신규): 난점 = s→a→r→s'가 한 경험으로 묶이는 흐름이 글로는 조각남 → 격자 미로 + 우측 순환 도식 이중 표현, 상태별로 해당 단계만 블루 강조. 상태: 관측/선택/이동·보상(r=0)/반복(s'→s).
2. **mdp-five-pieces**(§1, 1상태, 신규): 난점 = 추상 튜플 기호와 실제 문제 요소의 대응 → 중앙 튜플 + 5상자에 미로·바둑·챗봇 예시(영문 ASCII) 연결 구조도.
3. **value-iteration-convergence-states**(§2, 3상태, **재사용**): md 설계 메모(다섯 칸 직선 길·초기 0/중간/수렴 3프레임)와 기존 프레임(5상태 체인, iter0/8/80, goal=10.00)이 상태 수·내용 모두 일치 — 프레임 3장을 Read로 열어 확인 후 재사용 판정.
4. **bellman-backup-states**(§2, 4상태, 신규): 난점 = "역방향 전파" 리듬 → 본문 코드와 동일한 2상태 MDP를 실제 반복해 갱신 1~4회 막대 + ×0.9 화살표 + prev 점선. 값(1/1.9/2.71/3.439, A는 한 박자 늦게)이 code static_output과 결속.
5. **action-prob-shift-states**(§3, 3상태, 신규): md 메모는 0.5→0.7→0.9 3프레임 — 기존 `policy-shift-states`는 2상태(0.50→0.91)라 상태 수 불일치로 재사용 불가, 본문 code와 동일한 기대 그래디언트 갱신을 이어 돌려 step 0/5/20(0.50/0.72/0.92 실측) 렌더(본문 정본 원칙).
6. **pg-formula-code-map**(§3, 1상태, 신규): 난점 = $\mathbb{E}[R\nabla\log\pi]$와 `grad += p[a]*reward[a]*(onehot-p)`의 대응 단절 → 3쌍 박스 대응표(기대값/보상/log-확률 기울기).
7. **advantage-baseline-states**(§4, 3상태, 신규): 난점 = advantage가 절대 점수라는 오해 → 동일 return 8 막대에 기준선만 5/9로 바꿔 +3/−1 대비. 음수는 ORANGE(DESIGN.md 대비강조 허용색).
8. **ppo-clipping-states**(§4, 2상태, **재사용**): md 메모(클리핑 유/무 2프레임, 1.2 이후 평평)와 기존 프레임 완전 일치 — Read 확인 후 재사용.
9. **pairwise-preference-flow**(§5, 1상태, 신규): 난점 = 선호 데이터의 단위가 점수가 아닌 비교라는 것 → prompt→A/B→human judge→(x, chosen, rejected) 흐름도.
10. **sigmoid-preference-states**(§5, 3상태, 신규): md 메모는 차이 0/1/3 → 0.5/0.731/0.953 3프레임 — 기존 `preference-probability-states`(0.2/3.0 2상태)와 상태 수·수치 불일치로 재사용 불가, 본문 손 예시(차이 1→0.731)와 결속되게 신규 렌더.
11. **rlhf-pipeline-states**(§5, 4상태, 신규): 난점 = RLHF가 손실 하나가 아니라 부품 파이프라인 → 전 부품 상시 표시 + 상태별(생성/채점/PPO/KL) 강조.
12. **rl-concept-map**(§6, 1상태, 신규): 챕터 개념 지도 — 5정거장 2행 스네이크(가로 1행은 과도한 배너 비율이라 2:1로 조정).
13. **game-ai-policy-value-states**(§6, 3상태, 신규): 바둑판+정책망(후보 수 확률 막대)/가치망(승률 점수)/승패 피드백 3상태.
14. **llm-alignment-loop-states**(§6, 4상태, 신규): LLM 정렬을 MDP 네 자리(상태=문맥/행동=토큰/보상=선호/업데이트=PPO·DPO)로 강조 순회.

전 프레임 Read 자가 검수 완료(한글 유입 0, 잘림·라벨 불일치 수정 반복 후 최종 통과). 다중 상태 viz는 전부 고정 캔버스 1280×720(bbox_inches 미사용 — 파일럿 학습 사항 §6.1), 단일 상태 4종만 recenter+tight(실측 비율로 aspect_ratio: mdp-five-pieces 3:2, rl-concept-map 2:1, 나머지 16:9).

### code static_output 재검증 (tools/viz/.venv/bin/python, 문자 단위 대조)

- §1 할인 보상: `0.9` PASS
- §2 value 반복: `[0. 1.] … [3.095 4.095]` PASS
- §3 REINFORCE 기대 그래디언트: PASS — **md 원문과 불일치 수정**: md는 `2 [0.599 0.401]`, `3 [0.645 0.355]`였으나 실제 실행은 `2 [0.598 0.402]`, `3 [0.643 0.357]` → 실측값으로 기재(spec §2.8).
- §4 PPO clip: `0.7 0.7 … 1.5 1.2` PASS
- §5 선호 확률·손실: `0.731 0.313` PASS

### md 원문과 달리한 점

- §3 코드 출력 실측 수정(위).
- §3 `loss = -log_prob * reward` 단독 코드 블록: 실행 불가 단편(변수 미정의)이라 code 블록 대신 산문 인라인 코드로 유지(static_output 실측 원칙과 충돌 회피).
- §1 md의 기호 나열 문단(“여기서 $S$는…”), §2 value 정의·Bellman 기호 문단, §4 advantage·clip 기호 문단, §5 Bradley-Terry 기호 문단, §6 공통 공식 기호 문단 → formula 블록 `vars[]`로 흡수(중복 제거, spec §2.7).
- §3 시각자료 메모의 0.7/0.9는 본문 코드 갱신 규칙 실측값 0.72/0.92로 렌더(본문 정본, spec §6.6).
- 학습목표 산문 → 불릿 변환(무손실, spec §6.3). §4 개선본 md의 "10.2절에서 배운"과 원문 "앞 절이 아니라 10.2절에서" 중 전자를 채택(중간 진입 자립성).
- citations 기존 값 유지 — 내용상 어긋남 없음(§5 Bradley-Terry·DPO·InstructGPT 모두 본문과 부합).

## 2026-07-19 "스스로 확인하기" 섹션 폐지

사용자 결정. 개선본 이관 때 md에서 따라온 `### 스스로 확인하기`(자가 점검 질문 목록)를 전 섹션에서 제거했다. 소제목 블록 + 질문 목록 블록 + 앞선 구분선을 함께 지워 구분선 중복 없이 [본문 → 흔한 오해 → 마무리] 리듬을 유지한다. 개념 본문은 읽기 흐름 중심으로 두고, 확인 문항은 별도 assessment(문항 뱅크) 소관으로 분리한다는 방침.

## 2026-08-01 개선 Round 1 — staging 본문 + 노출 frames 14건 HTML 이관

- canonical concept.json은 수정하지 않고 _workspace/refine/math-rl-preference-optimization/sections/의 6개 staging 파일에서만 개선했다.
- §10.2는 5상태 chain의 결론을 가르는 fixture(전진 $0.8$, 정지 $0.2$, 목표 보상 $1$, $\\gamma=0.9$)와 두 번째 갱신 $V(s_3)=0.72$를 주 흐름과 화면 양쪽에 노출했다.
- §10.4는 확률비 → advantage → 곱 → clip → min의 연산 순서를 주 흐름에서 풀고, 음수 advantage의 두 번째 계산만 구체적 제목의 collapse로 분리했다.
- §10.5는 reward model=채점 모델, RLHF=reward model+PPO 파이프라인, DPO=선호 쌍 직접 정책 손실로 입출력 경계를 분리했다.
- §10.6은 공통 목표와 동일 알고리즘을 구분했다. AlphaGo류는 정책망·가치망·MCTS, LLM은 RLHF 또는 DPO 경로이며 DPO를 actor-critic과 동일시하지 않는다.
- 기존 코드 5개는 코드·주석·설명·static_output을 바이트 보존했고, 재실행 출력 5/5 일치했다.

### 시각자료 설계-우선 4질문과 경로

| viz | 막히는 지점 | 비교·변화 | 관찰 | 관찰 뒤 판단 | 경로 |
|---|---|---|---|---|---|
| mdp-step-cycle-states | 한 경험의 네 요소가 흩어짐 | s→a→r→s′ 4상태 | 현재 단계만 강조 | 다음 상태가 새 상태가 됨 | A |
| mdp-five-pieces | 튜플 기호가 실제 문제와 분리됨 | S/A/P/R/γ 대응 | 다섯 역할과 예시 | 새 문제의 다섯 칸을 채움 | A |
| value-iteration-convergence-states | 수렴값의 근거 fixture가 안 보임 | iteration 0/8/80 | 전진 0.8·정지 0.2와 막대 성장 | 값을 독립 검산 | C |
| bellman-backup-states | 역방향 전파의 한 박자 차이 | 갱신 1~4 | G가 먼저, A가 뒤따름 | 옛 다음 상태 값 사용을 판단 | C |
| action-prob-shift-states | gradient를 값 예측으로 오해 | step 0/5/20 | 확률 질량이 A로 이동 | 정책 분포를 바꾼다고 판단 | C |
| pg-formula-code-map | 수식과 코드의 대응 단절 | 세 항 1:1 대응 | E·R·log-gradient의 코드 자리 | 수식을 코드로 번역 | A |
| advantage-baseline-states | 8점을 절대 평가로 오해 | 기준선 없음/5/9 | 같은 8이 +3/-1 | 기준선 대비 신호 판단 | C |
| ppo-clipping-states | clip과 min의 효과가 압축됨 | clip 없음/있음 | 1.2 뒤 평평 | 추가 변화의 이득 0 판단 | C |
| pairwise-preference-flow | 선호 데이터를 절대점수로 오해 | A/B 비교 | chosen/rejected만 남음 | 학습 데이터 단위 판단 | A |
| sigmoid-preference-states | 점수와 확률을 같은 값으로 오해 | gap 0/1/3 | 0.500/0.731/0.953 | 차이가 확률을 정함 | C |
| rlhf-pipeline-states | reward model과 RLHF를 동일시 | 생성/채점/PPO/KL | 채점기는 한 부품 | 전체 파이프라인 경계 판단 | A |
| rl-concept-map | 모든 방법을 단일 사슬로 오해 | 공통 질문 뒤 분기 | 환경 RL과 LLM 경로 분리 | 문제에 맞는 경로 선택 | A |
| game-ai-policy-value-states | AlphaGo를 PPO actor-critic과 동일시 | 정책망/가치망/학습 | MCTS 포함 경계 | 역할 유사성과 알고리즘 동일성을 구분 | A |
| llm-alignment-loop-states | DPO에도 명시적 보상이 있다고 오해 | 상태/행동/보상/업데이트 | RLHF와 DPO가 업데이트에서 분기 | DPO=직접 선호 손실 판단 | A |

### 이관 불변식과 검증

- 노출 14건만 interactive + .html로 전환했고 숨김 레거시 3건은 frames로 유지했다. index id 17개, 항목 순서, 노출 자산별 상태 id·수·순서는 불변이다.
- 기존 14개 frame source와 WebP 37장은 삭제·수정하지 않았다. 재현 소스 src/build_v3.py는 플롯 6건을 mplsvg, 도식 8건을 직접 HTML로 생성한다.
- 전 HTML은 MathML, data-en/L(), ARIA, --viz-* 토큰, 결정론 fixture를 사용한다. backend/.venv/bin/python tools/viz/mathcheck.py ... 14/14 PASS.
- 생성기를 다시 실행한 전후 HTML 14개+index SHA-256이 일치했다. 실제 Chromium 360px에서 14/14 가로 overflow 0, 모든 상태 높이 점프 0을 확인했다.

## 2026-08-01 모델 구조 시각자료 개선 — 최종 검수 PASS

- 신규 `critic-bellman-target-flow`는 $r$, $V(s')$, TD target을 모두 `[B,1]`로 맞추고 stop-gradient 목표와 critic 업데이트를 분리합니다.
- 신규 `policy-network-feedback`은 상태→logits→확률→행동→보상과 $-R\log\pi$의 정책 업데이트를 연결합니다.
- 신규 `actor-critic-architecture`는 공유 encoder의 Actor/Critic 분기, GAE, PPO/value loss와 old policy 고정을 보여 줍니다. Actor logits는 trainable module이 아닌 주황 tensor signal입니다.
- 신규 `rlhf-vs-dpo-update-paths`는 RLHF의 reward·policy/reference log-prob→PPO+KL과 DPO의 두 pair log-prob→직접 loss를 비교합니다. 중복 `rlhf-pipeline-states`는 본문 flow에서만 미노출하고 자산·index는 보존했습니다.
- §10.2~§10.5는 모두 표준식 15분 이내이며, 360/768/1200px 27개 상태에서 overflow·내부 scroll·높이 점프·빈 패널·console error 0을 확인했습니다.
- 저작자 R4↔독립 검증자 R4에서 최종 PASS, 사람 검수 전 `in_review` 상태를 유지합니다.

## 2026-08-02 §10.5 엄격 실제 렌더 재검수

- `rlhf-vs-dpo-update-paths`는 두 전체 경로를 한 판에 쌓고 비활성 경로까지 남기던 방식에서, 상태별로 현재 방법의 완전한 경로 하나만 보여 주는 비교로 바꿨습니다.
- RLHF의 reward `[B]`, policy/reference log-prob `[B,T_y]`, PPO+KL과 DPO의 chosen/rejected·pair log-prob `[B,2,T_y]`, direct loss, policy-only update를 모두 보존합니다.
- 보호: RLHF와 DPO를 회색 비활성 모듈까지 동시에 쌓아 정보 계층과 높이를 다시 악화시키지 않습니다.

## 2026-08-02 §10.4 상태별 독립 subgraph 재설계

- **목표**: `1. rollout`·`2. advantage`·`3. PPO update` 버튼은 그대로 두고, 현재 상태의 완결된 subgraph만 렌더합니다. 기존처럼 세 lane을 매 panel에 복제하고 outline만 바꾸지 않습니다.
- **기준선**: 실제 headless Chrome iframe 측정에서 모든 상태가 29 nodes·3 lanes를 포함했습니다. 문서 높이는 360px 2249px, 768px 1400px, 1200px 1202px였습니다. 미래 단계 DOM 제거를 높이·인지부하 개선의 직접 레버로 삼습니다.
- **보호 계약**: rollout의 shared encoder→Actor/Critic·동일 logits→action/old logp·action→environment→reward, advantage의 reward/value→GAE→advantage/return, update의 두 loss 입력·업데이트 소유권과 old logp fixed를 유지합니다. Actor head만 trainable module이며 Actor logits는 orange signal tensor입니다.
- **경로**: 수치 플롯이 아니라 tensor와 모듈 소유권의 자유 배치가 핵심이므로 경로 A 자체완결 HTML을 유지합니다. 상태는 3개의 이산 버튼이며 연속 조작은 없습니다.

### 설계-우선 4문항

1. **난점 스캔** — 선택하지 않은 두 단계가 그대로 보여 현재 단계의 경계와 연결을 찾기 어렵고, 모바일에서 불필요한 장거리 스크롤이 생깁니다.
2. **표현 선택 + 근거** — 상태마다 필요한 박스와 실선만 가진 독립 panel로 교체합니다. 구조 관계를 읽는 자료이므로 박스-화살표가 맞고, 축소 글씨·회색 preview·빈 높이 보정은 쓰지 않습니다.
3. **스토리보드** — `[1. rollout]`은 모델 분기와 rollout buffer의 세 값, `[2. advantage]`는 GAE의 두 입력·두 출력, `[3. PPO update]`는 actor/critic loss와 각 업데이트 대상만 보여 줍니다. §10.4 visual 블록 바로 아래 해설도 같은 세 문단으로 대응합니다.
4. **관찰 뒤의 결정** — 학습자는 rollout에서 tensor 출처를, advantage에서 GAE의 입출력을, update에서 학습되는 모듈과 고정 비교값을 각각 판단할 수 있습니다.

### 실제 렌더 결과

- panel DOM: rollout `15 nodes / 1 lane`, advantage `7 / 1`, PPO update `7 / 1`. 세 상태 모두 필수 관계 누락 0, 다른 단계 node/lane preview 0입니다.
- 문서 높이 before→after: 360px `2249→1327/646/887`, 768px `1400→714/462/564`, 1200px `1202→700/462/403`(rollout/advantage/PPO update). 9개 조합 모두 가로 overflow 0입니다.
- 대표 실제 캡처에서 360px rollout의 병렬 Actor/Critic·동일 logits 분기, 768px 두 loss update, 1200px GAE 두 출력의 텍스트 충돌·잘림·내부 scroll이 없음을 확인했습니다. 글자 크기를 줄이는 CSS는 추가하지 않았습니다.
