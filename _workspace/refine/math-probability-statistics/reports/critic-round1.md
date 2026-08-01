# 5장 확률과 통계 개선 검증 — round 1

## 판정: FAIL

본문의 baseline 결함 4축은 해소됐지만, 새 HTML 시각자료가 본문이 설명하는 장면·판단 변수를 다수 잃었고 실제 학습 라우트에는 아직 연결되지 않았습니다. 9개 플롯형 자산은 등록 높이에서도 하단이 잘립니다. 개선된 본문만으로는 통과할 수 있으나, 이번 개선 단위 전체로는 학습자가 본문과 다른 그림을 보거나 새 그림 자체를 보지 못하므로 FAIL입니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 6개 section 객체를 `concept.json`의 직전 확정본과 구조 diff했습니다. §1·§4·§5는 완전 동일하며 SHA-256도 저자 신고값 `8109e096…35d85`, `4e6f25c2…ec73`, `f51a7d6…d9ac5`와 일치합니다.
- §2는 text 3블록만 바뀌었습니다. 반복 예측 분산을 앙상블·dropout 방식 안의 모델 간 변동 신호로 한정하고, 작은 분산이 정답·안전·보정을 보증하지 않는다는 경계를 추가했습니다.
- §3은 base-rate 단락 1블록만 바뀌었습니다. 민감도·특이도·거짓양성률·전체 정확도의 조건 방향을 분리하고, 유병률 1%·민감도 99%·특이도 95%인 1만 명에서 `99 + 495 = 594`, `99/594 ≈ 16.7%`를 직접 재계산해 일치함을 확인했습니다. 기존 이메일 fixture `1000/400/600/300/60/83.3%`도 유지됐습니다.
- §6은 text 4블록과 `ai-probability-pipeline` visual 해설 1블록만 바뀌었습니다. 범주형 번호 분산을 배제하고 엔트로피·calibration·모델 간 변동의 역할을 분리했으며, 파이프라인 범위를 범주형 확률 모델의 대표 경로로 좁혔습니다.
- 노출 13개 자산은 workspace `index.json`에서 모두 `interactive` HTML로 바뀌었습니다. 15개 id·순서·고유성, 13개 HTML·13개 생성 소스·13개 `.v2-frames.py.bak` 존재를 확인했습니다. 기존 frames는 남아 있습니다.
- 생성기를 임시 디렉터리에서 연속 2회 실행해 13/13 SHA-256 동일, 현재 HTML과 13/13 바이트 동일을 확인했습니다. `backend/.venv/bin/python tools/viz/mathcheck.py …/*.html`은 13/13 통과했습니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- 6개 절 모두 `collapse` 0개입니다. 접힌 내용을 열지 않는 경로와 전체 본문 경로가 같습니다.
- §2는 기대값·분산의 정의에서 반복 예측 분산의 측정 범위까지, §3은 조건 방향에서 자연빈도 사후확률까지, §6은 범주형 분포·학습·sampling·inspection의 적용 범위까지 주 흐름만으로 도달합니다.
- 접기 의존이나 핵심 개념 은닉은 없습니다.

## 하류 인용 보존 확인

- 변경된 §2 문장을 뒤 절이 직접 인용하는 지점은 없고, §6은 새 문면으로 §2의 범위를 더 좁혀 회수합니다.
- §3의 기존 이메일 자연빈도와 조건부확률 분모 앵커는 그대로 남아 §4 이후의 Bayes/MAP 전개와 충돌하지 않습니다.
- §6의 `5.1~5.5`, NLL, MLE/MAP, sampling 역참조는 대응 앞 절에 모두 실재합니다.
- §1·§4·§5가 바이트 수준으로 보존되어 기존 하류 앵커 소실은 없습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — 재발**: `random-variable-mapping-states`, `bayes-natural-frequency-states`, `bayes-four-boxes`, `variance-squared-deviations`, `temperature-topk-topp-states` 등에서 본문이 말하는 면·열·밴드·네 상자·수직선·두 cutoff가 실제 HTML에 없습니다.
2. **목록 판본 어긋남 — 재발**: `bayes-four-boxes`는 제목·본문이 네 항/네 상자를 세우지만 화면의 상자는 prior·likelihood·posterior 3개뿐이며 evidence는 수치 없는 문장으로만 남습니다.
3. **인용 문자열이 화면에 없음 — 재발**: PMF 해설의 화살표·회색 경고, temperature 해설의 `top-k=3`·두 점선, variance 해설의 데이터 `[2,4,6,8]`·평균선 등이 렌더 텍스트와 도형에 없습니다.
4. **결론을 가르는 변수가 화면에 없음 — 재발**: temperature 절단 상태는 top-p 5개만 보여 주고 top-k 3개 경계를 표시하지 않아 두 절단 규칙의 차이를 화면에서 판단할 수 없습니다. Bayes 네 항 화면도 evidence `0.36`이 빠져 `0.833` 도출을 검산할 수 없습니다.
5. **고정 높이 잘림 — 재발**: 등록값은 13개 모두 520px입니다. 768px 폭 실제 렌더에서 9개 플롯형 자산의 하단이 536~547px에 놓였고, 520px를 16~27px 넘었습니다. 360px에서는 넘침이 없었습니다.
6. **같은 문자열의 색 충돌 — 재발 없음**: 공통 확률/강조 개념의 토큰 극성 충돌은 찾지 못했습니다. 다만 본문이 부르는 색·선 자체가 사라진 경우는 유형 1·3으로 판정했습니다.
7. **무출처 빈도·최상급 — 새 학습 훼손 없음**: 변경문은 범위를 좁혔고 새 최상급·빈도 단정으로 인한 오개념은 찾지 못했습니다.
8. **순서 없는 것에 순서 주장 — 해소**: §6은 대표 경로임을 첫머리·pipeline 해설·결말에서 반복해 한정하고 예외 모델도 명시합니다.
9. **자산 간 상호작용 — 재발**: 노출 13개, 78쌍을 fixture·색·선공개·본문 규약 관점으로 대조했습니다. 수치 fixture 충돌은 없지만, 앞선 자연빈도 화면과 네 항 화면이 같은 Bayes 계산을 공유하면서 후자가 핵심 수치와 evidence를 잃어 같은 계산의 검산 가능성이 자산 사이에서 끊깁니다.
10. **“반영했다”가 실제로 반영됐는가 — 부분 불일치**: workspace HTML 전환·mathcheck·결정론 주장은 재현됐습니다. 그러나 frontend mirror는 아직 13개를 `frames`로 등록하고 `assets.ts`도 빈 객체이므로 실제 학습 라우트에는 HTML 전환이 반영되지 않았습니다.

## 아쉬운 점

### [치명] 새 HTML 13개가 실제 학습 라우트에 연결되지 않았습니다

- **위치**: `frontend/src/content/math/probability-statistics/visualizations/index.json`, `assets.ts`, `frontend/src/lib/api.ts`의 `math.probability-statistics` bundle
- **무엇이 아쉬운가**: workspace index는 노출 13개를 `interactive`로 등록하지만 frontend index는 13개 모두 기존 `frames` 판본입니다. frontend `assets.ts`는 `VIZ_ASSETS = {}`이고, `api.ts`는 이 stale index·빈 asset bundle을 레슨에 주입합니다.
- **왜 문제인가**: 학습자는 검증 대상인 새 HTML을 보지 못하고 이전 WebP 상태를 계속 봅니다. 이번 개선에서 주장한 한국어 라벨·접근성·상태 전환·새 범위 표시는 실제 수업 화면에 도달하지 않으므로 개선 효과 자체가 전달되지 않습니다.

### [중대] 본문이 설명하는 판단 장면이 HTML에서 사라졌습니다

- **위치**: §1 visual 3·11 `random-variable-mapping-states`, `pmf-pdf-states`; §2 visual 14 `variance-squared-deviations`; §3 visual 3·14 `bayes-natural-frequency-states`, `bayes-four-boxes`; §4 visual 3 `mle-map-peak-states`; §5 visual 16 `temperature-topk-topp-states`; §6 visual 15 `cross-entropy-training-states`
- **무엇이 아쉬운가**: 렌더된 HTML은 본문이 지목하는 핵심 도형을 다수 포함하지 않습니다. 예를 들어 Bayes 자연빈도는 두 열·evidence 밴드·제외된 640·83/17 재정규화 막대 대신 상태별 텍스트 상자 하나만 보입니다. Bayes 네 항은 4개 수치 상자와 계산 `0.75×0.40/0.36=0.833` 대신 3개 무수치 상자만 보입니다. variance는 데이터·평균·편차 화살표 없이 제곱 막대만, temperature 절단은 top-k=3과 top-p=0.9의 두 경계 대신 top-p 결과 하나만 보입니다. PMF의 화살표·PDF 경고, MAP의 원 likelihood 비교선, cross-entropy 곡선의 감소 화살표도 없습니다.
- **왜 문제인가**: 이 자산들의 학습 목적은 공식을 화면에서 직접 검산하고 두 규칙을 비교하는 것입니다. 결론을 가르는 수치·선·집합이 사라지면 그림은 판단 근거가 아니라 결론 통보가 되고, 학습자는 본문과 화면 중 어느 쪽을 믿어야 하는지 알 수 없습니다.

### [중대] 9개 플롯형 자산의 하단이 등록 높이에서 잘립니다

- **위치**: `pmf-pdf-states`, `mean-spread-overlay-states`, `variance-squared-deviations`, `mle-map-peak-states`, `log-likelihood-transform-states`, `sampling-convergence-states`, `temperature-topk-topp-states`, `softmax-steps-states`, `cross-entropy-training-states`; workspace `index.json`의 `max_height_px: 520`
- **무엇이 아쉬운가**: 768px 폭에서 전 상태를 눌러 측정한 실제 하단은 536~547px로, 고정 높이 520px를 16~27px 넘습니다. 1280px standalone에서는 836~867px까지 커졌습니다. 360px에서는 520px 안에 들어왔습니다.
- **왜 문제인가**: 태블릿·데스크톱 콘텐츠 폭에서 그래프 아래쪽과 이어지는 readout/note가 조용히 잘려, 본문이 요구하는 수치 검산과 축·상태 해석의 근거 일부를 볼 수 없습니다.

### [중대] 네 플롯의 상태 전환에서 캔버스가 움직입니다

- **위치**: `pmf-pdf-states`(viewBox 2종), `log-likelihood-transform-states`(2종), `softmax-steps-states`(3종), `cross-entropy-training-states`(2종)
- **무엇이 아쉬운가**: 상태별 `viewBox`가 동일하지 않습니다. 실제 768px 렌더에서 softmax frame 높이는 431.3→424.1→425.4px로 최대 7.2px, PMF는 431.0→424.6px로 6.4px 움직였습니다. 1280px standalone softmax는 최대 12.3px 차이가 났습니다.
- **왜 문제인가**: 같은 축·막대의 상태 비교에서 그림 전체가 함께 이동해, 값 변화와 캔버스 이동을 분리해서 읽어야 합니다. 특히 softmax의 “두 단계”와 PMF/PDF 비교처럼 버튼을 오가며 차이를 보는 자산에서 직접 비교를 방해합니다.

## 남은 관찰 (PASS 사유 아님)

- 13개 HTML의 `mathcheck`와 생성 결정론은 통과했지만, A 경로 4종의 수학 선언은 실제 fixture가 아니라 `one=1` identity 하나만 검사합니다. 따라서 현재 통과는 화면의 `1000/400/300/60/83.3%`나 Bayes 네 항을 검산했다는 뜻이 아닙니다.
- 32개 상태를 360/768/1280px에서 전환하며 확인했고, 각 상태에서 활성 frame 1개·`aria-pressed` 1개(무버튼 단일 상태 제외)·가로 overflow 0을 확인했습니다. 숨은 다음 상태는 `display:none`이라 시각적 선공개는 없었습니다.
- A 경로 4종은 `<svg>`가 아닌 HTML 박스이므로 SVG `role="img"` 대상은 아니지만, 상태 그룹의 구체적 `aria-label`은 없습니다. 이번 FAIL의 직접 사유로 올리지는 않았습니다.

## 자가신고 10건에 대한 판단

1. **§2 예측 분산 범위 해소 — 일치**: “모델의 모든 무지”가 아니라 측정 방식이 정해진 모델 간 변동 신호로 제한됐습니다.
2. **§3 검사 성능·자연빈도 해소 — 일치**: 조건 방향과 `99/495/594/16.7%` 계산이 정확합니다.
3. **§6 엔트로피·보정·대표 경로 분리 — 일치**: 범주형 번호 분산을 금지하고 보정과 오류 비용을 별도 판단으로 둡니다.
4. **노출 13개 HTML 전환 — workspace에는 일치, 학습 라우트에는 불일치**: source index와 HTML은 존재하지만 frontend mirror는 전환 전입니다.
5. **경로 C 9종/A 4종 — 일치**: 소스 구조와 산출물을 확인했습니다.
6. **상태 수 유지·슬라이더 없음·bak 보존 — 일치**: 13개 자산과 32개 상태, bak 13개를 확인했습니다.
7. **핵심 fixture 보존 — 수치는 일치, 화면 표현은 일부 소실**: sampling·temperature·MLE/MAP·softmax 수치는 계산과 맞지만 여러 비교 변수·주석이 렌더에서 빠졌습니다.
8. **index 15개·순서·고유 id 유지 — 일치**: workspace index 기준 15/15 고유입니다.
9. **mathcheck 13/13 — 일치**: 올바른 가상환경에서 독립 실행해 재현했습니다.
10. **연속 생성 결정론 — 일치**: 임시 디렉터리 2회 생성의 SHA-256이 13/13 동일하고 현재 산출물과 바이트 일치했습니다.

## 잘 된 점 (되돌리지 말 것)

- §2의 “무엇을 반복해 얻은 값의 퍼짐인지”라는 범위 표시, 작은 분산이 정답·안전·보정을 보증하지 않는다는 경계, “모델 간 변동 신호”라는 문면을 보존합니다.
- §3의 민감도·특이도·거짓양성률 정의와 `1만 명 → 99 true positive + 495 false positive → 16.7%` 자연빈도 계산을 보존합니다.
- §6의 범주형 라벨 번호 분산 금지, 엔트로피와 calibration의 역할 분리, 보정되지 않은 0.99의 과신 가능성, 오류 비용·base rate 동시 확인을 보존합니다.
- `ai-probability-pipeline` 본문과 자산의 “범주형 확률 모델의 대표 경로이며 모든 AI의 필수 순서는 아니다”라는 범위, training/generation/inspection 목적 분리를 보존합니다.
- PASS였던 §1·§4·§5의 본문과 자연빈도·동전·sampling·temperature fixture, code/static output을 되돌리지 않습니다.
- 13개 원본 `.v2-frames.py.bak` 보존, 15개 index id·순서 유지, 수치형 fixture의 결정론 생성과 13/13 mathcheck 통과를 되돌리지 않습니다.
