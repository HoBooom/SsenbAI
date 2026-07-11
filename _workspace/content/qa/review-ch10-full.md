# 사전 검수 — math.rl-preference-optimization (챕터10, flow 신규 6섹션)

- 검수일: 2026-07-07 · 상태: **조건부 통과(사람 검수 준비됨)** · 반려 0
- 자동 게이트: **PASS** (하드 이슈 0) · warning 1건(설계상 의도, 아래)
- 대상: lesson.json / concept.json(6섹션 전부 `body.flow`) / visualizations/index.json(frames 5종·11프레임) / notes.md

## 1. 레슨 스켈레톤 — PASS
- lesson_id `math.rl-preference-optimization` · track `math` · slug `rl-preference-optimization` 정합.
- curriculum.json tracks[0].levels[0].lessons[9] sub_topics 6개 ↔ concept 6섹션 title **1:1 순서 일치**.
  1 MDP → 2 value function/Bellman → 3 policy gradient → 4 Actor-Critic/PPO → 5 reward model/RLHF·DPO → 6 종합.

## 2. 형식 게이트(스크립트) — PASS
- 블록 type 전부 `text|visual|formula|code`. text/visual `body_md` 전부 비어있지 않음.
- 모든 `visual.viz` id가 index.json 실재. 모든 `formula.katex` 순수식($ 없음). 모든 `code` AST 파싱 성공 + explanation_md 존재.
- flow-레거시 배타 통과(body 직속 body_md/media/summary/code_illustration 없음).
- note/plain/vars.meaning 산문 속 생짜 TeX 노출 **0건**($..$ 래핑 정상).
- frames 게이트: states/default_state/webp/alt/label/source 전부 실재·정합. `.gif` **0건**.
- **warning 1**: §6(ai-link-game-to-llm-alignment) visual 블록 0개 — 종합/개관 섹션으로 notes.md에 "시각자료 미부착(종합 섹션 원칙)" 명시. math-track §2 순수 서사 섹션 허용 범위. **반려 아님, 사람 확인 항목.**

## 3. code static_output 실측(python3 바이트 비교) — 5/5 MATCH
| 섹션 | 블록 | 결과 |
|---|---|---|
| §1 mdp | corridor step + 할인수익률 | MATCH |
| §2 value | value iteration `R+γ(P@V)` | MATCH (iter80 [5.94 6.77 7.71 8.78 10.]) |
| §3 policy-gradient | 결정론 기대 그래디언트 | MATCH (step40 P(A)=0.920) |
| §4 ppo | clip objective 표 | MATCH (r≥1.5 → L_CLIP 1.20 고정) |
| §5 rlhf | Bradley-Terry + cross-entropy | MATCH (mean loss 0.272) |

### §3 두 경로(viz 표본 vs code 결정론) 설명 명확성 — PASS(명확·비오해)
- viz `policy-shift-states` after = **step30 → 0.91/0.09**(seed=0 실제 REINFORCE 표본추출, src 실행 재현 확인).
- code = **step40 → 0.920/0.080**(랜덤 없는 결정론 기대 그래디언트).
- explanation_md가 "(그림은 표본을 뽑았고, 여기선 결정론적으로 재현하려고 기대값을 그대로 썼습니다)"로 두 계산 경로를 **명시적으로 구분**하고, code 종점(0.920)을 "그림의 0.91과 거의 같은 지점"으로만 연결(같은 step이라 주장하지 않음). visual body_md도 "실제로 REINFORCE를 돌린 결과(가짜 숫자 아님)" 명기. **오해 유발 없음.**
- 저강도 사람 확인 포인트: viz 라벨이 "step 30"이고 code는 step30=0.890·step40=0.920라, 동일 라벨(step30)이 서로 다른 수치를 가리키는 지점을 아주 꼼꼼한 학습자가 잠깐 멈출 수 있음. 문구가 이를 이미 해소하나 최종 사인오프에서 표현 충분성 확인 권장.

## 4. frames 육안 검증(11프레임) — PASS
- 전부 화이트 캔버스·단일 블루(#0066cc)+ink(#1d1d1f), 한글 tofu 없음(라벨 영문/수식).
- **§1 mdp before/after**: before=격자에 A(파랑)+4방향 점선 행동, 우측 s→a→r→s' 도식 중 s만 파랑 / after=A가 goal로 이동·r=+1·회색 잔상 s, 도식 전체 파랑+repeat 화살표 파랑. body_md 서술과 정확 일치. s→a→r→s' 순환 도식 명확.
- **§2 value iteration 3상태**: iter0(전부 0.00, 회색 최종 참조막대) / iter8(1.65·2.47·3.41·4.48·5.70) / iter80(5.94·6.77·7.71·8.78·10.00, 회색과 일치). **code static_output·body_md 수치와 완전 일치**, s0<...<s4 단조 증가로 "goal 근접=고가치" 직관 전달.
- **§3 policy-shift**: 0.50/0.50 → 0.91/0.09. src 재실행 결과와 프레임 일치(frame↔source 정합).
- **§4 ppo-clipping**: no-clip 직선 무한증가 / clip 1.2에서 평평(회색 점선=원직선). code 표와 일치.
- **§5 preference**: close gap0.2→P0.550 / clear gap3.0→P0.953(본문 "0.95"와 반올림 일치). 시그모이드 곡선=ink, 강조점=blue. 팔레트 정합.

## 5. 교육 품질(quality-gates §5) — PASS
- **[시각→설명] 교차 리듬**: 5개 콘텐츠 섹션 모두 text↔visual↔formula↔code 교차. visual.body_md가 해당 프레임을 실제로 해설("위 그림에서…"). 글벽/시각벽 없음. §6만 4연속 text(종합 개관 — 각 블록이 한 단계씩 회수, 무차별 벽 아님).
- **깊이 적정(리서치 배제 확인)**: PPO clipped objective는 직관(평평 구간)만, 엄밀 유도 없음. KL penalty는 목적함수+reward hacking 동기만, KL/DPO 폐형 유도 없음. 실무·엔지니어 깊이 유지. **과잉 깊이 없음.**
- **콘텐츠 축 커버리지**: ①개념 ②AI 연결 ③수학 vs 코드 표기(§1~§5 모두 명시 단락 존재) ④code 시연 ⑤실무 활용 — notes.md 섹션별 사유와 대조 일치. 억지 적용·사유 없는 누락 없음.
- **어체**: 전 섹션 ~습니다체 통일.

## 6. 챕터 일관성 — PASS
- **§3→§4 예고-회수**: §3 말미 "vanilla PG의 높은 분산 → 다음 절 Actor-Critic이 value function을 baseline으로 써 분산 감소" 예고 → §4 서두 "§3에서 예고한 분산 문제 → critic(=value function)이 advantage=Q−V로 해결" 명시 회수. **문장 대조 정확 일치.**
- **§1→§5 LLM alignment**: §1 "마지막 절(§5)에서 RLHF/DPO" 예고 → §5 RLHF/DPO+ChatGPT/Claude 실서술. 정합.
- **§5 cross-entropy 재사용**: "정보이론 챕터에서 배운 cross-entropy 손실과 정확히 같은 구조"로 참조만, 재유도 없음. information-theory-loss에 `cross-entropy` 섹션 실재 — 중복 없음.
- **§6 종합 회수**: 1~5절을 concept sections 순서대로 정확 회수, 통합 뼈대 J(θ)=E[R(τ)]로 바둑(가치망+정책망)·로봇(연속 행동)·LLM(RLHF/DPO) 조망.

## 판정
- **반려: 0건.**
- **warning: 1건** — §6 visual 0개(종합 섹션 의도, 사람 확인).
- **사람 검수 필요 포인트**:
  1. §3 viz"step30"(0.91) vs code(step30=0.890/step40=0.920) 동일 라벨-상이 수치 지점의 문구 충분성 최종 확인(현재 명확, 저위험).
  2. §6 5-text 종합 섹션의 시각자료 부재를 최종 승인.
