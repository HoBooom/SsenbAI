# Round 1 저자 보고 — math/advanced-linalg-dimreduction

## 결과

6개 절의 기준선 FAIL 원인을 staging 원고에서 해소했고, visible legacy frames 13개를 자체완결 HTML로 이관했습니다. 원 concept.json·notebook·frontend는 수정하지 않았습니다. 숨김 svd-circle-to-ellipse-states는 frames와 원 source/frame을 그대로 보존했습니다.

## 기계적 diff와 보호 계약

| 절 | 변경 블록 | 보호 결과 | 핵심 교정 |
|---|---:|---|---|
| 1. 벡터 공간과 기저 | 4 | id/title/citations/code·output 동일 | 직교 좌표 변환과 whitening 재스케일을 분리, 거리 보존 범위 한정 |
| 2. 고유값과 고유벡터 | 4 | 동일 | “화살표 방향 불변”을 “같은 직선 보존 + 부호 있는 배율”로 교정 |
| 3. SVD | 8 | 동일 | R^n→R^m 직사각 공간, reduced shape, 직교반사 가능성, 중요도 범위 한정 |
| 4. PCA | 7 | 동일 | EVR=분산 몫으로 한정, 정보·레이블·거리·이웃 보존과 분리 |
| 5. 저랭크 근사 | 5 | 동일 | 정확 저장식 k(m+n)+k, 73/219/100,050 판본 통일 |
| 6. AI 연결 | 3 | 동일 | 관측 u1–C=1의 1.18을 rank-2 재구성으로 교정, holdout 판단 추가 |

- 기준선↔개선본 비교에서 6개 section 모두 id, title, binds_cells, citations 동일.
- 6개 code와 static_output 바이트 동일.
- validate_concept는 원 concept 메타에 staging 6절을 메모리 병합해 위반 0건.
- 하류 앵커는 §1 벡터/좌표, §2 같은 고유직선과 배율, §3 두 공간의 특이방향, §4 EVR의 분산 몫, §5 상위 k와 LoRA 차이를 §6에서 다시 회수했습니다.

## 분량

추정식: 노출 산문 / 600 + visible visual × 1.0(notebook 셀 0, collapse 0).

| 절 | baseline | Round 1 | visible |
|---|---:|---:|---:|
| 1 | 9.4분 | 9.5분 | 2 |
| 2 | 9.9분 | 10.0분 | 2 |
| 3 | 10.3분 | 10.6분 | 2 |
| 4 | 9.2분 | 9.5분 | 2 |
| 5 | 9.0분 | 9.1분 | 2 |
| 6 | 11.9분 | 11.9분 | 3 |

평균은 약 10.1분입니다. 접기 없이 정의→수치 검산→AI 사용→실무 판단이 주 흐름에서 완결됩니다. §1·§4·§5는 공식 추정상 10분보다 조금 짧지만, 보호된 2개 시각자료 관찰과 code 블록의 실제 읽기 시간을 감안해 핵심을 늘여 쓰지 않았습니다.

## 시각자료 경로·관찰 뒤의 결정

| 자산 | 경로 / 상태 | 관찰 뒤 결정 |
|---|---|---|
| basis-change-states | C / 2 | 대상 벡터와 좌표 숫자를 분리하고 직교 변환의 거리 보존 범위를 판단 |
| basis-coordinates-path | C / 1 | 음수 좌표를 해당 기저축의 반대 방향 이동으로 해석 |
| eigenvector-direction-states | C / 2 | 변환 전후가 같은 직선인지로 고유벡터 판별 |
| eigen-scale-arrows | C / 1 | 하나의 행렬에도 고유직선별 배율이 다름을 판별 |
| svd-rotate-stretch-rotate-states | A / 3 | R² 입력과 R³ 출력, 직교변환·Σ의 역할을 shape로 구분 |
| singular-value-ranking | C / 1 | 상위 k가 복원오차 순서임을 읽되 downstream 검증 전 폐기하지 않음 |
| pca-principal-axes-states | C / 2 | 3D→2D 관점과 2D→1D fixture에서 투영 밖 성분·거리 손실을 예상 |
| pca-covariance-eigen | A / 1 | 공분산 숫자 격자와 고유값=축별 분산을 연결 |
| low-rank-reconstruction-states | C / 3 | 같은 색척도에서 k 증가의 오차 감소와 73→219 비용 증가를 함께 판단 |
| low-rank-storage-blocks | A / 1 | Σ의 k개까지 포함해 100,050을 정확히 계산 |
| chapter-flow-map | A / 1 | 다섯 도구가 어느 응용에 직접 연결되는지 판별 |
| recsys-latent-factors-states | A / 2 | 관측 재구성과 미관측 holdout 예측을 구분 |
| spectral-fiedler-graph | A / 1 | Fiedler 성분의 같은 쪽/다른 쪽을 읽고 전체 부호 임의성을 판단 |

벡터·기저·고유직선·PCA 공간·히트맵·막대는 matplotlib→token SVG(C)를 사용했고, 행렬 격자·shape·저장량·추천/그래프 흐름은 직접 HTML(A)을 사용했습니다. 수치 플롯을 손좌표 SVG로 그리지 않았습니다.

## 이관·재현·등록

- visible 13개: interactive + HTML + allow-scripts/strict CSP.
- hidden 1개: 기존 frames 유지. index 불변식은 총 14개 = interactive 13 + frames 1.
- visible 원 source 13개는 같은 id의 .v2-frames.py.bak으로 이력 보존. 기존 frames 아래 24개 파일은 삭제하지 않았습니다.
- 경로 C 7개는 새 id별 wrapper source와 src/build-round1.py로 재생성합니다. 재실행 전후 13개 HTML SHA-256 diff 0.
- 13개 전부 한 자산 안의 모든 상태가 동일 viewBox. 상태 버튼은 임의 점프/복귀, aria-pressed, SVG aria-label을 갖습니다.
- 반응형 SVG와 640px iframe 상한에서 360/768 폭 모두 고정 px 캔버스 없이 축소되며, 직접 HTML의 최장 3상태 버튼·제목·note까지 높이 예산 안에 배치했습니다.
- 외부 네트워크·eval·Math.random·Date.now 0건. hidden 이외 visible HTML은 한국어 라벨이며 영문 원문을 생성 source의 L() 또는 data-en에 남겼습니다.

## 검증 증거

    backend/.venv/bin/python tools/viz/mathcheck.py .../visualizations
    13/13 통과

    validate_concept(staging merged in memory)
    violations 0

    index: 14 {'interactive': 13, 'frames': 1}
    source backup: 13 *.v2-frames.py.bak
    legacy frames: 24 files
    regeneration: 13 HTML SHA-256 before/after diff 0

## 결함 10유형 자가신고

1. 본문↔그림 수치: 저장량 73/219/100,050, EVR 93.6/99.3, 추천 1.18의 극성을 재검산했습니다.
2. 판본: 저랭크 정확식 하나로 통일했고 두 PCA fixture는 계속 별개라고 밝혔습니다.
3. 인용 문자열: 다상태 6자산의 버튼 라벨과 visual.body_md 대괄호 라벨이 글자 그대로 일치합니다.
4. 결론 변수: 추천은 관측 여부, PCA는 EVR의 대상, SVD는 입력/출력 shape, 저랭크는 Σ 저장량을 화면에 올렸습니다.
5. 잘림: 동일 viewBox·반응형 크기·640px 높이 계약을 검사했습니다.
6. 색: primary=주 개념, orange=대조, accent=판단 한 곳으로 통일했습니다.
7. 무출처 빈도/최상급: 고정 EVR 90~95%와 대부분/표준/흔함 단정을 핵심 판단 문면에서 제거했습니다.
8. 순서: SVD 세 상태는 합성 순서, 장 구조도는 교육 흐름임을 note에서 한정했습니다.
9. 자산 쌍: 저랭크 저장식과 PCA fixture 문면 충돌을 해소했고 추천 1.18 극성을 본문·자산에서 통일했습니다.
10. 실제 반영: source→HTML→index와 staging→validator를 다시 읽어 위 증거를 기록했습니다.

남은 자가신고: 실제 브라우저의 폰트 fallback은 실행 환경에 따라 달라질 수 있으므로 사람 검수에서 360px/768px 스크린샷의 글자 겹침을 한 번 더 확인하면 안전합니다. 수치·CSP·viewBox·높이 계약은 자동 검증을 통과했습니다.
