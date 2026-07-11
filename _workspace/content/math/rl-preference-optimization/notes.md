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
