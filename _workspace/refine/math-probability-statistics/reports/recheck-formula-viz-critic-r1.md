# 5장 확률과 통계 공식 경계 개선 R1 독립 검증

## 판정: PASS

기준선의 세 결함 축이 모두 해소됐습니다. §5.1과 §5.5는 대문자 $X$를 “무작위 결과를 숫자로 읽는 함수”, 소문자 $x$를 실제 관측된 실현값으로 일관되게 분리합니다. §5.4는 0 중심 가우시안 prior에서 나오는 L2-MAP 목적함수의 기호를 모두 풀고, 손실의 L2 항과 decoupled weight decay를 같은 것으로 일반화하지 않습니다. §5.6 NLL은 $\theta$, $i$, $\log$와 전체 손실의 역할을 접기 밖에서 읽을 수 있습니다.

수정하지 않은 두 절과 code·visual 블록에도 회귀가 없습니다. 학습을 실제로 방해하는 결함은 0건입니다.

| 절 | 기준선 | R1 점수 | 판정 | 핵심 판단 |
|---|---:|---:|---|---|
| 5.1 확률변수와 분포 | 78 | **97/100** | PASS | $X$의 함수 역할과 실현값 $x$가 본문·formula·mapping 자산에서 일치 |
| 5.2 기대값과 분산 | 95 | **95/100** | PASS | 무변경; 기대값·제곱편차·참값/추정치 경계 보존 |
| 5.3 조건부확률과 Bayes | 96 | **96/100** | PASS | 무변경; 자연빈도·조건 방향·base-rate 경계 보존 |
| 5.4 MLE와 MAP | 82 | **97/100** | PASS | L2-MAP 다섯 기호와 Gaussian prior 조건, AdamW 경계가 완결 |
| 5.5 Sampling | 80 | **97/100** | PASS | 선언 $X$·실현값 $x$·표본 $x_i$·실제 sampling이 분리됨 |
| 5.6 AI 연결 | 85 | **95/100** | PASS | NLL 기호·데이터 순회·로그 역할과 정규화 적용 범위가 노출됨 |
| **평균** | **86.0** | **96.2/100** | **PASS** | 기준선 세 결함 축 해소, 코드·자산 회귀 없음 |

## 기준선 지적 해소 표

| 기준선 지적 | 직접 확인한 R1 결과 | 판정 |
|---|---|---|
| §5.1의 $X$가 함수와 “뽑히는 값” 사이에서 뒤집힘 | formula `plain`은 “함수 $X$의 분포”, `vars[X]`는 “무작위 결과를 숫자로 읽는 함수”라고 적습니다. 한 번 관측된 값은 소문자 $x$라고 분리되어 본문과 `random-variable-mapping-states`의 정의와 일치합니다. | **해소** |
| §5.5의 $X\sim p(x)$가 확률변수와 실제 표본을 혼합 | formula와 인접 산문이 $X$=확률변수, $x$=한 번의 실현값, $x_1,x_2,\dots$=여러 표본으로 나눕니다. 선언만으로 값이 생성되지 않는다는 경계도 남아 있습니다. | **해소** |
| §5.4의 $\lambda\lVert w\rVert^2$ 기호 무정의 | 새 formula가 $\mathcal L_{\mathrm{MAP}}$, $\mathcal L_{\mathrm{data}}$, $w$, $\lVert w\rVert_2^2$, $\lambda$의 역할을 모두 정의하고, “데이터 적합+가중치 크기 벌점”으로 말해 읽습니다. | **해소** |
| 일반 weight decay를 모두 MAP/L2로 묶음 | 도입·공식 직후·한 줄 정리·오해·마무리가 모두 손실에 직접 넣은 L2 항을 0 중심 Gaussian prior의 MAP으로 한정하고, 기본 SGD의 같은 모양과 AdamW의 decoupled update를 구분합니다. | **해소** |
| §5.6 NLL의 $\theta$, $i$, $\log$ 역할 미정의 | formula `vars`와 직후 산문이 $\theta$=학습 파라미터, $i$=입력·정답 쌍의 순번, $\log$=곱을 합으로 바꾸는 자연로그, $\mathcal L(\theta)$=최소화하는 전체 손실로 닫습니다. | **해소** |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 대조군은 현재 canonical `concept.json`, 개선본은 staging 여섯 section입니다. §5.2·§5.3은 canonical과 구조적으로 완전 일치하고, 실제 변경 section은 §5.1·§5.4·§5.5·§5.6 네 개입니다.
- §5.1의 실제 leaf 변경은 formula `plain`과 `vars[0].meaning` 두 곳입니다.
- §5.5는 formula `plain`, `vars[X]`, `vars[p(x)]`와 바로 다음 설명 문단만 바뀌었습니다.
- §5.6은 NLL formula의 vars가 2개에서 5개로 늘고 직후 설명 문단이 바뀌었습니다.
- §5.4는 도입의 적용 범위, 딥러닝 연결부, 한 줄 정리·흔한 오해·마무리가 바뀌고 formula 한 개가 추가됐습니다. canonical의 33개 flow가 staging에서 35개가 된 이유는 L2-MAP formula와 그 뒤 범위 설명이 독립 블록으로 들어갔기 때문입니다.
- 수정 네 절의 `id`·`title`·`binds_cells`, code 배열, visual 배열은 canonical과 같습니다. 코드·시각자료·fixture가 함께 바뀌었다는 숨은 변경은 없습니다.
- formula 수는 canonical 10개에서 staging 11개로 정확히 1개 늘었고, 추가분은 §5.4 L2-MAP 공식입니다. collapse는 0개로 유지됩니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- 여섯 절 모두 collapse가 0개라 접힘 통독과 전체 통독이 같습니다.
- §5.1은 결과→함수 $X$→분포→실현값 $x$ 경계, §5.5는 분포 선언→실현값→표본→코드 sampling 경계를 접기 없이 완결합니다.
- §5.4는 Gaussian prior→음의 로그→L2 벌점→MAP 목적함수→optimizer 경계를, §5.6은 NLL 기호→cross-entropy/MLE→L2/decoupled 경계를 주 흐름에서 닫습니다. 기준선 결함을 선택 열람으로 숨기지 않았습니다.
- 저자 방식으로 formula의 `plain`·`note`·`vars` 의미까지 본문자수에 포함해 재계산하면 5.1~5.6은 각각 13.56/13.02/13.36/15.51/13.18/15.88분, 장 평균 14.08분입니다. §5.4와 종합 §5.6이 개별 상단을 조금 넘지만 장 평균은 목표 범위 안이고, 새 문단이 같은 말을 반복해 흐름을 붕괴시키지는 않습니다.

## 하류 인용 보존 확인

- §5.1의 “확률변수는 결과를 숫자로 읽는 함수”는 §5.5의 선언/실현값 분리와 §5.6의 라벨·토큰·행동 위 분포로 정확히 회수됩니다.
- §5.2의 기대값·분산과 참값/추정치, §5.3의 조건 방향·prior/likelihood/posterior·base rate는 변경되지 않았고 §5.6의 엔트로피·calibration·조건부출력 문맥에 남아 있습니다.
- §5.4의 MLE/MAP, 로그 가능도, L2-MAP 범위는 §5.6 NLL과 정규화 문단에서 같은 경계로 회수됩니다. 앞 절은 “모든 weight decay가 같은 것은 아님”이라고 하고, 종합 절도 decoupled weight decay를 별도 optimizer 규칙이라고 부릅니다.
- §5.5의 seed·temperature·top-k·top-p와 “분포 계산과 실제 값 뽑기는 다르다”는 앵커는 §5.6 생성 문단에 살아 있습니다.
- 자연빈도 `1000/400/600/300/60/83.3%`, 동전 `7/10·0.700·0.667`, sampling seed 7, top-p 누적 `0.930`, softmax·CE 수치가 사라지거나 다른 의미로 인용된 곳은 없습니다.

## formula·인라인 수식 재검사

- §5.1 $X\sim\mathcal N(\mu,\sigma^2)$는 $X$, `따른다`, 정규분포, 평균, 분산을 모두 풀며 수학의 분산 $\sigma^2$와 NumPy 입력 표준편차 $\sigma$의 경계까지 남깁니다.
- §5.4 MLE/MAP 공식의 $\theta,x_i,n,i,p(\theta)$는 인접 산문과 vars에서 역할을 읽을 수 있고, 7/10의 봉우리 0.700→0.667이 작은 수치 예를 맡습니다. 새 L2-MAP 식도 다섯 기호와 항별 역할, Gaussian prior 조건, AI 학습 사용 지점을 갖습니다.
- §5.5 $X\sim p(x)$는 입문용 축약 표기임을 note·plain·인접 산문이 같은 뜻으로 제한합니다. $p(x)$도 이산 확률 또는 연속 밀도를 값마다 정하는 분포라고 풀어 PMF/PDF 경계와 충돌하지 않습니다.
- §5.6 NLL은 새 기호 풀이 뒤 `cross-entropy-training-states`의 $0.40\to0.92$, $0.916\to0.083$으로 수치 직관을 확인합니다. $\log$ 단독이 아니라 앞의 음수와 합쳐 작은 정답 확률을 크게 벌준다는 관계도 formula `plain`과 시각 설명에서 읽힙니다.

## 13개 시각자료·code 계약 보존 확인

- staging 여섯 section의 visual 블록 13개와 code 블록 6개는 canonical과 정확히 같습니다.
- merged staging의 code를 현재 backend Python/NumPy에서 실행한 stdout은 `static_output`과 6/6 문자 단위 exact입니다.
- index는 15개 = interactive 13 + legacy frames 2입니다. visible ref 13/unique 13, dangling 0, `bound_section` 불일치 0, asset 누락 0입니다.
- 현재 HTML 13개는 `mathcheck.py` 13/13 PASS했습니다. PDF $[-1,1]$ 넓이 0.682689…, 분산 fixture 5, Bayes 0.833333…, MLE/MAP 0.700/0.667, seed 7 표본평균 -0.202/-0.173/-0.072, top-p 5개 누적 0.929554→화면 0.930, softmax 0.926/0.046/0.028, CE 0.916/0.083을 독립 재계산했습니다.
- 실제 Chromium에서 360px·772px 각각 13개·32상태를 전환했고 가로 overflow와 console error는 0입니다. 각 index 등록 높이로 다시 측정했을 때 12개는 문서 overflow도 0이었습니다. `ai-probability-pipeline`의 360px 문서 scrollHeight만 520px보다 8px 컸지만, 마지막 학습 문단의 bottom은 479px, stage bottom은 514px라 잘린 것은 하단 빈 padding뿐이고 학습 내용은 완전 노출됩니다.
- 확률·분포·수렴·손실은 축과 눈금이 있는 2D 플롯, 확률변수·Bayes·파이프라인은 흐름 다이어그램을 사용합니다. 이 장의 결론을 가르는 변수가 깊이축이 아니므로 3D 부재는 결함이 아닙니다.
- 13개 자산 78쌍의 fixture·색·상태 선공개를 다시 대조했고, formula 문면 변경이 자산의 숫자나 판단을 거짓으로 만든 사례는 없습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — 재발 없음**: 변경 formula와 X mapping, L2/MAP, NLL의 역할이 인접 자산·수치와 충돌하지 않습니다.
2. **목록·판본 어긋남 — 해소**: $X$는 함수, $x$는 실현값, $x_i$는 표본이라는 동일 판본이 §5.1·§5.5·§5.6에 유지됩니다.
3. **인용 문자열이 화면에 없음 — 재발 없음**: 13개 본문 상태명·핵심 수치·cutoff·경고 문면이 현재 HTML 상태에 존재합니다.
4. **결론을 가르는 변수가 화면에 없음 — 재발 없음**: PDF 구간, 제곱편차, Bayes evidence, MLE/MAP 봉우리, sampling 수렴, cutoff, CE 전후 확률이 노출됩니다.
5. **고정 높이·좁은 폭 잘림 — 학습 내용 재발 없음**: 360/772 실제 32상태에서 학습 문면·도형은 등록 높이 안에 있습니다. 8px 초과는 pipeline의 빈 하단 padding입니다.
6. **같은 문자열의 색 충돌 — 재발 없음**: 78쌍에서 동일 판단의 색이 반대로 쓰인 사례가 없습니다.
7. **무출처 빈도·최상급 단정 — 새 결함 없음**: R1은 오히려 weight decay 해석 범위를 구체 조건으로 좁혔습니다.
8. **순서 없는 것에 순서 주장 — 재발 없음**: §5.6은 범주형 확률 모델의 대표 경로로 한정하고 training/generation/inspection을 서로 다른 갈래로 둡니다.
9. **자산 간 상호작용 — 재발 없음**: 78쌍의 fixture·색·선공개와 formula↔visual 결속에 충돌이 없습니다.
10. **“반영했다”의 실제 반영 — 일치**: 저자 보고의 four-section diff, 11 formulas, 0 collapse, code/visual 불변, 스키마·분량 수치를 현재 파일과 실행으로 재현했습니다.

## 아쉬운 점

없습니다.

## 남은 관찰 (PASS 사유 아님)

- §5.6의 정규화 문단은 $\lambda\lVert w\rVert_2^2$를 다시 쓰면서 그 절 안에서는 $w$와 $\lambda$를 별도 vars로 반복 정의하지 않습니다. 바로 앞 §5.4의 대표 공식에서 두 기호를 정의했고 문단의 결론인 L2/decoupled 경계는 읽히므로 학습 방해 결함으로 올리지 않았습니다.
- matplotlib wrapper 9개는 현재 `<html lang="en">`이고 상태 group name은 `figure state`입니다. R1에서 자산·visual 블록을 바꾸며 만든 회귀는 아니며, 기존 Round 4에서 확정된 수치·렌더 계약과 별개인 접근성 메타데이터 관찰로 남깁니다.
- 제품 localhost route와 frontend mirror는 이번 staging 검증 범위가 아니므로 반영 완료를 주장하지 않습니다.

## 자가신고 8건에 대한 판단

1. **수정 범위가 §5.1·§5.4·§5.5·§5.6뿐이라는 주장** — 일치. §5.2·§5.3은 canonical과 같습니다.
2. **§5.1·§5.5의 X/x 경계를 통일했다는 주장** — 일치. formula와 인접 산문에서 확인했습니다.
3. **§5.4 L2-MAP 다섯 기호와 weight decay 범위를 닫았다는 주장** — 일치. 도입부터 마무리까지 같은 적용 범위입니다.
4. **§5.6 NLL의 $\theta,i,\log$를 추가했다는 주장** — 일치. vars 2→5와 인접 산문에서 확인했습니다.
5. **identity·code·visual을 보호했다는 주장** — 일치. 수정 네 절을 canonical과 구조 대조했습니다.
6. **formula 10→11, collapse 0이라는 주장** — 일치.
7. **JSON·병합 스키마·code exact가 통과했다는 주장** — 일치. `validate_concept` 위반 0, code 6/6 exact입니다.
8. **분량 13.56/13.02/13.36/15.51/13.18/15.88, 평균 14.08분이라는 주장** — 저자와 같은 집계식으로 전부 재현했습니다.

저자의 “시각자료는 새 렌더 증거로 재검증하지 않았다”는 한계 신고도 사실입니다. 본 검증에서 현재 HTML을 별도로 실행·렌더했습니다.

## 잘 된 점 (되돌리지 말 것)

- §5.1·§5.5의 현재 $X$=결과→숫자 함수, $x$=실현값, $x_i$=표본 구분과 “선언만으로 값은 생성되지 않는다”는 문면을 유지합니다.
- §5.4의 0 중심 Gaussian prior 조건, 새 L2-MAP formula의 다섯 기호 설명, 손실 L2/기본 SGD/AdamW decoupled weight decay 범위 구분을 유지합니다.
- §5.6 NLL formula의 $\theta,i,\log,p_\theta,\mathcal L$ 설명과 데이터 손실/L2 prior/decoupled optimizer의 세 경계를 유지합니다.
- §5.1의 PMF 높이/PDF 구간 넓이와 수학 $\sigma^2$ 대 NumPy $\sigma$, §5.2의 기대값·제곱편차·참값/추정치 경계를 유지합니다.
- §5.3의 자연빈도 `1000/400/600/300/60/83.3%`, 조건 방향, 검사 성능·base-rate 경계를 유지합니다.
- §5.4의 likelihood/probability 관점, `argmax`, 곱→로그 합→음수 손실, 7/10·0.700·0.667 fixture를 유지합니다.
- §5.5의 seed는 재현 장치이지 확률성 제거가 아니라는 경계와 temperature/top-k/top-p 고정 fixture를 유지합니다.
- §5.6의 범주형 번호 분산 금지, 엔트로피·calibration·오류 비용, 대표 경로 한정, 세 갈래 목적 분리를 유지합니다.
- code 6개의 현재 주석·`static_output`, visual 13개의 32상태·단일 viewBox·fixture·index 높이·mathcheck·결정론 계약을 되돌리지 않습니다.
- section id·title·citations, legacy frames 2개와 source/frame 이력을 삭제하거나 되돌리지 않습니다.

## 자동·실행 검증 증거

- staging JSON parse 6/6, canonical+staging merge `validate_concept`: violations 0
- code stdout == `static_output`: 6/6 exact
- formula: 10→11, collapse: 0, visible visual: 13
- index: 15 = interactive 13 + legacy frames 2; visible ref/index/bound/asset 13/13
- `mathcheck.py`: HTML 13/13 PASS
- actual Chromium: 360px·772px × 32상태, horizontal overflow 0, console error 0, 학습 내용 clip 0
- 자산 쌍 검사: 13×12/2 = 78쌍
