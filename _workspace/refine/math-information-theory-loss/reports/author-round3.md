# 정보이론과 손실 함수 3차 개선 저자 보고서

## 판정 요청

Round 2 critic이 새 회귀로 지적한 **360px 핵심 라벨 충돌만** 수정했습니다. section staging JSON 6개, visual index, 원본 concept/notebook, frontend mirror는 Round 3에서 수정하지 않았습니다.

| critic 지적 | 원인 | Round 3 변경 | 최종 결과 |
|---|---|---|---|
| 정보량 값과 상단 단위 설명 충돌 | 모든 matplotlib 텍스트를 모바일 17px로 강제해 원래 좌표 여백을 소진 | plot 강제를 16px로 낮추고 y 상한과 설명 위치를 분리 | p=1·p=.01 포함 3상태 핵심 bbox 교차 0 |
| `비교 q`와 KL 값, 증류의 `teacher p · 첫 인자`와 식 충돌 | 곡선 위 라벨과 우상단/좌상단 식이 같은 수평 띠를 사용 | KL 값 식과 KL 방향 식을 플롯 하단의 독립 영역으로 이동 | KL 2상태·KL family 3상태 핵심 bbox 교차 0 |
| CE 항 이름과 값 충돌 | 줄바꿈 두 줄 라벨에 17px을 강제했지만 줄 간격은 그대로였음 | `H(p) = 0.8018`, `H(p,q) = 0.8869` 한 줄 등식으로 묶어 항↔값 대응을 명시 | CE 분해 3상태 핵심 bbox 교차 0 |
| RLHF 기준 정책과 fixture 경고 충돌 | 두 긴 라벨이 같은 상단 띠를 점유 | 기준 정책은 좌상단 화살표 주석, fixture 경고는 우상단으로 분리 | RLHF 3상태 핵심 bbox 교차 0 |

직접 SVG 경로 A의 one-hot 격자와 softmax 안정화는 360px에서 원래 18px 글자가 폭과 함께 7.6px까지 축소되었습니다. 모바일에서 이 두 자산의 SVG 텍스트만 22px로 보정하여, 새 충돌 없이 최저 높이를 9px 위로 유지했습니다. 손실 가족 지도는 기존 모바일 카드가 계속 우선 노출되므로 Round 2의 세 갈래 위상을 바꾸지 않았습니다.

## 31상태 실제 브라우저 검증

Chrome에서 13개 HTML의 31개 상태를 모두 전환했습니다. 각 상태에서 가시 SVG 텍스트의 `getBoundingClientRect()`를 수집하고, 순수 축 눈금을 제외한 핵심 라벨 쌍의 교차 면적이 1px²를 넘는지 검사했습니다.

| viewport | 상태 | 핵심 라벨 bbox 충돌 | 최저 비회전 핵심 라벨 높이 | 계산 글꼴 최솟값 | 가로 overflow | 760px 하단 초과 | `lang != ko` | pressed-state 오류 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 360×760 | 31 | 0 | 9.20px | 16px | 0 | 0 | 0 | 0 |
| 768×760 | 31 | 0 | 10.40px | 7.2px | 0 | 0 | 0 | 0 |
| 1200×760 | 31 | 0 | 14.40px | 7.2px | 0 | 0 | 0 | 0 |

- 360px KL distillation 상태를 별도 화면 확인하여 `teacher p · 첫 인자`, `student q`, `가깝게 유지`, `D_KL(p||q)`가 독립적으로 읽히는 것을 확인했습니다.
- 수직 축 제목은 회전 때문에 화면 bbox의 높이만으로 글자 크기를 나타낼 수 없어, 높이 통계에서는 제외하고 계산 CSS 글꼴 16px로 별도 확인했습니다.
- 일부 수치 플롯에는 축 끝 tick과 축 제목의 1.4~66px² 미세 교차가 남습니다. 핵심 곡선 라벨·항 이름·값·방향 식·fixture 경고 간 교차는 아니며, 실제 판단을 막지 않는 비차단 축 주변 밀도로 구분했습니다. Round 3 범위를 넘어 축 전체를 재배치하지 않았습니다.

## Round 1·2 회귀 보호

- 13/13 HTML이 `lang="ko"`입니다.
- 정보량 p=1은 `0.00 nat`이며 `-0.00 nat`는 0건입니다.
- ECE fixture count `781/834/773/792/820`, weighted ECE `0.1741356500…`, 화면 `0.174`를 유지합니다.
- desktop 손실 지도는 shared branch 1개 뒤 x=130/380/630의 세 하향 화살표를 유지합니다. 모바일은 `예 → 아래 세 계약` 아래 CE·증류·VAE/RLHF 카드 세 개를 유지합니다.
- CE·증류 `D_KL(p||q)`, VAE·RLHF `D_KL(q||p)`, RLHF 3.5/1.0 설명용 fixture 경계를 바꾸지 않았습니다.
- section `id`·`title`·`binds_cells`와 7개 `code`·`static_output`은 originals 대비 6/6 동일합니다.
- section staging SHA-256 6개와 visual index SHA-256 `8f3326f4…`는 Round 2와 동일합니다.

## 수학·결정론 검증

- `backend/.venv/bin/python tools/viz/mathcheck.py _workspace/content/math/information-theory-loss/visualizations`: **13/13 통과**
- 동일 생성기를 연속 실행한 전후 HTML SHA-256: **13/13 동일**
- 생성기 SHA-256: `e4fc2835c3dd37c8feacd25e7a76a3b14d1de6d64eb04b08361a8df56e73ff63`
- 대표 HTML SHA-256:
  - `information-surprise-states.html`: `acbe3937946030235bc2f28315932e61fed523594435e75329d353aa3d7c6a19`
  - `ece-binning-states.html`: `99e3d509b9f573125ca10d82b87e9f26d8987f70360a4583a0b695305a70825f`
  - `loss-family-pipeline.html`: `df86f8e78ec7474406a456d55883b4864c131ffd5975e70e84662bd373745a53`

## 저자 셀프 체크

- Round 2의 전역 17px 확대를 그대로 두고 좌표만 임시 이동하지 않았습니다. 가독성 하한과 라벨 간 여백을 함께 다시 맞췄습니다.
- 핵심 라벨 충돌 0은 지적된 8개 상태만이 아니라 31개 전 상태에서 검사했습니다.
- 비핵심 축 tick 밀도를 핵심 충돌과 구분했으며, 학습 판단을 실제로 막지 않는 항목을 무한 조정하지 않았습니다.
- `lang="ko"`, ECE 가중합, 세 갈래 손실 지도, signed zero 수정, KL 방향, code/static output을 되돌리지 않았습니다.
