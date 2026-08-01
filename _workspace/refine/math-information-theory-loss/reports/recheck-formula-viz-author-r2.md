# 6장 수식·시각자료 재개선 R2

## 판정

PASS — 새 MI·LSE 시각자료의 영문 전용 제목·상태·핵심 설명·대체 텍스트를 한국어 학습 흐름으로 교정하고, 화면 계산식을 MathML로 이관했습니다.

## 변경

- `mutual-information-joint-grid`: `1. 결합표 → 2. 독립표 → 3. MI 합`으로 상태를 한국어화하고, 행·열 합과 독립 곱, 네 칸의 양·음 기여, 최종 `0.1927 nat`의 인과를 MathML과 한국어 설명으로 연결했습니다.
- `log-sum-exp-equality-grid`: `1. 원래 식 → 2. 최댓값 빼기`로 상태를 한국어화하고, 두 계산 경로의 중간값과 동일한 `2.4076` 결과를 MathML로 표시했습니다.
- 제목·버튼·핵심 도식·노트·ARIA는 한국어로 제공하고, 영문 원문은 생성 소스의 `data-en` 필드에 보존했습니다.
- §3·§4의 시각자료 해설도 화면 버튼과 같은 상태 라벨로 맞췄습니다.
- MI `0.1927`, LSE `2.4076`, 기존 InfoNCE/거리·margin 구분은 변경하지 않았습니다.

## 검증 증거

- 정보이론 장 노출 HTML `mathcheck.py`: **15/15 PASS** (`backend/.venv/bin/python` 사용).
- 재생성 결정성:
  - `mutual-information-joint-grid.html`: 재생성 전후 SHA-256 `63fa6d3516e541a2198519aa387981f5338558089b92fe57c08db35c6126aae1`
  - `log-sum-exp-equality-grid.html`: 재생성 전후 SHA-256 `ddcfb9ac925b291250354d1e1ef2468a7b892be4d3301ac5859c7ddb76715960`
- 360×640 실제 렌더에서 MI 3상태와 LSE 2상태를 모두 전환했습니다. 두 자산 모두 `body.scrollWidth == body.clientWidth == 360`으로 수평 넘침이 없었습니다.
- 각 상태의 `aria-pressed` 전환, 한국어 버튼·설명, MathML 접근성 이름을 DOM에서 확인했고 MI 합·LSE 최댓값 빼기 상태를 스크린샷으로 육안 확인했습니다.
