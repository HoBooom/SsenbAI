# 정보이론과 손실 함수 1차 개선 저자 보고서

## 결과

- §5의 ECE를 **현재 평가 표본·bin 정의에 종속된 표본 비중 가중 집계량**으로 일관되게 고쳤습니다. 두 시각자료는 seed 7, N=4000, 동일한 5개 bin을 사용하고 과신 모델의 ECE를 정확히 `0.174`로 계산합니다. 낮은 ECE가 개별 예측·하위집단·분포 이동 뒤의 안전을 보증하지 않는다는 경계도 본문에 명시했습니다.
- §6의 공통 손실 서사를 의사결정 지도로 바꿨습니다. `H(p,q)`와 분해식의 `D_KL(p||q)`, distillation의 `D_KL(p_teacher||q_student)`, VAE·RLHF의 `D_KL(q||p)`를 각 역할과 함께 분리했습니다. calibration은 정답 사건/레이블이 있는 평가 계약으로, MSE·ranking·contrastive는 이 가족 밖으로 표시했습니다.
- RLHF의 shift `3.5/1.0`은 reward·β에서 재유도한 측정값이 아니라 인과를 설명하기 위한 고정 fixture임을 본문과 자산에 함께 적었습니다.
- visible frames 13개를 모두 자체완결 `interactive` HTML로 이관했습니다. 수치 플롯 10개는 mplsvg 경로 C, 계산 격자·안정화 격자·손실 판단 지도 3개는 직접 저작 경로 A를 사용했습니다.

## 절별 실제 변경

분량 추정식은 baseline과 같은 `주 흐름 문자수/600 + visible visual×1.0 + code×2.5`입니다.

| 절 | baseline 문자 | round 1 문자 | visual/code | 추정 | 변경 범위 |
|---|---:|---:|---:|---:|---|
| §1 entropy | 4,651 | 4,651 | 2/1 | 12.3분 | 본문 무변경 |
| §2 cross-entropy | 5,236 | 5,258 | 2/1 | 13.3분 | 시각 상태 라벨의 한·영 병기만 동기화 |
| §3 KL·MI | 5,094 | 5,182 | 2/1 | 13.1분 | VAE·증류·RLHF의 KL 방향과 첫 인수 역할을 시각 설명에 명시 |
| §4 softmax·LSE | 5,507 | 5,506 | 2/2 | 16.2분 | 시각 상태 라벨만 동기화. 기존 PASS 본문과 code 2개는 보존 |
| §5 calibration | 5,106 | 5,669 | 2/1 | 13.9분 | aggregate calibration의 모집단·사건·bin 범위와 정확한 가중 ECE 계약 보강 |
| §6 loss family | 6,157 | 5,370 | 3/1 | 14.5분 | 방향/대상/평가 경계 재구성, 중복 서술 압축, RLHF fixture 인과 한계 명시 |

§4는 baseline부터 code 고정비 때문에 15분을 1.2분 넘지만, PASS 절의 학습 계약과 2개 code를 훼손하지 않는 쪽을 택했습니다. 접기 블록은 새로 만들지 않았고 §1~§4의 기존 통독 흐름을 유지했습니다.

## 시각자료 경로와 관찰 결정

| 자산 | 경로 | 상태 | 관찰 결정 |
|---|---|---:|---|
| `entropy-shape-states` | C / mplsvg | 2 | 뾰족한 분포와 평평한 분포의 entropy를 같은 축에서 비교 |
| `cross-entropy-penalty-states` | C / mplsvg | 3 | 정답 클래스 확률이 낮아질 때 `-log q` 벌점이 커지는 세 지점 비교 |
| `kl-divergence-states` | C / mplsvg | 2 | 같은 p에 대해 가까운 q와 먼 q의 `D_KL(p||q)` 비교 |
| `softmax-transform-states` | C / mplsvg | 2 | logits와 합이 1인 probabilities를 상태 전환으로 연결 |
| `calibration-reliability-states` | C / mplsvg | 2 | 같은 seed·N·bin에서 well-calibrated `0.011`과 overconfident `0.174` 비교 |
| `information-surprise-states` | C / mplsvg | 3 | p가 작아질수록 `-log₂p`가 커지는 정확한 수치 점프 |
| `one-hot-mask-grid` | A / direct HTML | 1 | one-hot 곱에서 정답 항 하나만 남는 계산 격자 |
| `kl-pull-family-states` | C / mplsvg | 3 | VAE q∥p, distillation p∥q, RLHF q∥p를 서로 다른 첫 인수 역할로 표시 |
| `softmax-stability-states` | A / direct HTML | 3 | naive overflow → max 빼기 → 동일 확률의 안정 계산 순서 |
| `ece-binning-states` | C / mplsvg | 3 | confidence/accuracy → gap → 표본 비중 가중합 `0.174`의 누적 관찰 |
| `loss-family-pipeline` | A / direct HTML | 1 | 가족 안/밖, p·q 역할, KL 방향, calibration 평가 조건을 한 의사결정 지도에 배치 |
| `ce-decomposition-states` | C / mplsvg | 3 | `H(p)=.8018`, `KL=.0851`, `CE=.8869` 누적 분해 |
| `rlhf-kl-anchor-states` | C / mplsvg | 3 | reward-only와 KL anchor의 고정 shift fixture를 비교하되 측정 인과로 과장하지 않음 |

모든 다중 상태 버튼의 표시는 해당 visual `body_md`의 `**[상태명]**`과 정확히 일치합니다. 각 자산은 현재 상태만 렌더하고 `aria-label`을 제공하며, `eval`, 동적 코드 생성, 외부 네트워크 의존성이 없습니다. SVG는 단일 `viewBox`, `width:100%`, `height:auto`를 사용합니다. 360/768 폭에서 줄바꿈과 종횡비를 보존하고, 가장 높은 reliability diagram까지 들어가도록 iframe 상한을 760px로 두었습니다.

## 소스·판본 보존

- 현재 생성기: `_workspace/content/math/information-theory-loss/visualizations/src/build_v3.py`
- 생성기 SHA-256: `65faaea59524523209dfdf8b0a7c604ebd7251eaa3361889942bcfc0513b0ec3`
- manifest SHA-256: `8f3326f4a6becd99ed3a04c41c16e60e82b3a71d24c506eac8d1e4f34349131c`
- legacy renderer 13개는 동일 이름의 `.v2-frames.py.bak`으로 보존했습니다.
- 기존 WebP frame 31개는 삭제하거나 덮어쓰지 않았습니다.
- manifest의 item 수 13, id 순서, title, `bound_section`은 보존했습니다. 13개 모두 `frames`에서 `interactive`와 `.html` asset으로만 전환했습니다.

## 검증

- JSON parse: section 6개와 manifest 모두 통과
- id/title/binds/code/static_output/numeric fixture 불변: 6/6 통과
- 정적 출력: 기존 7개 code/static_output 문자 단위 계약 보존
- `backend/.venv/bin/python tools/viz/mathcheck.py _workspace/content/math/information-theory-loss/visualizations`: 13/13 통과
- 생성 결정성: 생성기를 연속 2회 실행한 뒤 13개 HTML SHA-256 목록 diff 없음
- 자산 계약: 13/13 HTML 존재, 13/13 SVG·`viz-math`·`aria-label` 존재, 다중 상태 label exact match
- 보안/격리: `eval`, `new Function`, `Math.random`, `Date.now`, `allow-same-origin`, 외부 script/link URL 0건
- 범위: 원본 concept/notebook, frontend mirror, 다른 장 파일은 수정하지 않았습니다.

## 저자 셀프 체크

- 보호 앵커 `모든 손실이 교차 엔트로피라는 뜻은 아닙니다`와 모든 code/static output을 유지했습니다.
- §5의 낮은 ECE를 안전 보증으로 확대하지 않았습니다.
- §6에서 KL의 방향을 생략하거나 하나의 보편 pipeline으로 합치지 않았습니다.
- RLHF 고정 수치를 reward·β 계산 결과처럼 표현하지 않았습니다.
- 수치 plot을 손좌표 SVG로 만들지 않았고, 계산값은 `viz-math-js`와 mathcheck로 교차검증했습니다.

