# 7장 수식 설명·시각자료 R1 독립 재검증 — 2026-07-31

## 판정: PASS

기준선의 학습 방해 결함 네 축이 실제 staging 본문과 생성 자산에서 모두 해소됐습니다. §7.3은 `rank r`를 shape보다 먼저 정의하고 현재 3×2 fixture에서 `r=2`인 이유를 숫자로 확인하게 하며, §7.4는 공분산 곱의 칸별 의미와 개별·누적 EVR을 분리합니다. 대상 matplotlib HTML 8개의 문서 언어와 PCA 두 상태의 accessible name도 한국어로 생성됩니다. 기존 수치 fixture, code 출력, 하류 인용, 3D 제어, index 연결에는 회귀가 없습니다.

점수는 진단값이며 실제 게이트는 학습 방해 결함의 존재 여부입니다.

| 절 | 콘텐츠 | 시각자료 | 점수 | 최종 |
|---|---|---|---:|---|
| §7.1 벡터 공간과 기저 | PASS | PASS | 97/100 | **PASS** |
| §7.2 고유값과 고유벡터 | PASS | PASS | 97/100 | **PASS** |
| §7.3 SVD | PASS | PASS | 97/100 | **PASS** |
| §7.4 PCA | PASS | PASS | 96/100 | **PASS** |
| §7.5 저랭크 근사 | PASS | PASS | 96/100 | **PASS** |
| §7.6 AI 연결 | PASS | PASS | 96/100 | **PASS** |
| **평균** |  |  | **96.5/100** | **전체 PASS** |

## 기준선 결함 해소표

| 기준선 결함 | 직접 확인한 R1 결과 | 판정 |
|---|---|---|
| §7.3 reduced SVD가 정의 전 `rank r`에 의존 | `r`을 “0이 아닌 크기로 전달되는 서로 독립인 방향 수 = 0이 아닌 특이값 수”로 먼저 정의하고, `[9.5255, 0.5143]`이 모두 0이 아니므로 `r=2`라고 연결함. 이어지는 $U_r,\Sigma_r,V_r^T$ shape와 code 주석도 같은 근거를 사용함 | 해소 |
| §7.4 공분산식의 항별 의미 부재 | $X_c^TX_c$의 $(i,j)$칸을 샘플별 중심화 특성의 곱의 합으로 풀고, 대각=분산·비대각=공분산·`np.cov`의 $n-1$ 기준까지 주 흐름에서 연결함 | 해소 |
| §7.4 개별 EVR을 누적 EVR로 설명 | formula의 `plain`이 $i$번째 축 하나의 몫으로 바뀌고, 누적값은 $\sum_{i=1}^{k}\mathrm{EVR}_i$로 별도 정의됨. 한 축 예시에서만 둘이 99.3%로 같다는 경계도 명시됨 | 해소 |
| matplotlib HTML 8개의 `lang=en`, PCA 두 SVG 영어 accessible name | 대상 8개 모두 `lang=ko`, `lang=en`·`figure state` 잔존 0. PCA 두 상태는 각각 한국어 accessible name을 가지며 실제 상태 전환 후에도 확인됨 | 해소 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 본문 변경은 staging §7.3의 rank/shape 문단과 code 주석, §7.4의 공분산·EVR 설명에 한정됩니다. §7.1·§7.2·§7.5·§7.6 staging은 canonical과 구조적으로 같습니다.
- executable code와 `static_output`은 여섯 절 모두 보존됐습니다. 현재 backend NumPy 환경에서 stdout이 6/6 문자 단위로 일치합니다.
- 대상 matplotlib 8개는 장 로컬 source를 재실행해 저장 HTML과 동일한 결과가 나오는 결정론 경로를 확인했습니다. `pca-principal-axes-states` wrapper는 현재 6점·EVR 99.3% builder를 실행합니다.
- index는 17개(visible interactive 16개 + 숨김 legacy 1개)이고, visible ref 16개는 index·`bound_section`·asset과 16/16 일치합니다. 미노출 항목은 기존 `svd-circle-to-ellipse-states` 하나뿐입니다.

## 접힘 통독 검사

- 여섯 절 모두 collapse가 0개라 접기 없이 읽는 경로와 전체 경로가 같습니다. 정의·수치 근거·AI 사용 지점·실무 판단이 숨겨지지 않았습니다.
- R1 추정 시간은 §7.1 11.03분, §7.2 10.00분, §7.3 12.82분, §7.4 10.52분, §7.5 9.64분, §7.6 13.56분입니다. §7.5만 하한보다 조금 짧지만 장 평균은 11.26분이고 완결성을 해치지 않습니다.
- §7.3의 rank 정의는 shape 직전에, §7.4의 공분산 해설은 code 직전에 놓여 처음 읽는 학습자가 전제 없이 다음 블록으로 넘어가는 단절이 사라졌습니다.

## 하류 인용 보존 확인

- §7.1의 벡터/기저 좌표 구분, §7.2의 같은 고유직선과 방향별 배율, §7.3의 입력·출력 공간 및 내림차순 특이값, §7.4의 EVR=분산 몫 경계, §7.5의 비용·품질 교환과 LoRA 구분이 뒤 절에서 계속 회수됩니다.
- SVD 공간 fixture `2.32/1.04`와 code fixture `9.5255/0.5143`, PCA의 6점 fixture `8.512/0.063`·EVR 99.3%, 저랭크와 LoRA 수치 앵커가 그대로입니다.
- section id·title·citations와 “스스로 확인하기를 되살리지 않음” 결정도 보존됐습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 재발 없음. §7.3·§7.4 수치와 자산 claim이 일치합니다.
2. **목록·판본 어긋남** — 없음. 서로 다른 SVD fixture를 별도 예시로 계속 구분합니다.
3. **인용 문자열이 화면에 없음** — 대상 상태·라벨·수치가 실제 DOM과 접근성 이름에 존재합니다.
4. **결론을 가르는 변수가 화면에 없음** — `r=2`, 공분산의 대각/비대각, 개별/누적 EVR이 주 흐름에 드러납니다.
5. **고정 높이·좁은 폭 잘림** — actual Chrome 360×640·772×640에서 각 28상태, 가로·세로 overflow 0입니다.
6. **같은 문자열의 색 충돌** — visible 16개 120쌍에서 새로운 의미색 충돌이 없습니다.
7. **무출처 빈도·최상급 단정** — 새 결함 없음.
8. **순서 없는 것에 순서 주장** — SVD 작용 순서와 특이값 정렬 순서가 구분됩니다.
9. **자산 간 상호작용** — index·fixture·상태 간 충돌과 다음 상태 답 선노출이 없습니다.
10. **“반영했다”의 실제 반영** — 본문·접근성·수치·렌더 주장은 재현됐습니다. 단, 저자 보고서 문장 한 곳의 오기는 아래에 별도 기록합니다.

## 아쉬운 점

학습을 실제로 방해해 다음 라운드를 요구할 결함은 없습니다.

## 남은 관찰 (PASS 사유 아님)

- §7.4의 “$n-1$로 나누어 평균 크기로 맞춘다”는 표본 공분산의 계산 역할을 따라가기에는 충분하지만, 평균 중심화로 자유도 하나가 줄어드는 이유까지 설명하지는 않습니다. PCA의 현재 학습 목표를 막지 않아 비차단 관찰로 둡니다.
- 이번 범위 밖 direct SVG의 `svd-factor-matrix-board` accessible name 한 건과 일부 direct 다상태 자산의 group name `figure state`는 여전히 영어입니다. 문서 언어·상태 버튼·본문 설명은 한국어이고 같은 SVD 숫자는 code 출력에도 존재해 이번 판본의 학습 목표를 막지는 않지만, 후속 접근성 일괄 정리 후보입니다.
- 이번 actual Chrome 검증은 canonical standalone HTML입니다. frontend mirror·API·localhost 제품 iframe 반영을 통과했다고 주장하지 않습니다.

## 자가신고 13건에 대한 판단

- 범위, 본문 변경 3건, 접근성 변경 3건, JSON/validator, code exact, mathcheck, source 재실행, Chrome, index 보존 주장은 실제 파일과 실행으로 확인됐습니다.
- 저자 보고서 §7.3에는 `[9.5255, 0.5143]` 두 값이 “모두 0이어서 $r=2$”라고 적힌 오기 1건이 있습니다. 실제 staging 본문과 code 주석은 정확히 “모두 0이 아니므로”라고 쓰며 계산도 맞습니다. 자기보고와 실제의 불일치이지만 학습자 노출 콘텐츠 결함은 아니므로 PASS를 뒤집지 않습니다.

## 잘 된 점 (되돌리지 말 것)

- §7.3에서 rank 정의→현재 수치로 `r=2` 확인→reduced shape→숫자 행렬판으로 이어지는 선행 관계를 유지합니다.
- §7.4에서 중심화→$X_c^TX_c$의 칸별 의미→공분산 행렬→고유분해→개별 EVR→누적 EVR→downstream 검증으로 이어지는 흐름을 유지합니다.
- PCA의 EVR을 정보·레이블·거리 보존율로 읽지 않는 경계와 SVD의 서로 다른 두 fixture를 섞지 않는 경계를 유지합니다.
- 대상 matplotlib 8개의 `lang=ko`·한국어 상태 group name, PCA 두 SVG의 한국어 accessible name을 유지합니다.
- code 6개의 수학 판단 중심 주석과 exact `static_output`, mathcheck 16/16, 360/772 반응형 28상태, 3D 단일 재생/일시정지 토글·reset·20초 동일 장면 회전 계약을 되돌리지 않습니다.
- index 17개 불변식, visible ref 16개 연결, 숨김 legacy 자산과 source/frame 이력을 유지합니다.

## 자동·실행 검증 증거

- staging JSON parse 및 canonical 메모리 병합 `validate_concept`: violations 0
- code stdout == `static_output`: 6/6 exact
- `mathcheck.py`: visible HTML 16/16 PASS
- 대상 matplotlib source 재실행: 8/8 결정론 PASS
- index/ref/`bound_section`/asset: visible 16/16 PASS, 숨김 legacy 1개
- actual Chrome: 360×640·772×640, 각각 28상태, overflow 0, console error 0
- PCA actual Chrome 360px: 두 SVG 모두 330×227.578px, 한국어 accessible name 확인
- 3D runtime: 두 자산 모두 move PASS, pause hold PASS, reset angle·scene HTML exact PASS
