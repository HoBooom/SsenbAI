# 수학 7장 시각자료 후속 개선 저자 보고 — Round 3

## 반려 원인

1. basis-span-dimension-states의 plane polygon이 z=0이어서, z 성분이 각각 0.1·0.2인 b1과 b2가 실제로는 평면에 속하지 않았습니다.
2. svd-rotate-stretch-rotate-states의 입력 원 반지름이 1.55인데 출력 타원 반축이 2.32·1.04여서 실제 배율은 약 1.497·0.671이었습니다.
3. 360×640에서 3D 축·벡터 라벨과 SVD 행렬판 숫자가 약 9px로 축소되고 b3↔z, σu↔축 라벨이 겹쳤습니다.

## 수정

- basis plane의 네 꼭짓점을 고정 z=0 사각형에서 −b1−b2, b1−b2, b1+b2, −b1+b2로 바꿨습니다. polygon 자체가 정확히 span(b1,b2)에 놓입니다.
- 실제 법선 n=[−0.13,−0.51,5.03]을 math fixture에 추가하고 b1·n=0, b2·n=0을 claim으로 검산했습니다.
- SVD 입력 곡선을 반지름 1.55의 원에서 단위원으로 바꿨습니다. 출력 타원 반축 2.32·1.04는 유지했으므로 화면 배율이 특이값 2.32·1.04와 정확히 일치합니다.
- SVD story·title·note도 입력이 단위원임을 명시하도록 맞췄습니다. 코드 fixture의 특이값 9.5255·0.5143과 기하 fixture 2.32·1.04의 역할 분리는 유지했습니다.
- 3D 일반/축/벡터 라벨의 모바일 SVG font를 각각 25/25/26으로 올리고 흰색 stroke halo를 넣었습니다.
- b1, b2, b3, v1, v2, σ1, σ2, σ1u1, σ2u2에 서로 다른 dx/dy를 적용했습니다. 장면·축·벡터 node는 교체하거나 추가하지 않았습니다.
- 숫자 행렬판은 U·Σ·V를 위 행에, 복원 A와 shape·특이값을 아래 행에 재배치했습니다. 모바일 matrix value는 26 SVG px, 핵심 보조 숫자는 23 SVG px입니다.

## 수학·정적 360px 검산

- 생성 DATA의 basis plane 꼭짓점:
  - [−1.8,−2.5,−0.3]
  - [2.8,−1.7,−0.1]
  - [1.8,2.5,0.3]
  - [−2.8,1.7,0.1]
- 네 꼭짓점과 법선의 내적: [−0.0, 0.0, 0.0, −0.0].
- SVD 입력 곡선 반지름: min=max=1.0.
- Σ 상태 타원 축점: [2.32,0,0], [0,1.04,0]; 단위원 대비 비율 2.32·1.04.
- 360px 문서에서 좌우 padding을 뺀 scene 폭 344px 기준 viewBox 축척은 344/760≈0.453입니다.
  - 3D 일반·축·벡터 라벨 25/25/26 SVG px → 약 11.3/11.3/11.8 CSS px.
  - 행렬 핵심 숫자 26 SVG px → 약 11.8 CSS px.
  - 행렬 보조 숫자 23 SVG px → 약 10.4 CSS px.
- 최초 각도에서 라벨 중심 간 거리:
  - b3↔z: 약 79.8 SVG px → 36.1 CSS px.
  - σ1u1↔가장 가까운 x축 라벨: 약 71.5 SVG px → 32.4 CSS px.
  - σ1=2.32↔x: 약 101.0 SVG px → 45.7 CSS px.
- 이 수치는 정적 좌표·글꼴 환산이며 제품 iframe 스크린샷을 대신한다고 주장하지 않습니다. localhost actual render는 리더/critic 게이트에서 다시 확인해야 합니다.

## 보존 불변식

- basis 상태 node 수: 23 / 25 / 29.
- SVD 상태 node 수: 25 / 25 / 26.
- 두 3D 자산 모두 viewBox 0 0 760 420 하나, ▶/Ⅱ 하나, ↻ 하나, TURN=20000.
- 같은 SVG node를 재투영하는 play/pause/resume/reset 구조, 자동재생 없음, 한 바퀴 뒤 원래 보기 복귀를 유지했습니다.
- index는 17 = interactive 16 + hidden frames 1로 불변이며, 세 항목의 max_height_px=640도 유지했습니다.
- staging 본문·index·다른 자산은 수정하지 않았습니다.

## 검증

- Python py_compile: PASS.
- 세 HTML mathcheck.py: 3/3 PASS.
- 같은 생성 명령 재실행 전후 SHA-256: 세 HTML 모두 동일.
- 대상 source와 HTML의 git diff --check: PASS.

## 수정 범위

- _workspace/content/math/advanced-linalg-dimreduction/visualizations/src/followup-code-viz.py
- basis-span-dimension-states.html
- svd-rotate-stretch-rotate-states.html
- svd-factor-matrix-board.html
