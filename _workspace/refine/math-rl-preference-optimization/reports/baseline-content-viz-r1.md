# 챕터 10 기준선 독립 검증 — Round 1

## 판정: FAIL (진단 63/100)

독립 `refinement-critic`이 6개 섹션, 코드 5개, 노출 frames 14개를 전수 대조했다. 코드와 `static_output` 5/5은 실제 실행과 일치했지만, 모바일 판독성·핵심 fixture 노출·개념 경계 결함이 남았다.

## 섹션별 판정
- §10.1 68 FAIL — `mdp-step-cycle-states`는 잉크가 세로 46%만 차지하고 상태·행동·보상 라벨이 래스터 축소로 읽히지 않는다.
- §10.2 50 FAIL — value iteration의 결론을 가르는 전진 0.8/정지 0.2가 화면과 본문에 없어 수치를 검산할 수 없다.
- §10.3 73 FAIL — 확률 이동·policy gradient 코드 매핑은 보호한다. 영문 래스터와 360px 판독성은 학습 흐름을 끊는다.
- §10.4 65 FAIL — Actor/Critic/PPO 역할은 이어지지만 ratio·advantage·clip 수식의 기호와 판단 연결이 초심자에게 압축돼 있다.
- §10.5 69 FAIL — pairwise preference와 RLHF 파이프라인은 목적이 분명하나 reward model·RLHF·DPO 경계가 일부 한 흐름처럼 읽힌다.
- §10.6 49 FAIL — LLM DPO 루프와 AlphaGo actor-critic의 서로 다른 대응을 하나의 개념 사슬처럼 묶어, 무엇이 공통이고 무엇이 다른지 흐려진다.

## 시각자료 우선순위
- 치명/중대: `value-iteration-convergence-states`, `mdp-step-cycle-states`, `llm-alignment-loop-states`, `game-ai-policy-value-states`, `rl-concept-map`.
- 높은 공백·축소: `bellman-backup-states`, `action-prob-shift-states`, `advantage-baseline-states`, `rlhf-pipeline-states`.
- 목적은 보존하되 HTML로 이관: `mdp-five-pieces`, `pg-formula-code-map`, `ppo-clipping-states`, `pairwise-preference-flow`, `sigmoid-preference-states`.

360px 실제 콘텐츠 폭이 228px까지 줄어 1280px 프레임 내부 글자가 약 2~5 CSS px로 축소된다. 외곽 스크롤이 없더라도 학습자가 라벨을 읽을 수 없어 목적 전달이 성립하지 않는다.

## 잘 된 점 (되돌리지 말 것)
- 코드 5개의 결정론·주석·`static_output` 정합.
- MDP의 상태→행동→보상 순환, Bellman backup의 다음 상태 가치, PPO clipping의 안전장치라는 핵심 앵커.
- section id/title, fixture, 상태 수·순서, RLHF/DPO의 구체적 AI 연결.
