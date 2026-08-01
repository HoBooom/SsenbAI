# 챕터 10 개선본 독립 재검증 — Round 2

## 판정: PASS

Round 1의 유일한 반려 원인이었던 §10.6 다상태 자산 2건의 상태 전환 높이 점프가 실제 360×200 브라우저에서 모두 0px로 해소됐다. 전 상태에서 내용 잘림·가로 overflow·내부 scroll이 없었고, Round 1에서 통과한 핵심 fixture와 알고리즘 경계도 표본 렌더 및 소스 대조에서 보존됐다.

## 섹션별 점수

| 섹션 | 점수 | 판정 | 근거 |
|---|---:|---|---|
| §10.1 | 88 | PASS | 이번 변경 범위 밖이며 Round 1 통과 상태 유지 |
| §10.2 | 92 | PASS | 0.8/0.2·γ=0.9 fixture와 수렴 상태를 표본 렌더에서 재확인 |
| §10.3 | 88 | PASS | 이번 변경 범위 밖이며 Round 1 통과 상태 유지 |
| §10.4 | 92 | PASS | PPO 비율·클리핑 결론을 표본 렌더에서 재확인 |
| §10.5 | 92 | PASS | reward model·RLHF·DPO 경계 문면 보존 |
| §10.6 | 92 | PASS | 알고리즘 경계 보존, 두 다상태 자산의 상태별 높이 범위 0px |

## Round 1 반려점 해소표

| Round 1 지적 | 직접 확인 결과 | 판정 |
|---|---|---|
| `game-ai-policy-value-states`의 43px 상태 점프 | `policy/value/learn` 모두 body `407.421875px`, stage `236px`, panel `200px`; 상태 범위 0px | 해소 |
| `llm-alignment-loop-states`의 42px 상태 점프 | `state/action/reward/update` 모두 body `319.859375px`, stage `148px`, panel `112px`; 상태 범위 0px | 해소 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 생성기 `direct()`에 선택형 `panel_min_height`가 추가됐고, 게임 AI 호출에는 `200`, LLM 정렬 호출에는 `112`가 지정돼 있다.
- 생성 HTML에는 각각 `.panel.on{min-height:200px}`와 `.panel.on{min-height:112px}`가 반영돼 있다. 이 높이 규칙은 두 대상 호출에만 지정돼 있다.
- 게임 AI의 상태 ID·순서 `policy → value → learn`, LLM 정렬의 `state → action → reward → update`가 보존됐다.
- 두 자산의 표시 내용도 보존됐다. 게임 AI에는 정책 확률·가치 `0.72`·학습 보상과 MCTS 경계가, LLM 정렬에는 토큰 확률·RLHF reward model·DPO의 명시적 보상 부재·서로 다른 업데이트 경로가 전 상태에서 보였다.
- Round 1 통과 내용의 회귀 표본으로 `value-iteration-convergence-states`의 iteration 8과 `ppo-clipping-states`의 클리핑 있음 상태를 다시 렌더했다. 전자는 `전진 0.8 · 정지 0.2 · γ=0.9`와 값 `1.65/2.47/3.41/4.48/5.70`, 후자는 `0.8/1.2` 경계와 `추가 이득 0`을 그대로 표시했다.
- 네 표본 자산에 `mathcheck.py`를 다시 실행해 4/4 통과를 확인했다.

## 접힘 통독 검사

Round 2는 본문과 collapse 구조를 변경하지 않았다. §10.4의 접힘을 열지 않은 경로에서도 ratio → advantage → 곱 → clip → min과 양·음 advantage의 판단 의미가 주 흐름에 남아 있으며, Round 1의 통독 결론에 회귀가 없다.

## 하류 인용 보존 확인

§10.2의 0.8/0.2 fixture, §10.4의 value/critic 역참조, §10.5의 reward model/RLHF/DPO 경계, §10.6의 MDP → value → policy gradient → Actor-Critic/PPO → RLHF/DPO 회수 앵커를 다시 훑었다. 이번 CSS 높이 변경으로 사라진 문장이나 하류에서만 남은 잔존 인용은 없다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓**: 재발 없음. 두 변경 자산의 수치와 경계 문면이 실제 화면에 보인다.
2. **목록 판본 어긋남**: 재발 없음. 상태 ID·순서와 상태별 내용이 보존됐다.
3. **인용 문자열 화면 부재**: 재발 없음. MCTS, RLHF, DPO 및 핵심 fixture를 렌더에서 확인했다.
4. **결론 변수 미노출**: 재발 없음. 정책 확률·가치·보상과 두 LLM 업데이트 경로가 노출된다.
5. **공백·잘림·내부 스크롤**: 해소. 게임 AI 3상태와 LLM 정렬 4상태 모두 body/stage/panel의 `scrollWidth == clientWidth`, `scrollHeight == clientHeight`이며 내용 잘림도 없다.
6. **같은 문자열의 색 충돌**: 이번 변경은 패널 최소 높이에 한정되며 Round 1의 91쌍 색 의미 판정에 영향을 주는 변화가 없다.
7. **무출처 빈도·최상급 단정**: 새 문면이 없어 신규 결함 없음.
8. **근거 없는 순서 주장**: 새 문면이 없고 PPO·RLHF 단계의 기존 인과가 보존됐다.
9. **자산 간 상호작용**: 두 변경 자산의 의미·상태 순서가 유지되고, 표본 회귀 자산과 fixture·결론 충돌이 없다.
10. **반영 보고와 실제 불일치**: 핵심 주장인 상태별 높이 범위 0px와 overflow 0은 독립 실측과 일치한다. LLM body 절대 높이는 저자 보고 `320.0625px`와 독립 실측 `319.859375px`가 약 `0.20px` 다르지만, 모든 상태가 같은 높이이고 stage/panel 치수도 일치하므로 렌더 환경의 소수점 차이이며 결론 불일치가 아니다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- `action-prob-shift-states`의 `p20-a` 참조값은 정의 재유도식보다 상수에 가까워 `mathcheck` 독립성이 제한적이다. 이번 변경이 만든 결함은 아니며 표시값은 본문·코드·화면과 일치한다.
- 전체 14자산의 생성기 재실행은 산출물을 다시 쓰는 작업이라 이번 보고 전용 검증에서는 수행하지 않았다. 대신 변경 자산 2개와 회귀 표본 2개를 실제 브라우저 및 `mathcheck`로 독립 확인했다.

## 자가신고 6건에 대한 판단

1. **게임 AI 높이 점프 해소**: 사실. 3상태 body/stage/panel 높이가 각각 동일하다.
2. **LLM 정렬 높이 점프 해소**: 사실. 4상태 body/stage/panel 높이가 각각 동일하다.
3. **잘림·가로 overflow 없음**: 사실. 두 자산 전 상태에서 scroll/client 치수가 일치하고 모든 학습 문면이 보인다.
4. **수정 범위가 선택형 최소 높이와 두 호출에 한정**: 현재 생성기와 생성 HTML에서 사실로 확인했다. Round 1 시점 해시가 별도 대조군으로 보존돼 있지 않아 나머지 파일의 ‘바이트 동일’ 주장 자체를 재계산하지는 못했지만, staging 핵심 앵커와 두 회귀 표본에는 변화가 없다.
5. **Round 1 통과 내용 보존**: 사실. §10.2·§10.4 렌더 표본과 §10.5·§10.6 경계 문면을 직접 재확인했다.
6. **Round 1 측정 방식 정정**: 현재 측정은 짧은 viewport에서 body/stage/panel 실높이를 상태별로 직접 읽으며, 독립 측정도 같은 결론을 냈다.

## 잘 된 점 (되돌리지 말 것)

- 두 대상 자산에만 최소 높이를 부여해 상태 비교 기준선을 고정한 범위 제한.
- 게임 AI의 `policy/value/learn` 3상태와 LLM 정렬의 `state/action/reward/update` 4상태 순서·내용·ARIA 전환 보존.
- §10.2의 전진 0.8·정지 0.2·γ=0.9 fixture와 §10.4의 ratio → advantage → 곱 → clip → min 설명 보존.
- §10.5의 reward model/RLHF/DPO 경계와 §10.6의 AlphaGo류 MCTS/LLM 정렬 경계 보존.
- 패널 최소 높이를 적용한 뒤에도 내용 잘림·가로 overflow·내부 scroll 없이 360px에서 모든 상태를 읽을 수 있는 점.
