# 1장 `data-representation` 개선 저자 보고 — round 3

## 실제 diff

R2 critic의 유일한 아쉬운 점인 360px reshape 가로 잘림만 수정했습니다.

- 변경 전 셀 폭: `min(48px, (100vw - 92px) / 12)`
- 변경 후 셀 폭: `min(48px, (100vw - 110px) / 12)`

`110px`은 360px 화면에서 grid 바깥의 고정 폭을 모두 합한 값입니다.

- body 좌우 margin: 28px
- stage 좌우 padding과 border: 38px
- 12열 사이 11개 gap: 44px
- 합계: `28 + 38 + 44 = 110px`

따라서 360px에서 셀 하나는 `(360-110)/12 = 20.8333px`이고, 12개 셀과 11개 gap의 전체 폭은 `12×20.8333 + 11×4 = 294px`입니다. stage 내부폭도 `360-28-38 = 294px`이므로 첫 셀 0부터 마지막 셀 11까지 잘림 없이 정확히 들어갑니다.

## 보호 항목

- R2에서 확정한 상단 정렬, grid 최소 높이 137px, readout 기준 위치, `overflow:hidden`은 유지했습니다.
- 값 0~11, 상태 순서 `(2,6) → (12,) → (3,4)`, 원소 수 12와 math fixture는 바꾸지 않았습니다.
- index 높이, 한국어 문서 언어, 텐서 대체 텍스트, §1·§5·§6 fixture는 수정하지 않았습니다.
- staging 6개와 보호된 §2·§3·§4 본문·anchor는 수정하지 않았습니다.
- concept.json, frontend, 타 장은 수정하지 않았습니다.

## 독립 검산

- 360px box-model 재계산: stage 내부 294px, 12열 grid 294px, `fits=True`.
- `mathcheck.py reshape-preserves-count.html`: 1/1 통과, exit 0.
- 새 CSS 식 존재 및 이전 `92px` 식 제거 확인.
- `git diff --check` 통과.
