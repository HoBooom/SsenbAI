# 10장 모델 구조 시각자료 개선 — 저작자 Round 2

## R1 FAIL 해결표

| 독립 검증 결함 | 해결 위치 | 수정 내용과 근거 |
|---|---|---|
| Bellman target shape 오류 | `visualizations/src/build_architecture_v3.py:184-191`, staging §10.2 `critic-bellman-target-flow` | reward를 `[B]`가 아니라 **열 벡터 `[B,1]`**로 바꾸고, `γV(s′) [B,1]`과 “두 `[B,1]` 열을 원소별로 더함”이라는 합류선을 만들었습니다. TD target과 staging 해설도 `[B,1]`로 맞췄습니다. 이제 PyTorch/NumPy broadcasting으로 `[B,B]`가 생기지 않습니다. |
| Actor–Critic 분기·GAE·PPO 입력선 단절 | `build_architecture_v3.py:216-238` | 세 상태가 같은 전체 토폴로지를 공유합니다. `h [B,T,d]`를 각 branch 시작점에 다시 노출해 `h→Actor`와 `h→Critic` 실선을 만들고, `reward [B,T] + V.squeeze(-1) [B,T] → GAE`, `new logp + old logp + advantage → PPO loss`, `V + return target → value loss`를 각각 merge input 묶음과 출력 화살표로 연결했습니다. |
| RLHF/DPO loss 입력선 단절 | `build_architecture_v3.py:243-256` | RLHF는 생성 답변을 reward model과 reference LM 양쪽에 실선으로 입력하고, `reward [B] + policy logp [B,T_y] + reference logp [B,T_y] → PPO+KL loss`를 한 합류 블록으로 연결했습니다. DPO는 같은 preference pair를 policy/reference LM 양쪽에 넣고 두 pair logp가 DPO loss에 함께 들어가게 했습니다. |
| 모바일 대형 빈 패널 | CSS `build_architecture_v3.py:42-45`, 상태 전환 JS `:169-173`, 네 asset topology 함수 | R1의 `max(scrollHeight) → min-height` 측정·강제 코드를 전부 제거했습니다. 각 asset의 모든 상태는 **같은 전체 토폴로지**를 렌더하고 현재 lane만 outline으로 강조하므로, 짧은 상태를 빈 공간으로 채울 필요가 없습니다. grid는 `minmax(0,1fr)`, node는 `overflow-wrap:anywhere`, badge는 폭 제한을 둬 실제 좁은 폭에서 intrinsic overflow를 만들지 않게 했습니다. |
| §10.4·§10.5 분량 초과 | staging §10.4·§10.5 | §10.4 신규 해설을 829→469자로 줄여 약 `13.0 + 1 + 469/600 = 14.78분`으로 맞췄습니다. §10.5는 새 비교도가 기존 RLHF 4상태 파이프라인을 포함하므로 staging에서 기존 `rlhf-pipeline-states`를 노출 해제하고 신규 해설을 651→361자로 줄였습니다. 약 `14.7 − (1 + 374/600) + (1 + 361/600) = 14.68분`입니다. 기존 asset/source/index entry는 삭제·변경하지 않았습니다. |

## R1 잘 된 점·직전 확정본 보호 확인

- canonical `concept.json`, `index.json`, frontend mirror, `notes.md`는 수정하지 않았습니다.
- §10.2 전진 0.8·정지 0.2·`γ=0.9` fixture와 두 번째 갱신 `0.72`는 기존 block 그대로입니다.
- §10.4 ratio→advantage→곱→clip→min 설명, 음수 advantage collapse, 기존 formula/code/static output은 그대로입니다.
- §10.5 reward model=채점 모델, RLHF=reward+PPO+KL, DPO=선호쌍 직접 정책 loss라는 기존 경계 문면은 그대로입니다.
- `policy-network-feedback`의 `s [B,d_s] → logits [B,A] → π [B,A] → a [B] → R [B]` shape와 reward 비미분 설명을 보존했습니다. R2에서는 `R [B] + sampled-action logπ [B] → policy loss` 합류선만 보강했습니다.
- trainable=primary 실선, frozen=faint 점선, reward/advantage=orange, action/loss/update=accent의 공통 문법을 보존했습니다.
- 전용 생성기는 신규 4개만 쓰며 index·기존 14개 자산을 호출하지 않습니다.

## 상태 구조와 모바일 공백 해결 방식

R1은 상태별 내용량이 다른데 가장 긴 상태 높이를 모든 상태에 강제했습니다. R2는 높이 수치 보정이 아니라 비교 설계를 바꿨습니다.

- Critic: 두 상태 모두 예측 path, Bellman target path, TD loss path를 모두 표시하고 선택 상태의 lane만 강조합니다.
- Policy: 두 상태 모두 forward path와 policy-loss path를 표시하고 선택 lane만 강조합니다.
- Actor–Critic: 세 상태 모두 rollout, GAE, 두 loss lane을 모두 표시하고 선택 lane만 강조합니다.
- RLHF/DPO: 두 상태 모두 RLHF와 DPO lane을 함께 표시해 직접 비교하며 선택 lane만 강조합니다.

따라서 상태별 DOM 구조와 내용량이 동일하고, 빈 `min-height`가 없습니다. 로컬 headless Chrome 스크린샷에서 critic·actor·RLHF/DPO의 기본 및 지적 상태를 확인했고 대형 패널 하단 공백은 사라졌습니다. 다만 CLI Chrome은 최소 layout viewport를 500px로 고정하므로, 독립 검증자는 기존과 동일한 360px emulation에서 최종 overflow를 다시 계측해야 합니다.

## 분량 재계산

| section | R1 신규 해설 | R2 신규 해설 | 시각자료 변화 | 최종 추정 |
|---|---:|---:|---:|---:|
| §10.2 | 541자 | 374자 | +1 | 기존 +1.62분 |
| §10.3 | 505자 | 505자 | +1 | 기존 +1.84분 |
| §10.4 | 829자 | 469자 | +1 | **약 14.78분** |
| §10.5 | 651자 | 361자 | 기존 RLHF visual −1, 신규 비교 visual +1 | **약 14.68분** |

§10.5의 `rlhf-pipeline-states`는 canonical index 17 items 안에 그대로 등록돼 있고 HTML/source도 바이트 보존됩니다. staging 주 흐름에서만 unplaced 처리했으며, 새 비교도 RLHF lane에 생성→reward model/reference→PPO+KL→policy update 관계를 더 명시적으로 포함합니다.

## 검증 증거

- staging JSON 4/4 `jq empty` PASS.
- 신규 HTML 4/4 `python3 tools/viz/mathcheck.py` PASS.
- 생성기 연속 2회 실행 SHA-256 4/4 byte-identical.
- 기존 HTML 14개 SHA-256 R1 기준선 대비 14/14 byte-identical.
- canonical index items = 17, 순서·내용 미수정.
- §10.5 staging에서 `rlhf-pipeline-states` 미노출 + `rlhf-vs-dpo-update-paths` 노출 assert PASS.
- 외부 URL·랜덤·Date 없음. Korean label + `data-en`, MathML, `role="img"`, `aria-label`, `aria-pressed` 유지.
- Chrome 좁은 화면 스크린샷으로 critic target, actor advantage/PPO, DPO 상태에서 merge input→loss 연결과 대형 빈 패널 제거를 시각 확인했습니다.

## 자가 점검과 남은 위험

- shape: Critic reward/next value/target은 모두 `[B,1]`; GAE 입력은 reward와 squeezed value 모두 `[B,T]`; PPO 입력 세 개는 `[B,T]`; DPO 두 logp는 `[B,2,T_y]`로 일치합니다.
- 연결: 상자 배치로 추측하던 관계를 `merge-inputs → solid edge → loss`로 바꿨습니다. loss 아래 accent dashed feedback은 업데이트 대상 모듈을 문면으로 명시합니다.
- asset pair: 기존 수치 plot은 유지하며 구조도는 tensor·module ownership만 담당합니다. §10.5의 구형 RLHF pipeline만 staging에서 중복 노출을 제거했습니다.
- 접힘 통독: 기존 collapse는 수정하지 않았고 신규 핵심 해설은 collapse 밖입니다.
- 남은 위험: 독립 검증 환경의 실제 360px emulation에서 두 열 branch의 텍스트 줄바꿈, 전 상태 `scrollWidth==clientWidth`, 상태 전환 높이 차이를 다시 실측해야 합니다. R2는 이를 위해 min-content 강제를 제거하고 동일 토폴로지 상태로 바꿨습니다.
