# §10.5 strict render author report — Reward model과 RLHF/DPO

- 판정: **AUTHOR PASS**
- 범위: staging의 해당 visual 설명, `rlhf-vs-dpo-update-paths.html`, 생성기 `build_architecture_v3.py`
- 정본 `concept.json`, frontend mirror, `index.json`, `notes.md`: 수정하지 않음
- 검수 방식: 로컬 HTTP의 실제 Chromium에서 360 / 772 / 1200 px, RLHF와 DPO 상태를 각각 직접 선택해 full-page capture와 DOM 치수를 확인

## 변경 결과

이전 상태 전환은 현재 경로를 강조하면서 다른 경로 전체도 회색으로 아래에 쌓아 두어, 읽지 않는 방법까지 높이와 인지 비용을 차지했습니다. 이제 버튼은 현재 방법의 **완전한 경로 하나**를 보여 줍니다. 비교는 임의 순서로 왕복할 수 있고, 한 상태 안에서는 입력→모델→신호→loss→정책 LM 업데이트가 끊기지 않습니다.

| 상태 | 772 px 이전 body/stage | 772 px 이후 body/stage | 감소 |
|---|---:|---:|---:|
| RLHF | 965 / 825 | 605 / 465 | body 360 px |
| DPO | 967 / 825 | 542 / 402 | body 425 px |

## 최종 반응형·상태 회귀

| 상태 | bodyH @360 | bodyH @772 | bodyH @1200 |
|---|---:|---:|---:|
| RLHF | 1,178 | 605 | 590 |
| DPO | 830 | 542 | 510 |

- 2개 상태 × 3개 폭 = 6개 조합에서 선택 상태와 유일한 `aria-pressed="true"`가 일치했습니다.
- 6/6 조합에서 가로 overflow 0, 내부 스크롤러 0입니다.
- 실제 capture에서 360 px DPO의 두 model branch, pair logp 병합, direct loss, policy-only feedback이 잘림 없이 보였습니다.
- 모바일 피드백은 `RM/PPO 없음`으로 압축해 한글 낱글자 고아 줄바꿈을 제거했습니다. 본문과 노드에서는 Reward model을 완전한 이름으로 설명합니다.

## 보호 항목

- section id/title, flow 32개, visual 3개, code 1개와 `static_output`을 보존했습니다.
- staging diff는 대상 visual의 `body_md` 한 필드뿐입니다. 새 렌더 동작을 정확히 설명하도록 바꿨습니다.
- RLHF: trainable policy LM, frozen reward/reference LM, answer+policy logp, reward `[B]`, policy/reference logp `[B,T_y]`, PPO+KL, policy-only update를 모두 보존했습니다.
- DPO: chosen/rejected `[B,2,T_y]`, trainable policy/frozen reference, pair logp `[B,2,T_y]`, direct DPO loss, reward model/PPO 미사용, policy-only update를 모두 보존했습니다.
- 상태 선택은 내용 생략이 아니라 두 완전한 방법 사이의 비교 전환입니다.

## 기계 검증

- `tools/viz/mathcheck.py`: 대상 1/1 PASS (전체 동시 실행은 5/5 PASS)
- 동일 target 생성 함수를 연속 2회 실행한 SHA-256이 `83da25c5…`로 일치했습니다.
- 전체 architecture generator main은 실행하지 않고 `build_rlhf_dpo()`만 호출해 비대상 asset을 재작성하지 않았습니다.

## 남은 약점

RLHF는 모바일에서 reward와 reference 두 분기, 세 신호의 loss 합류를 모두 보여 주기 때문에 bodyH 1,178 px입니다. 이 높이를 더 줄이면 shape 또는 고정/학습 상태 계약을 숨겨야 하므로 유지했습니다. 대신 772 px 이상에서는 605 px 이하이고, 모든 폭에서 내부 스크롤 없이 자연스러운 페이지 스크롤만 사용합니다.
