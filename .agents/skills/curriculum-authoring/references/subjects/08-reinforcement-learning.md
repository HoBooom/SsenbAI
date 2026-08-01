# Subject Guide ⑧: Reinforcement Learning (subject.v1)

Read before authoring. Common specs: SKILL.md §5 + `docs/content-schema.md`.

## Goal & reader
Internalizing the "learn from reward" paradigm. **The principle-weight exception subject** — scratch (numpy gridworld) IS the practice body; the "deterministic concepts only" scratch rule is explicitly relaxed here.

## Stack profile
- Practice: `numpy` (gridworld — principle and centerpiece) · `gymnasium` (environment-interface entry level).
- Principle cells (owned): **Q-learning update · Bellman backup · ε-greedy** — exceptionally allowed subject-wide.
- Tabs banned. Execution fully STATIC.

## Cells
Q-table update step assembly: `Q[s,a] += α(r + γ·max Q[s'] − Q[s,a])` — term order and discount position are the problem · episode-loop assembly (observe → ε-greedy action → reward → update → termination check) · gymnasium env loop (`reset → step → done`).

## Outputs
Episode-return logs = stream (rising tendency, realistic range) · Q-table = table · **policy-arrow visualization reuses the frames mechanism** (episode/policy states via buttons — individual frames committed, no GIF, source .py committed).

## Distractor veins (medium)
`max` replaced by current-policy action (Q-learning↔SARSA confusion) · discount γ misplaced · greedy-only without exploration · bootstrapping from terminal states.

## Assessment points
`data_eval_judgment`: reward-design traps (reward hacking via shortcut rewards), return-curve reading. `pipeline_judgment`: exploration/exploitation trade-offs, risks of real-world deployment without a simulator.

## Production Lens
None.

## Graph links
Expectation/convergence → math (probability). Function approximation (DQN intro) → ④.

## Rejection causes
Q-learning/SARSA confusion in an answer (critical) · frames-rule violations (GIF, uncommitted source) · stacks heavier than gymnasium (SB3 etc. — outside the enum).

## Timing
Post-v1 branch. Diagnostic-tag coverage constraint applies.
