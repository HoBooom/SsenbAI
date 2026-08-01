# 2.4 `precision-loss-states` +1 직관 개선 — 저자 보고 Round 2

## 중계받은 FAIL

> 단일 중대 결함: `_workspace/content/math/linear-algebra-numerics/visualizations/index.json:96`의 구 제목(눈금 밀도)이 `VisualizationFrame`에서 실제 iframe 접근성 title·가시 figcaption으로 렌더되어 새 HTML/staging 제목(같은 +1, 다른 저장 결과)과 충돌합니다.

## 수정 범위

이번 라운드에 허가된 공유 인덱스의 `precision-loss-states` 항목 `title` 한 필드만 수정했습니다.

- 이전: `부동소수점 눈금자 — 작은 수는 촘촘, 큰 수는 성김`
- 현재: `같은 +1, 다른 float64 저장 결과`

이제 다음 세 제목이 글자 그대로 일치합니다.

1. `index.json`의 접근성·figcaption 공급 제목
2. `precision-loss-states.html`의 `<title>`과 `<h1>`
3. `04-floating-point-stability.json` visual의 `caption`

`concept.json`, 프론트 미러, HTML, 생성 소스, 다른 index 항목과 다른 자산은 수정하지 않았습니다.

## 자가신고

1. 공유 파일을 전체 재직렬화하지 않고 한 줄만 패치했습니다.
2. 구조적 diff 경로는 `/items/6/title` 하나뿐입니다.
3. 인덱스 항목 수, 타입 분포, `precision-loss-states`의 `bound_section`·`type`·`asset`·sandbox는 변하지 않았습니다.
4. Round 1의 두 상태·수학 fixture·360px 배치·선노출 규율은 이번 라운드에서 건드리지 않았습니다.

## 불변식 검증

| 항목 | 수정 전 | 수정 후 | 판정 |
|---|---:|---:|---|
| 전체 item 수 | 13 | 13 | 동일 |
| `frames` | 1 | 1 | 동일 |
| `interactive` | 11 | 11 | 동일 |
| `plot` | 1 | 1 | 동일 |
| target item 수 | 1 | 1 | 동일 |
| `bound_section` | `floating-point-stability` | `floating-point-stability` | 동일 |
| `type` | `interactive` | `interactive` | 동일 |

추가 확인:

- JSON 파싱 — PASS
- 변경 경로 단언 `['/items/6/title']` — PASS
- HTML `<title>`·`<h1>` = `같은 +1, 다른 float64 저장 결과` — PASS
- staging visual `caption` = `같은 +1, 다른 float64 저장 결과` — PASS

## 검수 요청

제품 렌더에서 iframe 접근성 title과 가시 figcaption이 더 이상 눈금 밀도를 주인공으로 부르지 않고, HTML 안의 첫 판단인 `같은 +1, 다른 float64 저장 결과`와 일치하는지만 재검증해 주세요.
