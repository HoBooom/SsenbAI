# Round 2 독립 재검증 — `math/advanced-linalg-dimreduction`

## 판정: PASS

Round 1의 학습 방해 결함 5건이 모두 실제 source·HTML·본문·code·브라우저 렌더에서 해소됐습니다. SVD는 reduced 누적 곱 하나로 shape가 성립하고, PCA는 본문이 부르는 비례 막대와 실제 3D 투영 공간을 보여 주며, 저랭크 저장량은 code까지 exact 판본으로 통일됐습니다. 360px 13개 자산·21상태의 핵심 문면도 판독 가능한 크기로 남았습니다. 새로 발생한 학습 방해 결함은 없습니다.

점수는 진단값이며 PASS의 실제 근거는 `## 아쉬운 점` 0건입니다.

| 절 | Round 2 점수 | 게이트 | 핵심 근거 |
|---|---:|---|---|
| 1. 벡터 공간과 기저 | 95/100 | PASS | 직교 좌표변환/whitening 경계 보존, 360px 두 플롯 라벨 13px 확인 |
| 2. 고유값과 고유벡터 | 96/100 | PASS | 같은 직선·부호 있는 배율 보존, 360px 두 플롯 판독성 회복 |
| 3. SVD | 94/100 | PASS | reduced 누적 곱과 모든 중간 shape 성립, full/reduced 혼용 제거 |
| 4. PCA | 95/100 | PASS | EVR 범위 보존, 비례 막대와 실제 3D 투영 공간 확인 |
| 5. 저랭크 근사 | 95/100 | PASS | code·stdout·본문·두 자산이 exact 저장식으로 일치 |
| 6. AI 연결 | 96/100 | PASS | 관측 재구성/holdout 경계 보존, 360px 추천·Fiedler 수치 판독 가능 |

장 평균 진단 점수는 **95.2/100**입니다.

## Round 1 지적 해소 확인

| Round 1 지적 | Round 2 직접 확인 | 판정 |
|---|---|---|
| SVD 단일-factor 파이프라인과 full/reduced shape 충돌 | 세 상태가 `x(2×1)→Vᵀ(2×2)→z(2×1)→Σr(2×2)→w(2×1)→Ur(3×2)→Ax(3×1)`을 누적해 보여 줍니다. source·HTML·렌더에서 `U:3×3`, `Σ:3×2`는 0건입니다. | 해소 |
| PCA 본문이 자산에 없는 막대 높이를 지시 | `pca-covariance-eigen`이 같은 선형 눈금에서 λ1=8.512와 λ2=0.063의 비례 막대를 렌더합니다. 본문의 “막대 높이”와 실제 화면이 일치합니다. | 해소 |
| “3D 관점”이 실제 3D 공간을 보여 주지 않음 | 첫 상태에 x/y/z축, 깊이 격자 14줄, z=0 투영면, 3D 점 7개와 투영점 7개, 수직 손실선이 존재합니다. 같은 (x,y), 다른 z의 두 점이 평면에서 겹치는 관계가 실제 화면에서 읽힙니다. | 해소 |
| exact 저장식과 code/static 9/18 충돌 | §5 code가 `k*(m+n)+k`를 실행하고 stdout/static_output이 10/20으로 일치합니다. rank-2는 원본 20과 같아 압축 이득이 없다는 해설도 주 흐름에 노출됩니다. | 해소 |
| 360px 내부 SVG 문면 판독 불가 | 13개 자산·21상태 전수 측정에서 route-C 핵심 text 높이 13px, direct 주요 text 11.5px, 보조 text 최소 9.5px입니다. 수평·수직 overflow는 0건이며 실제 스크린샷에서도 수치와 축을 읽을 수 있습니다. | 해소 |

## 직전 판본 대비 diff 요약 (직접 확인한 것)

- Round 2는 §3·§4·§5의 반려 지점과 13개 HTML의 모바일 판독성 규칙을 변경했습니다. §1·§2·§6의 본문 의미는 Round 1 PASS 판본을 보존했습니다.
- `id`, `title`, `binds_cells`, `citations`는 6/6 baseline과 동일합니다.
- code 변경은 §5 한 블록뿐입니다. 나머지 5개 code는 baseline과 같으며, 현재 6개 code의 실행 stdout은 `static_output`과 6/6 exact 일치합니다.
- §3은 reduced convention만 사용합니다. visual과 본문은 `U_r:m×r`, `Σ_r:r×r`, `V_r^T:r×n`으로 일치하고, square full U/V에서만 determinant·반사를 말할 수 있다는 범위를 주 흐름에 명시합니다.
- §4 `pca-principal-axes-states`의 첫 상태는 direct 3D 투영 도식, 둘째 상태는 기존 `default_rng(1)` 2D→1D fixture입니다. EVR 93.6%와 code fixture EVR 99.3%는 계속 별개로 유지됩니다.
- §5 code는 rank-1/2 정확 저장량을 10/20으로 출력합니다. visible의 73/219/100,050과 모두 `k(m+n)+k` 한 식에서 나옵니다.
- 분량 추정은 §1 9.5분, §2 10.0분, §3 10.8분, §4 9.6분, §5 9.2분, §6 11.9분으로 평균 약 10.2분입니다. collapse와 notebook 셀은 0개입니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

6개 절 모두 collapse가 0개라 접힘 통독과 전체 통독이 같습니다.

- §1은 벡터/좌표 구분과 직교 회전/whitening의 거리 경계를 완결합니다.
- §2는 같은 고유직선, 부호 있는 배율, 음의 고유값 뒤집힘을 완결합니다.
- §3은 입력 ℝ²에서 출력 ℝ³까지 reduced SVD의 중간 벡터와 shape를 순서대로 완결합니다.
- §4는 EVR의 분산 의미, 3D→2D와 2D→1D 투영 손실, downstream 검증을 완결합니다.
- §5는 exact 저장 비용과 복원 품질을 한 판본으로 완결합니다.
- §6은 추천 재구성/미관측 평가, LoRA, spectral의 서로 다른 성공 지표를 완결합니다.

접힌 내용에 의존하거나 접기 밖에서 설명되지 않은 핵심 전제는 없습니다.

## 하류 인용 보존 확인

- §1의 “벡터 자체와 기저 좌표는 다르다”는 §2와 §6에 살아 있습니다.
- §2의 “같은 직선과 부호 있는 배율”은 §3·§6에서 정확히 회수됩니다.
- §3의 “입력·출력 두 공간과 비음수 전달 크기”는 §4·§5·§6에 살아 있고, Round 2 visual의 shape도 이 앵커와 일치합니다.
- §4의 “EVR은 분산 몫이며 레이블·거리 보존을 보장하지 않는다”는 §5·§6에 살아 있습니다.
- §5의 “상위 k 비용·품질 교환과 LoRA 낮은 rank 업데이트”는 §6에 살아 있습니다.
- Round 2 수정 때문에 하류 역참조가 허위가 된 사례는 없습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — 재발 없음**: SVD shape, PCA 비례 막대, 3D 투영 관계, 저랭크 저장량을 직접 계산·렌더해 일치함을 확인했습니다.
2. **목록·판본 어긋남 — 재발 없음**: SVD는 reduced 하나, 저장량은 exact 하나입니다. PCA 93.6/99.3은 서로 다른 fixture라고 본문이 계속 구분합니다.
3. **인용 문자열이 화면에 없음 — 재발 없음**: SVD 3개·PCA 2개 상태 라벨이 본문 대괄호 문면과 일치하며, PCA 본문이 부르는 λ 막대와 값도 화면에 있습니다.
4. **결론을 가르는 변수가 화면에 없음 — 재발 없음**: SVD 중간 벡터, PCA z축·투영면·수직 손실, λ 막대, 추천 관측 여부, Σ 저장량이 화면에 노출됩니다.
5. **좁은 폭 잘림 — 재발 없음**: 360×640과 768×640에서 21상태 전부 수평·수직 overflow 0, 상태 전환 layout jump 0입니다. 360px 핵심 text 크기도 직접 측정했습니다.
6. **같은 문자열의 색 충돌 — 재발 없음**: visible 13개의 78쌍에서 primary/orange/accent 의미가 뒤집히는 사례는 없습니다.
7. **무출처 빈도·최상급 단정 — 새 결함 없음**: Round 2에 새 세계 빈도·최상급 판단을 추가하지 않았습니다.
8. **순서 없는 것에 순서 주장 — 재발 없음**: SVD 세 상태는 실제 누적 행렬곱 순서이고 chapter map은 교육 흐름임을 note에서 한정합니다.
9. **자산 간 상호작용 — 재발 없음**: PCA 본문↔비례 막대, 저랭크 code↔두 visual, SVD 본문↔세 상태를 함께 읽어 같은 판본임을 확인했습니다.
10. **“반영했다”의 실제 반영 — 재발 없음**: source, 생성 HTML, 실제 브라우저, mathcheck, code stdout에서 저자 보고의 다섯 수정이 모두 재현됐습니다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- §3 TL;DR과 formula note는 일반 full SVD의 U/V 반사 가능성을 먼저 말하고, 뒤 본문에서 reduced U의 열 직교와 full square U/V의 determinant 범위를 구분합니다. 현재 순서로도 오개념 없이 회수되지만 이 범위 구분은 이후 압축 과정에서 지우면 안 됩니다.
- 360px direct 자산의 보조 문면 최소 높이는 9.5px입니다. 이번 실제 렌더에서는 읽을 수 있었고 핵심 수치·축은 11.5~13px라 FAIL 사유가 아닙니다. 이후 문면을 늘리면 다시 판독성이 무너질 수 있습니다.
- 3D PCA는 수치 플롯이 아니라 투영 관계를 설명하는 기하 도식입니다. 현재 목적에는 맞고, 둘째 상태의 수치 fixture와 역할이 분리되어 있습니다.

## 자가신고 10건에 대한 판단

1. **SVD shape·PCA 막대·3D 투영·저장량 재확인** — 일치. 독립 계산과 실제 렌더에서 모두 확인했습니다.
2. **SVD reduced 하나·저장량 exact 하나** — 일치. 금지된 full shape 문자열과 9/18 storage 문자열은 0건입니다.
3. **SVD/PCA 상태 라벨과 본문 일치** — 일치. 실제 DOM과 본문 문면을 대조했습니다.
4. **결론 변수 노출** — 일치. 중간 벡터, z축·투영면, λ 막대, Σ 비용이 화면에 있습니다.
5. **360px overflow·글자 크기** — 일치. 21상태 전수 측정에서 overflow 0, 핵심 문면 11.5~13px를 재현했습니다.
6. **색 규약 유지** — 일치. Round 1에서 통과한 색 의미가 유지됩니다.
7. **새 무출처 단정 없음** — 일치합니다.
8. **SVD 실제 누적 순서** — 일치. 각 상태의 DOM text와 행렬 shape가 앞 결과를 입력으로 받습니다.
9. **PCA·저랭크 자산 쌍 대조** — 일치. 본문·code·visual 판본 충돌이 없습니다.
10. **source→HTML→브라우저→mathcheck 실제 반영** — 일치. 재생성 전후 13 HTML SHA-256 diff 0, mathcheck 13/13 PASS입니다.

## 자동·렌더 검증 증거

- `mathcheck.py`: visible HTML 13/13 PASS
- source 재실행: 13개 HTML SHA-256 before/after diff 0
- code 실행: stdout == `static_output` 6/6
- index: 14 = interactive 13 + hidden frames 1
- flow: visible ref 13, unique 13, dangling 0, `bound_section` 불일치 0
- history: backup source 13, legacy WebP 24
- CSP: 외부 script/link, `eval`, `Math.random`, `Date.now` 0건
- browser 360×640·768×640: 13개 자산·21상태 overflow 0, 상태 전환 정상, 자산 URL console error 0
- `git diff --check`: PASS

## 잘 된 점 (되돌리지 말 것)

- §1의 직교 좌표변환과 whitening 재스케일·거리 변화 경계를 보존합니다.
- §2의 같은 고유직선, 부호 있는 배율, 음의 고유값 뒤집힘을 보존합니다.
- §3의 reduced 누적 shape `x→Vᵀ→z→Σr→w→Ur→Ax`와 중간 벡터를 보존합니다.
- §3의 reduced U 열 직교와 square full U/V의 determinant·반사 범위 구분을 보존합니다.
- §3의 비음수 특이값, Frobenius 복원 순서와 과제 중요도 분리를 보존합니다.
- §4의 x/y/z축, 깊이 격자, z=0 투영면, 3D 점↔투영점 수직 손실선과 겹침 장면을 보존합니다.
- §4의 λ1/λ2 같은 선형 눈금 막대와 숫자 라벨, EVR=분산 몫 경계를 보존합니다.
- §4의 93.6/99.3 fixture 분리와 평균 중심화→공분산→`eigh`→정렬→EVR→투영 흐름을 보존합니다.
- §5 code의 exact `k(m+n)+k`, stdout 10/20, rank-2 압축 이득 없음 설명을 보존합니다.
- §5 visible의 73/219/100,050, 동일 색척도, 37%/6% 오차를 보존합니다.
- §5의 기존 행렬 SVD 근사와 LoRA 업데이트 학습의 차이를 보존합니다.
- §6의 관측 u1–C=1과 재구성 1.18, holdout 경계, 응용별 성공 지표, Fiedler 전체 부호 임의성을 보존합니다.
- 360px route-C 14px·direct 핵심 22 viewBox-unit 판독성 규칙과 768px 580px 폭 상한을 보존합니다.
- interactive 13 + hidden frames 1, backup source 13, legacy WebP 24, deterministic generation 계약을 보존합니다.
