# 4장 개선 저자 보고 — Round 1

## 결과

- FAIL이던 §2·§3·§5·§6 staging만 수정했습니다. PASS였던 §1·§4는 원본 section 객체와 동일함을 확인했습니다.
- visible 시각자료 13개를 `frames`에서 자체완결 `interactive` HTML로 이관했습니다. 상태 수·fixture·학습 의도는 유지했고 슬라이더는 없습니다.
- 플롯 8개는 경로 C(`mplsvg`), 계산·학습 루프·diffusion·config 도식 5개는 경로 A로 작성했습니다.
- 기존 webp와 frames 디렉터리는 삭제하지 않았습니다. 기존 Python 소스 13개는 각각 `src/{id}.v2-frames.py.bak`에 보존했습니다.

## critic 결함 해소

| 절 | 수정 |
|---|---|
| §2 | `1,000,000/128=7,812.5`, `6,000,000/5,120=1,171.875`를 표본 처리량 비율로 한정했습니다. 갱신 빈도·벽시계 시간은 GPU 병렬성, 메모리 이동, 고정 오버헤드를 포함해 실측한다고 명시했습니다. mini-batch gradient도 “방향 일치” 대신 “기대값 일치”로 고쳤습니다. |
| §3 | 최근 8개 단순 mean/RMS 비율을 Adam 보폭으로 노출한 판본을 제거했습니다. $m_t$, $v_t$, $\beta_1$, $\beta_2$, bias correction, $\epsilon$, 전체 학습률이 들어가는 실제 갱신식과 상태 화면으로 교체했습니다. |
| §5 | ridge fixture를 `L2 penalty`로 다시 명명하고, AdamW의 `weight_decay`는 decoupled 갱신 계수이며 손실식의 $\lambda$와 동일한 계산·세기가 아니라고 분리했습니다. 자산 버튼도 `L2 penalty 없음/있음`으로 맞췄습니다. |
| §6 | `optimizer.step()`과 `scheduler.step()`을 별도 호출·상태로 나눴습니다. `epochs`는 예측 칸이 아니라 내부 iteration 전체를 감싸는 바깥 데이터 순회 범위로 옮겼습니다. 마지막에 다음 확률·통계 장으로 이어지는 불확실성 다리를 복구했습니다. |

## 시각자료 경로와 상태

- 경로 C: `gd-parabola-position-states`, `gd-lr-compare-states`, `sgd-noise-tradeoff-states`, `momentum-smoothing-states`, `lr-schedule-shape-states`, `grad-clip-vector-states`, `overfit-vs-trend-states`, `regularization-smoothness-states`.
- 경로 A: `minibatch-cost-states`, `adam-adaptive-step-states`, `training-loop-anatomy-states`, `diffusion-training-flow-states`, `config-to-loop-map`.
- 기존 상태 수는 순서대로 `3/3/3/3/2/3/2/3/2/2/4/3/1`을 유지했습니다. 본문 `**[상태 라벨]**`은 HTML 버튼 문면과 일치합니다.
- diffusion의 forward noising은 단순 $x_0+\epsilon$ 대신 시간별 신호·노이즈 계수를 포함한 식으로 표시했습니다.

## 검증 증거

- `mathcheck`: 대상 13개 모두 통과(`13/13`, `/private/tmp/ssenbai-viz-venv/bin/python tools/viz/mathcheck.py ...`). 시스템 `python3`에는 `sympy`가 없어 동일 명령이 의존성 오류를 냈으나, 검증 의존성이 있는 viz venv에서는 전부 통과했습니다.
- 결정론: 경로 A/C 생성기를 두 번 실행한 전후 SHA-256이 13개 모두 동일했습니다.
- 인덱스 불변식: 전체 17항목 유지. 타입 분포는 `interactive=14, frames=1, animation=1, plot=1`; visible 13개는 모두 `interactive`이며 asset 파일이 존재합니다. 남은 `frames=1`은 visible 대상이 아닌 레거시 `gd-lr-frames`입니다.
- 보존: `.v2-frames.py.bak` 13개는 HEAD의 기존 소스와 내용이 같고, 적용 패치 특성상 파일 끝 개행만 하나 추가됐습니다. frames/webp는 그대로 남아 있습니다.
- 금지 패턴: visible HTML에서 `Math.random`, `Date.now`, `new Date(`, range input, 자유 입력이 0건입니다.
- 상태 라벨 검사: staging의 모든 visual `body_md` 라벨이 대응 HTML에 존재합니다.

## 분량(주 흐름 문자/600 + visible viz)

| 절 | 주 흐름 문자 | viz | 추정 |
|---|---:|---:|---:|
| §1 | 4,614 | 2 | 9.7분 |
| §2 | 5,506 | 2 | 11.2분 |
| §3 | 5,824 | 2 | 11.7분 |
| §4 | 5,215 | 2 | 10.7분 |
| §5 | 5,267 | 2 | 10.8분 |
| §6 | 6,103 | 3 | 13.2분 |

## 자기 점검

- 본문↔자산 거짓 주장: critic의 네 핵심 결함을 화면과 본문 양쪽에서 제거했습니다.
- 항목·순서·문면: 상태 수와 라벨, config 8항목의 의미를 대조했습니다.
- 결론 변수: 표본 수, Adam EMA 상태, L2/decay 적용 위치, optimizer/scheduler 호출, epoch 범위를 화면에 직접 노출했습니다.
- 자산 간 상호작용: §3의 decoupled 구분과 §5의 L2 fixture, §2의 epoch 정의와 §6의 config map이 더 이상 충돌하지 않습니다.
- 브라우저 전수 육안 검사는 독립 critic 단계에 넘깁니다.
