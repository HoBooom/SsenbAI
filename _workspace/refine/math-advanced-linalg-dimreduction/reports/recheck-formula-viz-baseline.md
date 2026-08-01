# 7장 수식 설명·시각자료 독립 재검수 기준선 — 2026-07-31

## 판정: FAIL

직전 코드·시각자료 개선의 수학 fixture와 렌더 품질은 대부분 그대로 보존됐습니다. 그러나 새 규율로 다시 읽으면 §7.3의 reduced SVD shape가 아직 정의하지 않은 `rank r`에 기대고, §7.4의 EVR 공식 설명은 개별 비율과 누적 비율을 서로 다르게 말합니다. 또한 visible HTML 16개 중 matplotlib 기반 8개가 한국어 자료인데도 문서 언어를 `en`으로 선언하며, 그중 PCA의 핵심 상태 설명 두 개는 영어 accessible name만 제공합니다. 화면을 보는 학습자에게는 잘 보이지만 한국어 스크린리더 경로에서는 핵심 그림을 같은 품질로 읽을 수 없습니다.

점수는 진단값이고 실제 게이트는 학습 방해 결함의 존재 여부입니다.

| 절 | 콘텐츠 | 시각자료 | 점수 | 최종 |
|---|---|---|---:|---|
| §7.1 벡터 공간과 기저 | PASS | FAIL | 92/100 | **FAIL** |
| §7.2 고유값과 고유벡터 | PASS | FAIL | 92/100 | **FAIL** |
| §7.3 SVD | FAIL | FAIL | 88/100 | **FAIL** |
| §7.4 PCA | FAIL | FAIL | 78/100 | **FAIL** |
| §7.5 저랭크 근사 | PASS | FAIL | 91/100 | **FAIL** |
| §7.6 AI 연결 | PASS | PASS | 96/100 | **PASS** |
| **평균** |  |  | **89.5/100** | **전체 FAIL** |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 현재 canonical `concept.json`의 여섯 section 객체와 `_workspace/refine/math-advanced-linalg-dimreduction/sections/`의 여섯 staging JSON은 정규화한 구조 diff가 없습니다. 이번 판정은 새 본문이나 자산 diff에 대한 판정이 아니라, 직전 PASS 판본을 2026-07-31 수식 설명·접기·접근성 기준으로 다시 연 기준선입니다.
- 직전 PASS의 핵심 자산 hash가 현재도 같습니다: `basis-span-dimension-states` `0fc5f00d…13b`, `svd-rotate-stretch-rotate-states` `d9dbd782…423`, `svd-factor-matrix-board` `8828cd40…034`, `recsys-latent-factors-states` `e3e81f8f…830`.
- 현재 index는 17개, 즉 interactive 16개와 숨김 legacy frames 1개입니다. 본문 visible ref는 16개이고 모두 index·`bound_section`·asset 파일과 일치합니다. 미노출 자산은 `svd-circle-to-ellipse-states` 하나뿐입니다.
- code 6개는 현재 backend NumPy 환경에서 stdout과 `static_output`이 6/6 exact입니다. 수학 판단을 가르는 주석은 인라인 주석까지 세면 §7.1~§7.6에 각각 3/4/2/4/2/2개이며, 단순 문법 번역이 아니라 기저 열, 고유벡터 열, reduced shape, 중심화·정렬·투영, rank-k 슬라이싱, 잠재좌표·cosine에 붙어 있습니다.

## 접힘 통독 검사

- 여섯 절 모두 collapse가 0개이므로 접힘 통독과 전체 통독이 같습니다. 핵심 정의나 하류 인용 앵커가 접기 안에 숨은 문제는 없습니다.
- 현재 추정 시간은 §7.1 11.03분, §7.2 10.00분, §7.3 12.49분, §7.4 9.76분, §7.5 9.64분, §7.6 13.56분입니다. §7.4·§7.5가 하한보다 조금 짧지만 완결성을 훼손한다는 증거는 아닙니다.
- §7.2의 특성방정식, §7.3의 수학/코드 표기 차이, §7.6의 세 응용은 선택적 보충 성격도 일부 있으나 현재 노출 분량이 15분을 넘거나 핵심 흐름을 끊지는 않습니다. collapse가 없다는 사실 자체는 FAIL 사유가 아닙니다.

## 하류 인용 보존 확인

- §7.1의 벡터 자체/기저 좌표 구분은 §7.2와 §7.6에 남아 있습니다.
- §7.2의 같은 고유직선과 부호 있는 배율은 §7.3·§7.4·§7.6에서 회수됩니다.
- §7.3의 입력/출력 공간, 비음수 특이값, 내림차순 순서는 §7.4·§7.5·§7.6에서 유지됩니다.
- §7.4의 EVR은 분산 몫이지 정보·레이블·거리 보존율이 아니라는 경계는 §7.5와 §7.6의 실무 판단으로 이어집니다. 다만 formula 블록의 `plain`만 이 의미와 충돌합니다.
- §7.5의 상위 k개 성분과 비용·품질 교환, 기존 행렬의 SVD 근사와 LoRA 업데이트 학습의 차이는 §7.6에 살아 있습니다.

## 수식 설명 재검사

### §7.1 — PASS

- 대표식 $v=P[v]_B$와 $[v]_B=P^{-1}v$의 `v`, `P`, 새 기저 좌표, 역행렬 역할이 접기 밖에서 정의됩니다.
- “새 축들을 어떤 비율로 섞으면 원래 벡터가 되는가”라는 말읽기, 30° 기저의 `[3.098, -0.634]`, `solve`와 복원 검산, 임베딩·PCA·whitening 경계가 한 흐름으로 닫힙니다.

### §7.2 — PASS

- $Av=\lambda v$의 세 기호, 람다의 읽기, 왼쪽/오른쪽 항 역할, $\lambda=3,0.5,-2$의 작은 수치 직관과 PCA·PageRank·spectral 사용 지점이 모두 노출됩니다.
- $\det(A-\lambda I)=0$은 행렬식·단위행렬과 찾으려는 값까지 설명되어 있습니다. 행렬식 계산 자체는 생략됐지만 이 절의 고유직선 판별 목표를 막지는 않습니다.

### §7.3 — FAIL

- $A=U\Sigma V^T$의 각 factor, 입력→비음수 스케일→출력 순서, $m,n$ 입력/출력 차원, 3×2 수치 fixture와 factor 행렬판은 정확합니다.
- 그러나 shape를 처음 푸는 핵심 문단이 “reduced SVD에서 rank를 $r$이라 하면”으로 시작하고, code 주석도 “$r=2$만 남아”라고 말합니다. `rank`가 독립 방향 수라는 정의는 다음 §7.5에서 처음 나옵니다. 대상 학습자는 왜 이 예에서 $r=2$이고 왜 $U_r,\Sigma_r,V_r^T$의 길이가 그렇게 잘리는지 이해할 전제 없이 shape 표기를 통과하게 됩니다. 이 때문에 숫자 행렬판의 핵심 학습 목표인 “왜 이 shape인가”가 단순 암기로 남습니다.

### §7.4 — FAIL

- $C u_i=\lambda_i u_i$는 `C`, $u_i$, $\lambda_i$와 방향/분산 역할을 정의하고, 같은 6점 code·공분산 판·PC1 투영으로 수치 검산됩니다.
- 핵심 공분산식 $C=\frac{1}{n-1}X_c^T X_c$에서는 `X_c`, `n`, `d`, 결과 shape는 나오지만, 전치한 행렬과 원래 행렬을 곱해 왜 특성끼리 함께 변하는 표가 되는지와 $n-1$이 맡는 역할이 말로 풀리지 않습니다. 바로 아래 code가 `np.cov`로 이 계산을 감추므로, 중학생 수준 학습자는 PCA가 어떤 표를 만들어 고유분해하는지 식과 코드 사이에서 연결하지 못합니다.
- 더 직접적인 정합 결함은 $\mathrm{EVR}_i=\lambda_i/\sum_j\lambda_j$의 `note`와 `vars`는 “$i$번째 축의 분산 몫”이라고 정확히 말하지만 `plain`은 “남긴 축의 **누적** 분산 몫”이라고 말하는 점입니다. 개별 EVR과 여러 축의 누적 EVR은 다른 값입니다. 현재 예시는 PC1 하나라 수치가 우연히 같지만, 여러 주성분을 고르는 실제 AI 판단에서 학습자가 두 기준을 혼동하게 됩니다.

### §7.5 — PASS

- $A\approx U_k\Sigma_kV_k^T$의 세 절단 조각과 $k$ 역할, 실제 5×4 rank-1/2 복원, 절대·상대 오차, 정확 저장량 $k(m+n)+k$의 항별 개수와 세 수치 예가 접기 밖에서 이어집니다.
- `Frobenius`가 셀별 차이를 어떤 방식으로 하나의 오차로 모으는 이름인지는 정의되지 않았습니다. 다만 상대오차와 실제 $A_k$가 함께 있어 “낮을수록 원본과 가깝다”는 이 절의 채택 판단은 가능하므로 남은 관찰로 둡니다.

### §7.6 — PASS

- 추천식의 `R`, 사용자/아이템 factor와 $k=2$ 수치 예, cosine 코드, LoRA 식의 $\Delta W,B,A,r,d,k$ shape와 4096/8 계산, spectral의 Fiedler 성분과 응용별 성공 지표가 노출됩니다.
- 수식이 추천·미세조정·그래프 군집의 어디에 쓰이는지와 “행렬 분해만으로 실제 성능을 보장하지 않는다”는 판단 경계까지 자체완결됩니다.

## 시각자료 독립 재검사

### 목적·2D/3D·행렬판 판단

- §7.1은 같은 벡터의 좌표 변화와 음수 좌표 경로를 2D로, 한/두/세 독립 방향의 span을 실제 3D로 나눠 맡깁니다. 깊이축이 결론을 가르는 곳에만 3D를 쓴 구성이 적절합니다.
- §7.2의 판단 변수는 변환 전후 화살표가 같은 원점 직선에 남는지와 방향별 $\lambda$입니다. 현재 2D가 직접적이며 3D를 더해야만 보이는 새 판단은 없습니다.
- §7.3은 $\mathbb R^2\to\mathbb R^3$ 입력/출력 공간 차이를 격자·출력 평면이 있는 3D로, shape·곱 순서·복원을 숫자 행렬판으로 분리했습니다. 단위원 반축 2.32/1.04와 code의 별도 9.5255/0.5143 fixture도 섞이지 않습니다.
- §7.4는 실제 code가 2D→1D 투영이므로 같은 6점의 산점·PC축·투영선을 2D로 보여 주는 편이 generic 3D보다 정확합니다. 공분산 숫자판과 고유값 막대도 동일 fixture입니다.
- §7.5의 heatmap은 원본/rank-1/rank-3 구조 손실을, 저장 블록은 정확한 factor 비용을 맡고, §7.6의 행렬·벡터·factor·그래프 도식은 각기 다른 판단을 맡습니다. 중복된 3D 장면은 필요하지 않습니다.

### 실제 렌더·상태·수학 검증

- 현재 HTML 16개는 backend venv의 `mathcheck.py`에서 **16/16 PASS**했습니다.
- headless Chromium에서 360×640과 772×640 각각 visible 16개·총 28상태를 실제 전환했습니다. 전 상태에서 가로 overflow 0, 문서 높이 640px 이내, console error 0입니다.
- 두 3D 자산은 360px 실제 런타임에서 재생 후 scene이 움직이고, 일시정지 뒤 250ms 동안 scene이 고정되며, reset 후 최초 scene HTML과 정확히 같아졌습니다. 단일 `▶/Ⅱ` 토글, `↻`, `TURN=20000`, 같은 SVG/viewBox 계약이 유지됩니다.
- visible 16개 자산의 120쌍을 본문 역할·fixture·색 의미 기준으로 다시 대조했습니다. 같은 계산으로 부르는 자산 사이 수치 충돌, 서로 다른 fixture를 같은 결과로 부르는 문면, 다음 상태 답 선노출은 찾지 못했습니다.

### 접근성 게이트 — FAIL

- `basis-change-states`, `basis-coordinates-path`, `eigenvector-direction-states`, `eigen-scale-arrows`, `singular-value-ranking`, `pca-principal-axes-states`, `pca-covariance-eigen`, `low-rank-reconstruction-states`의 문서 루트가 현재 `<html lang="en">`입니다. 이 8개는 본문·버튼·SVG 라벨이 주로 한국어이므로 한국어 스크린리더가 문서 언어 정보를 신뢰할 때 핵심 설명을 영어 발음 규칙으로 읽게 됩니다. 화면 판독성 PASS와 별개로 비시각 학습 경로가 같은 내용을 전달하지 못합니다. 영향 절은 §7.1~§7.5입니다.
- `pca-principal-axes-states`의 두 핵심 SVG accessible name은 `same six centered points and PC axes`, `six points projected onto PC1 with coordinates`로만 제공됩니다. §7.4에서 시각적으로는 점·축·투영이 보이지만, 한국어 스크린리더 경로에서는 이 절의 핵심 상태 차이가 한국어 설명과 직접 결속되지 않습니다.
- `svd-factor-matrix-board`의 accessible name도 `U Sigma Vt factors and reconstructed A`이고, 9개 다상태 자산의 group name은 `figure state`입니다. 전자는 §7.3의 핵심 숫자판을 영어 한 문장으로 축약하고 후자는 상태 제어의 목적을 한국어로 식별하지 못하게 하지만, 앞의 문서 언어 결함에 포함해 별도 중복 FAIL로 세지 않았습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 수치·기하 재발 없음. §7.4 EVR의 `plain`과 같은 formula 내부 문면 충돌은 본문 결함으로 확인했습니다.
2. **목록·판본 어긋남** — 없음. SVD 세 fixture, PCA 한 6점 fixture, 저랭크 두 크기 fixture가 명시적으로 분리됩니다.
3. **인용 문자열이 화면에 없음** — 시각 DOM에는 모두 존재합니다. 접근성 트리에서는 PCA 상태명이 한국어 본문과 같은 언어로 존재하지 않는 결함이 있습니다.
4. **결론을 가르는 변수가 화면에 없음** — 수치 화면에는 없음. §7.3 본문에서 shape를 가르는 `r`의 개념 전제가 선행하지 않는 결함이 있습니다.
5. **고정 높이·좁은 폭 잘림** — 360/772 실제 렌더에서 재발 없음.
6. **같은 문자열의 색 충돌** — 120쌍에서 재발 없음.
7. **무출처 빈도·최상급 단정** — 새 결함 없음.
8. **순서 없는 것에 순서 주장** — SVD 작용 순서와 장의 교육 순서가 구별되어 있습니다.
9. **자산 간 상호작용** — 수치·역할 충돌 없음. 언어 메타데이터와 accessible name 품질은 생성 방식에 따라 갈립니다.
10. **“반영했다”의 실제 반영** — 직전 code exact, hash, mathcheck, 3D 제어, viewport 주장은 재현됐습니다. 접근성 PASS를 주장한 보고는 없었습니다.

## 아쉬운 점

1. **[중대] §7.3 flow[8]·code 주석 / reduced SVD의 `rank r`** — `r`이 왜 독립 방향 수이고 이 예에서 왜 2인지 배우기 전에 shape 설명의 기준으로 사용됩니다. 이 때문에 학습자는 $U_r,\Sigma_r,V_r^T$의 shape를 원리로 이해하지 못하고 외워야 합니다.
2. **[중대] §7.4 flow[7] / 공분산식의 항별 의미** — $X_c^TX_c$와 $n-1$이 각각 무엇을 계산하는지 빠져 있어 공분산 행렬이 데이터로부터 만들어지는 과정이 `np.cov`라는 블랙박스로 남습니다. PCA의 “평균을 빼고 퍼짐을 구한다”는 핵심 연결이 식에서 끊깁니다.
3. **[중대] §7.4 flow[20] / EVR formula의 `plain`** — 같은 formula 블록이 $i$번째 축의 비율과 남긴 축의 누적 비율을 동시에 뜻한다고 말합니다. PC를 여러 개 남길 때 서로 다른 두 판단값을 같은 것으로 오해하게 합니다.
4. **[중대] §7.1~§7.5의 matplotlib HTML 8개 / 문서 언어·accessible name** — 화면의 한국어 학습 내용을 영어 문서로 선언하고 일부 핵심 상태를 영어 이름으로만 제공합니다. 스크린리더 학습자는 화면을 보는 학습자와 같은 기저·고유직선·SVD 순위·PCA 투영·저랭크 복원 판단에 도달하기 어렵습니다.

## 남은 관찰 (PASS 사유 아님)

- §7.3의 `Frobenius 에너지`와 §7.5의 `Frobenius 오차`는 계산 원리가 정의되지 않았습니다. 현재는 실제 복원 행렬과 상대오차가 판단을 보완하므로 독립 FAIL로 올리지 않았습니다.
- §7.2의 특성방정식은 이 절의 핵심 목표보다 한 단계 깊지만 분량과 흐름을 실제로 깨지는 않습니다. collapse 필요 여부는 리더 판단 경계입니다.
- 이번 Chromium 검증은 canonical HTML standalone 렌더입니다. localhost 제품 route의 iframe·frontend sync·API 반영을 통과했다고 주장하지 않습니다.

## 자가신고 0건에 대한 판단

이번 재검수 라운드에 별도 저자 자기보고는 없습니다. 직전 두 PASS 보고의 code·수치·hash·렌더·3D 제어 주장은 현재 파일과 실행 결과로 다시 확인했습니다.

## 잘 된 점 (되돌리지 말 것)

- §7.1의 같은 벡터/다른 좌표, 실제 $\operatorname{span}(b_1,b_2)$ 평면, 음수 좌표 경로와 30° fixture를 유지합니다.
- §7.2의 일반 벡터/고유직선 비교, $\lambda=3,1$, 음의 고유값과 부호 임의성, `Av | λv` 검산을 유지합니다.
- §7.3의 실제 $\mathbb R^2\to\mathbb R^3$ 공간, 단위원→2.32/1.04 타원, 출력 열공간 평면, 별도 3×2 숫자 행렬판과 fixture 경계를 유지합니다.
- §7.4의 code와 같은 6점, PC1·PC2·점별 투영, $\lambda_1=8.512$, $\lambda_2=0.063$, EVR=분산 몫이며 거리·레이블 보존율은 아니라는 경계를 유지합니다.
- §7.5의 실제 $A_k$, 절대/상대 오차 구분, 정확 저장량 10/20·73/219·100,050과 작은 특이값이 항상 노이즈는 아니라는 경계를 유지합니다.
- §7.6의 관측 재구성/미관측 추천 경계, 사용자 쌍 cosine 라벨, LoRA 16,777,216 대 65,536, Fiedler 성분과 부호 임의성을 유지합니다.
- code 6개의 현재 수학 판단 중심 주석과 exact `static_output`을 유지합니다.
- 16개 HTML의 수학 claim, 360/772 반응형 배치, 두 3D 자산의 단일 토글·reset·20초 동일 장면 회전 계약을 되돌리지 않습니다.
- section id·title·citations, index 17개 불변식, 숨김 legacy frames/source 이력을 삭제하거나 되돌리지 않습니다.

## 자동·실행 검증 증거

- `validate_concept`: violations 0
- code stdout == `static_output`: 6/6 exact
- `mathcheck.py`: visible HTML 16/16 PASS
- index/ref/bound/asset: visible 16/16 PASS, unreferenced legacy 1개
- actual Chromium: 360×640·772×640, 각 28상태, horizontal overflow 0, height 640px 이내, console error 0
- 3D runtime at 360px: 두 자산 모두 move PASS, pause hold PASS, reset exact PASS
- current accessibility metadata: `lang="en"` 8개, 영어 핵심 SVG accessible name 3건, generic `figure state` group name 9개
