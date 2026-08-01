# Round 2 저자 보고 — math/advanced-linalg-dimreduction

## 결과

Round 1 critic의 다섯 FAIL 원인만 수정했습니다. `1·`2·`6 원고와 index, hidden frames, legacy frame/source 이력은 건드리지 않았습니다. `3은 reduced SVD 한 표기로, `4는 화면에 실제로 존재하는 3D 투영 관계와 비례 막대로, `5는 code·stdout까지 정확 저장식으로 통일했습니다. 13개 HTML에는 좁은 폭 전용 판독성 규칙을 넣었습니다.

## 이전 지적 해소표

| critic 지적 | Round 2 반영 | 기계적·렌더 근거 |
|---|---|---|
| SVD 단일-factor 파이프라인과 full/reduced 혼용 | **해소** | 세 상태를 누적 경로 `x(2×1)→V^T(2×2)→z(2×1)→Σ_r(2×2)→w(2×1)→U_r(3×2)→Ax(3×1)`로 재작성. 화면의 `U:3×3`·`Σ:3×2` 0건 |
| PCA 본문이 없는 막대를 지시 | **해소** | 공분산 격자 오른쪽에 같은 선형 눈금의 λ1=8.512, λ2=0.063 비례 막대를 route C로 다시 생성 |
| “3D 관점”에 실제 공간 관계 없음 | **해소** | x·y·z 축, 깊이 격자, z=0 투영면, 3D 점, 투영점, 수직 손실선을 한 route-A 기하 도식에 노출. 같은 (x,y), 다른 z의 두 점이 투영면에서 겹침 |
| exact 저장식과 code 9/18 충돌 | **해소** | `low = k*(m+n)+k`, stdout 10/20으로 수정. rank-2는 원본 20과 같아 압축 이득이 없다고 본문에 명시 |
| 360px 내부 SVG가 4.7~6px | **해소** | route C는 모바일 14px override와 compact viewBox, route A는 모바일 22 viewBox-unit 라벨. Chrome 360px 전 21상태에서 핵심 라벨 실제 높이 9.5~13px, 수평 overflow 0 |

## SVD 표기 계약

- 기존 fixture `[[2,1],[0,1.2]]`의 아래에 0인 출력 행을 붙였습니다. 따라서 3×2 직사각 shape를 실제로 만들면서 기존 특이값 2.32·1.04와 상태 수 3개를 보존합니다.
- 화면과 본문은 reduced convention만 씁니다: `(3×2)=(3×2)(2×2)(2×2)`.
- 첫 상태는 `V^Tx=z∈R²`, 둘째는 `Σ_rz=w∈R²`까지, 셋째는 `U_rw=Ax∈R³`까지 누적합니다. 중간 상태가 곧바로 `Ax`로 뛰지 않습니다.
- reduced `U_r`의 열과 `V_r^T`의 행이 직교한다는 성질과, determinant·반사는 square full `U,V`에서만 말할 수 있다는 경계를 본문에 추가했습니다.

## PCA 시각 계약

- `pca-principal-axes-states`의 상태 수와 버튼 라벨은 2개 그대로입니다.
- 첫 상태는 자유 배치 기하 도식(route A)입니다. 투영면은 실제 평행사변형과 깊이 격자로, z축은 화면 밖 성분으로, 주황 점선은 각 3D 점에서 z=0 투영점으로 내려가는 수직 성분으로 대응합니다.
- 둘째 상태는 기존 default_rng(1) 2D fixture와 EVR 93.6%를 그대로 사용한 matplotlib route C 플롯입니다.
- `pca-covariance-eigen`은 본문 6점 fixture를 그대로 계산해 숫자 격자와 비례 막대를 함께 그립니다. λ2 막대는 같은 선형 눈금에서 거의 0 높이지만 `λ2=0.063` 라벨은 읽을 수 있습니다.

## `5 code 계약의 승인된 예외

Round 1까지의 “code 블록 바이트 보존”은 이번 critic 지적과 직접 충돌하므로 `5 한 블록만 정확성 수정을 적용했습니다. 나머지 5개 code 블록은 baseline과 동일합니다.

    singular values: [13.8   7.    1.15  0.62]
    rank-1: error 7.12, storage 20 -> 10
    rank-2: error 1.31, storage 20 -> 20

추출 실행 stdout과 `static_output`은 문자 단위로 같습니다. `5 화면의 73/219/100,050과 code의 10/20은 모두 `k(m+n)+k`에서 나온 한 판본입니다.

## 모바일·데스크톱 렌더 검증

Chrome을 360×640으로 고정해 13개 자산의 21상태를 버튼으로 전환하며 확인했습니다.

- 수평 overflow: 21/21 상태 0
- body 높이: 최대 421px
- route-C 핵심 수치·축·annotation 실제 글자 높이: 13px. 특이값 그래프의 회전 y축 bbox 높이 5.86px은 회전한 글자의 짧은 가로폭이며, computed font와 읽는 방향 길이는 13px입니다.
- route-A 핵심 글자 높이: 최소 9.5px, SVD 11.5px, 3D PCA 11.5px
- SVD 3상태 `aria-pressed` 단일 선택과 누적 shape 라벨 확인
- PCA 3D 상태의 축·격자·면·겹침, PCA 막대의 높이 차와 λ 라벨을 실제 스크린샷으로 확인

768×640에서도 전 상태의 수평 overflow는 0이었습니다. route C 두 자산이 전체 페이지 654~655px에 닿은 것을 확인한 뒤, 최종 생성물에는 SVG 폭을 580px로 제한해 그래프 종횡비에 따른 높이를 줄였습니다. 이 변경은 360px에서는 컨테이너 폭이 580px보다 작아 렌더 결과를 바꾸지 않으며, 768px에서는 SVG만 축소하므로 640px 높이 계약을 회복합니다.

## 보호한 Round 1 통과 항목

- `1 직교 좌표변환과 whitening 재스케일·거리 변화 경계
- `2 같은 고유직선, 부호 있는 배율, 음의 고유값 뒤집힘
- `3 R^n→R^m, 비음수 특이값, 반사 가능성, Frobenius 순서와 과제 중요도 분리
- `4 EVR=분산 몫, 93.6/99.3 fixture 분리, 평균 중심화→공분산→eigh→정렬→EVR→투영
- `5 visible 73/219/100,050, 동일 색척도, 37%/6% 오차, SVD 근사와 LoRA 업데이트 구분
- `6 관측 u1–C=1과 재구성 1.18, holdout 경계, 응용별 성공 지표, Fiedler 전체 부호 임의성
- interactive 13 + hidden frames 1, backup source 13, legacy WebP 24

## 분량

추정식: 노출 산문/600 + visible visual×1.0. 실습 셀과 collapse는 0개입니다.

| 절 | baseline | Round 2 | visible |
|---|---:|---:|---:|
| 1 | 9.4분 | 9.5분 | 2 |
| 2 | 9.9분 | 10.0분 | 2 |
| 3 | 10.3분 | 10.8분 | 2 |
| 4 | 9.2분 | 9.6분 | 2 |
| 5 | 9.0분 | 9.2분 | 2 |
| 6 | 11.9분 | 11.9분 | 3 |

장 평균은 약 10.2분입니다. 결함 교정 외 설명을 늘리지 않았습니다.

## 최종 자동 검증

    backend/.venv/bin/python tools/viz/mathcheck.py .../visualizations
    13/13 통과

    build-round1.py 재실행
    HTML 13개 SHA-256 before/after 동일

    section code 추출 실행
    6/6 stdout == static_output

    index
    14 = interactive 13 + hidden frames 1

    history
    backup source 13, legacy WebP 24

    git diff --check
    PASS

## 결함 10유형 자가신고

1. 본문↔그림: SVD 모든 곱의 shape, PCA 막대 높이, 3D 투영 대응, 저장량을 화면에서 다시 읽었습니다.
2. 판본: SVD reduced 하나, 저장량 exact 하나로 통일했습니다.
3. 인용 문자열: 두 PCA 상태 라벨과 세 SVD 상태 라벨은 본문 대괄호 문면과 같습니다.
4. 결론 변수: SVD 중간 벡터, PCA z축·평면 밖 성분, λ 막대, Σ 대각 저장량이 노출됩니다.
5. 잘림·판독성: 360px 전 상태 overflow 0과 실제 글자 크기를 측정했습니다.
6. 색: 기존 primary/orange/accent 의미를 유지했습니다.
7. 무출처 단정: 새 빈도·최상급 문면을 추가하지 않았습니다.
8. 순서: SVD 상태는 실제 누적 행렬곱 순서입니다.
9. 자산 쌍: PCA 본문↔막대, 저랭크 code↔두 visual을 함께 대조했습니다.
10. 실제 반영: source 재생성, HTML, 실제 브라우저, mathcheck를 각각 확인했습니다.

