# 7장 코드·시각자료 후속 개선 — 저자 Round 1

## 자기 판정

저자 범위의 source·staging·HTML·index 수정은 완료했습니다. 코드 실행 출력, 수학 claim, 재생성 결정론, 참조·바인딩은 통과했습니다. 다만 실제 제품 iframe의 772×640·360×640 검사는 canonical 병합과 frontend 동기화 전이라 수행하지 못했습니다. 따라서 viewport는 저자 자가 PASS로 선언하지 않고 **통합 검증 대기**로 남깁니다.

## 직전 확정본에서 보호한 것

- section `id`·`title`·`citations`, §7.1의 30° 기저 수치와 whitening 경계, §7.2의 같은 고유직선·음의 고유값·부호 임의성, §7.3 reduced shape와 반사 범위, §7.4의 EVR 경계와 평균 중심화, §7.5 exact 저장식과 LoRA 구분, §7.6의 관측/holdout·Fiedler 부호 임의성을 유지했습니다.
- 숨김 `svd-circle-to-ellipse-states`와 legacy source/frame 이력은 삭제하지 않았습니다.
- 기존 2D `basis-change-states`, `basis-coordinates-path`, `eigenvector-direction-states`, `eigen-scale-arrows`는 목적이 명확해 교체하지 않았습니다.

## 섹션별 변경

### §7.1 벡터 공간과 기저

- code `#` 주석 0→3개: `P`의 열이 기저축이라는 의미, `solve`가 좌표를 구하는 단계, `P @ coords_B` 복원 검산을 표시했습니다.
- 기존 두 2D 자료는 같은 벡터의 좌표변환과 음수 좌표 경로 역할을 보호했습니다.
- 신규 `basis-span-dimension-states`를 추가했습니다. `[한 방향 — 직선] → [두 방향 — 평면] → [세 방향 — 공간]`에서 독립 방향 수가 span과 차원을 결정하는 별도 판단을 맡습니다.
- 3D 근거: 좌표변환은 2D가 더 명확하지만, 세 번째 방향이 평면 밖으로 나와야 $\mathbb R^3$를 채운다는 결론은 깊이축이 실제 판단 변수입니다.

### §7.2 고유값과 고유벡터

- code `#` 주석 1→4개: `eigvecs` 열 대응, 열 선택, $Av=\lambda v$ 검산 경계를 드러냈습니다.
- `static_output`을 `λ=... | Av: ... | λv: ...`로 라벨링하고 실제 실행값과 함께 갱신했습니다.
- 3D는 추가하지 않았습니다. 현 fixture는 $2\times2$이고 판정 기준이 “원점을 지나는 같은 직선”이므로, 3D 투영은 새 정보를 주지 않고 가림과 원근 해석만 늘립니다. 세 독립 방향의 3D 판단은 §7.1 자산에 집중했습니다.

### §7.3 SVD

- code `#` 주석 0→2개: reduced shape와 `s`→`diag(s)` 결정을 표시했습니다. 출력에 `reconstructed A`, `matches A` 라벨을 붙였습니다.
- 기존 `svd-rotate-stretch-rotate-states`를 실제 기하 3D로 교체했습니다. `[입력 방향 — V^T]`의 $\mathbb R^2$ 원, `[비음수 전달 — Σ]`의 $2.32/1.04$ 타원, `[출력 평면 — U]`의 $\mathbb R^3$ 기울어진 열공간 평면을 같은 SVG scene에서 봅니다.
- 신규 `svd-factor-matrix-board`는 코드와 같은 $A=[[1,2],[3,4],[5,6]]$, 특이값 `[9.5255,0.5143]`, 실제 $U_r,\Sigma_r,V_r^T$ 숫자와 `(3×2)(2×2)(2×2)=(3×2)` 복원을 맡습니다. 본문에 “위 코드와 같은 계산을 시각화한 보조 자료이며 literal notebook output이 아님”을 명시했습니다.
- `singular-value-ranking`의 `[9.5,6.1,2.9,1.4,0.8,0.4]`는 큰 행렬의 별도 순위 예시라고 명시해 코드 fixture와 분리했습니다.

### §7.4 PCA

- code `#` 주석 0→4개: 중심화·공분산, `eigh` 정렬, 첫 열 PC1, `Xc @ pc1` 투영을 표시했습니다.
- generic `z=0` 좌표 삭제 장면을 제거했습니다. `pca-principal-axes-states`를 코드와 같은 6점 fixture의 실제 2D 산점으로 교체했습니다.
- `[6점과 주성분 축]`은 PC1 `[0.638,0.770]`, $\lambda=[8.512,0.063]`을, `[PC1 위 투영]`은 여섯 투영선·투영점·좌표를 같은 축에서 보여 줍니다. `pca-covariance-eigen`의 숫자판과도 같은 fixture입니다.
- 3D 미채택 근거: 이 코드가 수행하는 과제는 2D→1D이며, 데이터가 선택한 축과 `Xc @ pc1`의 동일성을 확인하는 데 2D 동일축이 가장 직접적입니다. 임의 3D→좌표평면 삭제를 PCA라고 부르는 오개념을 없애는 쪽을 우선했습니다.

### §7.5 저랭크 근사

- code `#` 주석 0→2개: 상위 $k$ 슬라이싱과 $k(m+n)+k$의 $\Sigma$ 포함을 표시했습니다.
- `static_output`에 원본 $5×4$, 실제 rank-1 $A_k$, rank-2 $A_k$를 모두 노출했습니다.
- `explanation_md`에 GFM 표를 추가했습니다: 절대 Frobenius `7.12/1.31`, 상대 Frobenius `45.9%/8.4%`, 저장량 `10/20`을 구분합니다.
- 앞 36×36 히트맵의 `37%/6%`는 별도 fixture의 상대오차임을 명시했습니다. 3D는 추가하지 않았습니다. 이 난점은 벡터 공간보다 동일 색척도 행렬 히트맵·실제 숫자 행렬이 직접적입니다.

### §7.6 AI 연결

- code `#` 주석 0→2개: $U_k\Sigma_k$가 사용자 잠재좌표라는 의미와 cosine의 각도 정의를 표시했습니다.
- 출력에 `cos(u1, u2): 0.991`, `cos(u1, u3): 0.402` 라벨을 추가했습니다.
- `recsys-latent-factors-states`에 `[사용자 잠재벡터와 각도]` 상태를 추가해 동일 `taste` 세 벡터와 두 cosine을 기하적으로 결속했습니다. 기존 관측 u1–C=1, 재구성 1.18, holdout 경계는 유지했습니다.
- 신규 `lora-update-factor-blocks`를 배치했습니다. `[전체 업데이트]` 16,777,216개와 `[LoRA 두 조각]` $B(4096×8)A(8×4096)$ 65,536개(약 0.39%)를 비교하며, “기존 행렬 SVD 근사”와 “업데이트를 처음부터 낮은 rank로 학습”의 차이를 화면과 본문에서 함께 말합니다.
- Markdown 취소선이던 `노드 1~4, 노드 5~8`을 `노드 1–4, 노드 5–8`로 교정했습니다. Fiedler 수치·전체 부호 임의성은 보존했습니다.

## 코드 실행·출력 exact

6개 code 블록을 현재 `backend/.venv` NumPy로 실행하고 stdout을 `static_output`과 문자 단위 비교했습니다.

| 절 | `#` 개수 | stdout exact | 출력 표현 |
|---|---:|---|---|
| 7.1 | 3 | PASS | standard/rotated/restore 라벨 유지 |
| 7.2 | 4 | PASS | λ·Av·λv 라벨 추가 |
| 7.3 | 2 | PASS | reconstructed A·matches A 라벨 추가 |
| 7.4 | 4 | PASS | 같은 fixture 인접 PCA 산점 결속 |
| 7.5 | 2 | PASS | 원본·Ak 두 행렬 + 절대/상대 오차 라벨 |
| 7.6 | 2 | PASS | 사용자 쌍 라벨 + 동일 잠재벡터 상태 |

주석은 API 문법을 줄마다 번역하지 않고 수학적 결정을 가르는 줄에만 두었습니다.

## 시각자료 수와 index 불변식

- before: index 14 = interactive 13 + hidden frames 1, flow visible 13.
- after: index 17 = interactive 16 + hidden frames 1, flow visible 16.
- 신규 3개: `basis-span-dimension-states`, `svd-factor-matrix-board`, `lora-update-factor-blocks`.
- 교체/확장 3개: `svd-rotate-stretch-rotate-states`, `pca-principal-axes-states`, `recsys-latent-factors-states`.
- dangling ref 0, `bound_section` 불일치 0, visible ref 16/unique 16.
- 숨김 frames 1개와 legacy WebP/source는 그대로입니다.

## 3D 제어 계약

신규 true-3D 2개(`basis-span-dimension-states`, `svd-rotate-stretch-rotate-states`)는 다음을 source와 생성 HTML에서 확인했습니다.

- 각 문서에 `viewBox="0 0 760 420"` 하나, `<img>` 0개.
- 정확히 하나의 `▶/Ⅱ` 토글과 하나의 `↻` 리셋.
- `TURN=20000`, 자동재생·무한회전 없음.
- 재생은 현재 SVG node의 좌표만 다시 투영하며 다른 이미지·다른 축·다른 viewBox로 교체하지 않습니다.
- pause는 `elapsed`를 보존해 현재 각도에서 이어지고, reset·상태 변경·자연 종료는 최초 각도로 돌아갑니다.
- 축·바닥 격자·원점·방향 벡터·평면/곡선을 포함합니다.

## 분량 before/after

추정식은 `노출 산문 / 600 + visible visual × 1.0`이며 notebook 셀·collapse는 0개입니다.

| 절 | before 산문 / viz / 분 | after 산문 / viz / 분 |
|---|---:|---:|
| 7.1 | 4,483 / 2 / 9.47 | 4,818 / 3 / 11.03 |
| 7.2 | 4,793 / 2 / 9.99 | 4,798 / 2 / 10.00 |
| 7.3 | 5,285 / 2 / 10.81 | 5,693 / 3 / 12.49 |
| 7.4 | 4,580 / 2 / 9.63 | 4,658 / 2 / 9.76 |
| 7.5 | 4,341 / 2 / 9.23 | 4,583 / 2 / 9.64 |
| 7.6 | 5,344 / 3 / 11.91 | 5,736 / 4 / 13.56 |

장 평균은 약 10.17분→11.08분입니다. §7.4·§7.5는 개별 10분보다 약간 짧지만, 빠진 설명을 부풀려 맞추지 않았고 장 평균은 목표 대역입니다.

## 자동 검증 증거

- JSON parse: staging 6/6 PASS, index PASS.
- code 실행 stdout == `static_output`: 6/6 PASS.
- 변경·신규 HTML `mathcheck.py`: 6/6 PASS.
- `followup-code-viz.py` 재실행 전후 SHA-256: 6/6 동일.
- `python3 -m py_compile`: `build-round1.py`, `followup-code-viz.py` PASS.
- 금지 항목: 외부 CDN/script, `eval`, `Math.random`, `Date.now`, `<img>` frame swap 0.
- `git diff --check`: PASS.

## viewport와 실제 렌더

- 제품 route는 아직 canonical 병합·frontend sync 전이라 신규 자산을 표시하지 않습니다.
- 로컬 `file://` 직접 열기는 브라우저 보안 정책에서 차단되어 실제 772×640·360×640 DOM 측정을 우회하지 않았습니다.
- source 수준에서는 3D `viewBox` 단일성, 고정 `max_height_px=640`, 모바일 CSS, 상태별 동일 캔버스를 확인했습니다.
- **자가신고 결함/남은 게이트:** 리더 병합·sync 뒤 제품 iframe에서 772×640·360×640의 `scrollWidth<=clientWidth`, `scrollHeight<=clientHeight`, 모든 상태 story/note 노출, 3D play/pause/resume/reset 동작을 실제로 검증해야 합니다. 이 검증 전에는 viewport PASS라고 선언하지 않습니다.

## 자가신고 결함

1. 실제 제품 iframe viewport 검증이 통합 단계 대기입니다. 학습 내용·수학 claim의 알려진 결함은 없지만, 좁은 폭 잘림은 실제 렌더 전까지 미확정입니다.
2. §7.4·§7.5의 추정 시간은 각각 9.76분, 9.64분으로 개별 10분 하한보다 짧습니다. 장 평균 11.08분이며 개념 완결성은 유지되어 저자 판단으로 비차단 관찰입니다.
3. true-3D는 vanilla SVG projection을 사용합니다. 연속 파라미터 조작은 없지만 사용자가 명시한 20초 회전은 예외적 모션입니다. 자동재생하지 않고 한 바퀴에서 종료하도록 제한했습니다.

## Round 2 보완 — 추천 잠재벡터 intrinsic clip

독립 검증에서 전달된 반려 사유는 다음 한 건입니다.

> `7.6 recsys 신규 [사용자 잠재벡터와 각도] SVG에서 u3 endpoint y=430.1 및 라벨 y=422.1이 viewBox 높이 410 밖이라 화살촉·u3 라벨이 intrinsic clip됩니다. 핵심 신규 판단 장면에서 비교 대상 식별이 사라지는 차단 결함입니다.`

이 결함만 수정했습니다.

- source의 세 잠재벡터 공통 축척을 `42→28`, 공통 원점을 `(380,220)→(360,205)`로 조정했습니다.
- 세 벡터 모두 **동일한 축척**을 계속 사용하므로 원래 `taste` 벡터의 상대 길이·방향·cosine 관계는 바뀌지 않습니다.
- u3 endpoint는 `(478.7,345.1)`, u3 라벨 기준점은 `(478.69,337.07)`로 이동해 `viewBox="0 0 760 410"` 안에 들어옵니다. 하단 한 줄 정리 `y=385`와도 겹치지 않습니다.
- staging 본문, index, 다른 PASS HTML은 변경하지 않았습니다.

Round 2 검증:

- `mathcheck.py recsys-latent-factors-states.html`: **1/1 PASS**.
- source 재실행 전후 SHA-256: **동일**.
- `py_compile followup-code-viz.py`: **PASS**.
- index: **17 = interactive 16 + hidden frames 1**, 불변.
- generated HTML 재읽기: u3 endpoint·라벨 모두 `y < 410`.
- `git diff --check`: **PASS**.
