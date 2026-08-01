# 수학 7장 시각자료 후속 개선 저자 보고 — Round 4

## 반려 원인

- `svd-rotate-stretch-rotate-states`의 360×640 `비음수 전달 — Σ` 상태에서 `σ₁=2.32`와 `σ₂=1.04` 라벨 bbox가 약 209.7 CSS px² 겹쳤습니다.
- 두 배율 문자열을 서로 구분해 읽을 수 없어 단위원이 각 특이방향으로 얼마나 늘어나는지 판단하기 어려웠습니다.

## 수정

- `σ₁=2.32` 라벨 오프셋만 `dx=-34, dy=22`에서 `dx=35, dy=-30`으로 바꿔 우상단 여백으로 옮겼습니다.
- `σ₂=1.04` 라벨 오프셋만 `dx=-32, dy=-20`에서 `dx=-55, dy=35`로 바꿔 좌하단 여백으로 옮겼습니다.
- basis, SVD 수학 fixture, 장면 node, viewBox, 회전 제어, 행렬판은 수정하지 않았습니다.

## 360×640 실제 Chrome DOM 검증

- 로컬 HTTP로 생성 HTML을 불러온 뒤, `width:360px; height:640px` iframe 안에서 `비음수 전달 — Σ` 상태를 실제 전환했습니다.
- iframe 문서: `clientWidth=360`, `scrollWidth=360`, `clientHeight=408`, `scrollHeight=408`.
- `σ₁=2.32` bbox:
  - left 219.953, top 182.276, right 263.625, bottom 196.276
  - width 43.672, height 14
- `σ₂=1.04` bbox:
  - left 154.970, top 233.178, right 198.626, bottom 247.178
  - width 43.656, height 14
- 두 bbox의 실제 교차 면적: **0 CSS px²**.
- 두 라벨은 가로와 세로 양쪽 모두 분리되어 각각 독립된 문자열로 읽힙니다.

## 보존 불변식

- SVD 상태 node 수 25 / 25 / 26을 유지했습니다. 이번 수정은 기존 두 label node의 오프셋 값만 바꿉니다.
- `viewBox="0 0 760 420"`, `TURN=20000`, 단일 재생/일시정지 버튼과 reset 버튼을 유지했습니다.
- basis HTML SHA-256은 `0fc5f00da4bc8e5b52a3943abe9404759eab8563548ad09ee16b46e86acbb13b`로 불변입니다.
- 행렬판 HTML SHA-256은 `8828cd4097b5ac9862dbbbc83bf6ac84313c1fa4b1308daa19c5ef5fa9c94034`로 불변입니다.

## 자동 검증

- `python3 -m py_compile`: PASS.
- 수정 HTML `mathcheck.py`: 1/1 PASS.
- 같은 생성 명령 재실행 전후 수정 HTML SHA-256:
  - `d9dbd782f4c7a4ec5a77d3e85f1f62a61b7fd575b9aabf5b544b40b8a10b2423`
  - 전후 동일, 결정론 PASS.

## 수정 범위

- `_workspace/content/math/advanced-linalg-dimreduction/visualizations/src/followup-code-viz.py`
- `_workspace/content/math/advanced-linalg-dimreduction/visualizations/svd-rotate-stretch-rotate-states.html`
- 본 Round 4 보고서
