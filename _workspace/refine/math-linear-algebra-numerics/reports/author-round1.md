# 챕터 2 개선 저자 보고 — Round 1

## 결과

- baseline FAIL 섹션 §1·§3·§4·§5·§6의 staging 본문을 수정했습니다. PASS였던 §2 본문은 수정하지 않았습니다.
- flow에 노출된 9개 frames 자산을 같은 id·fixture·상태 의도를 유지한 자체완결 HTML로 이관하고 `index.json`만 `interactive + asset + sandbox` 계약으로 전환했습니다.
- 기존 `frames/`는 삭제하지 않았고, 기존 렌더 소스는 자산별 `src/*.v2-frames.py.bak`으로 보존했습니다.

## 실제 변경

| 대상 | 실제 수정 |
|---|---|
| §1 행렬곱·전치 | 비어 있던 전치 해설을 채우고, `.T`를 shape 수리로 권하는 문장을 축 의미 확인 규칙으로 교정했습니다. |
| §3 broadcasting | `100×3`의 행·열 설명을 학생=행·과목=열로 교정했습니다. 본문·그림·코드를 `X=[[1,2,3],[4,5,6]], v=(10,20,30)` 단일 fixture로 맞추고 실제 복사가 아닌 가상 확장임을 명시했습니다. |
| §4 부동소수점 | “모든 실수는 근사값”을 폐기하고 정확히 표현되는 작은 정수·0.5를 구분했습니다. 큰 수 상태는 실제 float64 소실인 `1e16+1==1e16`, ULP=2로 고정했습니다. |
| §5 condition number | 절대 변화량 14,000과 상대오차 조건수의 혼용을 제거했습니다. 상대 입력 오차 `≈3.54e-5`, 상대 해 오차 `=1`, 실제 증폭 `≈2.83e4 ≤ κ≈4.00e4`로 척도를 통일했습니다. normalization과 regularization도 별도 처방으로 분리했습니다. 코드 출력 마지막 자리도 시스템 Python 실측값으로 맞췄습니다. |
| §6 CPU/GPU | CPU=완전 순차·GPU=전체 한 스텝 모델을 제거했습니다. CPU 멀티코어/SIMD, GPU의 더 넓은 병렬 폭, 타일·reduction·메모리 비용, 작은 작업에서는 GPU가 항상 빠르지 않음을 명시했습니다. |

## 시각자료 경로와 상태

- 경로 A 숫자 격자·계산 구조: `matmul-structure-frames`, `transpose-flip`, `broadcast-stamp-states`, `precision-loss-states`.
- 경로 A 자유 배치 도식: `rank-collapse-states`(3D Plotly가 필수인 회전·가림 판단이 아니므로 투영/겹침 상태를 2D 도식으로 유지), `cpu-vs-gpu-painting`.
- 경로 C matplotlib→mplsvg: `condition-number-sensitivity`(직선+상대오차 로그 비교), `condition-number-ellipsoid`(같은 축의 단위 원→타원 단면), `loss-landscape-conditioning`(같은 축·범위의 등고선과 GD 경로).
- 상태 수: 3, 1, 3, 3, 2, 2, 2, 2, 2. 슬라이더·자유 입력은 없습니다.

## 자가신고

- `condition-number-ellipsoid`는 기존 3D 공을 2D 단면 원·타원으로 바꿨습니다. 학습 목표가 회전이나 z-buffer가 아니라 동일 축에서 `σmax/σmin`을 비교하는 것이므로 경로 C가 더 직접적입니다. 본문도 “단위 공” 대신 “2차원 단면”으로 맞췄습니다.
- 시스템 Python의 NumPy 출력은 `40002.00007491523`, `[0. 2.]`이며 staging `static_output`과 exact입니다. 시각자료 생성에 사용한 backend 가상환경은 BLAS 차이로 마지막 자리가 달라질 수 있어 콘텐츠 코드 재현 검사는 저장소 기본 `python3`로 수행했습니다.
- 숨김 레거시 4개 중 `matmul-engine-states`는 여전히 `frames`, `broadcasting-viz`는 `plot`입니다. 이번 범위는 flow에 노출된 9개이며, 공유 index의 항목 13개와 숨김 항목은 삭제·재등록하지 않았습니다.

## 도구 결과

- `python3 tools/viz/mathcheck.py`와 동일 검증기를 SymPy가 설치된 `backend/.venv/bin/python`으로 신규 9개에 실행: **9/9 PASS**.
- 생성 스크립트 재실행 전후 SHA-256: **9/9 동일**.
- 코드 블록 실행→`static_output`: 시스템 `python3`에서 **7/7 EXACT**.
- index 불변식: **13 items**, 타입 분포 `interactive=11, plot=1, frames=1`; 신규 9개는 모두 asset 실재·`allow-scripts`.
- staging JSON 파싱: **6/6 PASS**. 금지 회귀 문자열(`14,000배`, `단 한 스텝`, `모든 실수`, `정규화(regularization)`, 축이 뒤집힌 `100×3`) **0건**.

## 분량

공백 제외 주 흐름 글자 수 / 600 + visible visual 수 기준입니다.

| 절 | 개선 후 글자 | visual | 추정 |
|---|---:|---:|---:|
| §1 | 2,845 | 2 | 6.7분 |
| §2(본문 보호) | 3,818 | 1 | 7.4분 |
| §3 | 2,562 | 1 | 5.3분 |
| §4 | 3,501 | 1 | 6.8분 |
| §5 | 3,885 | 3 | 9.5분 |
| §6 | 3,523 | 1 | 6.9분 |

이번 라운드는 결함 제거와 판본 정합을 우선했고, 핵심 정의·fixture·코드를 접기로 숨기지 않았습니다.
