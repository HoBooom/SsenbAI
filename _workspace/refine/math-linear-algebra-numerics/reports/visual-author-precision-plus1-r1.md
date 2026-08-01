# 2.4 `precision-loss-states` +1 직관 개선 — 저자 보고

## 범위

사용자 결정에 따라 `precision-loss-states` 하나만 개선했습니다. 소유 범위 안에서 생성 소스, 생성 HTML, `04-floating-point-stability.json`의 해당 visual 해설만 수정했습니다. `concept.json`, `index.json`, 프론트 미러, 다른 시각자료는 수정하지 않았습니다.

## 설계-우선 점검

1. **난점** — 기존 화면은 촘촘한 눈금과 성긴 눈금을 먼저 읽게 해, 학습자가 실제로 기억해야 할 `같은 +1인데 저장 결과가 다르다`는 판단이 뒤로 밀렸습니다.
2. **표현 선택** — 자유 배치 상태 비교이므로 경로 A의 2D 대비 패널을 유지했습니다. 첫 상태는 왼쪽·오른쪽의 동일 파이프라인, 두 번째 상태는 저장 차이의 수치적 이유를 보여 줍니다.
3. **스토리보드** — `[결과 비교]`에서 `입력 → +1 → 정확한 결과 후보 → float64 저장 결과`를 두 패널에 동시에 노출하고, `[저장 이유]`에서만 `ULP=2 → 중간 후보 → 가수 LSB 0 선택`을 풉니다.
4. **관찰 뒤의 결정** — 학습자는 `3+1`은 4로 바뀌지만 `10¹⁶+1`은 float64 저장 뒤 `10¹⁶`으로 남는다는 사실을 먼저 판단하고, 그 뒤 눈금 간격과 ties-to-even을 원인으로 설명할 수 있습니다.

## 변경 내용

- 제목을 `같은 +1, 다른 float64 저장 결과`로 바꿨습니다.
- 상태를 `[결과 비교]`와 `[저장 이유]` 두 개로 재구성했습니다.
- 첫 상태의 왼쪽은 `3 + 1 → 4`, 오른쪽은 `10¹⁶ + 1 → 10¹⁶`을 같은 위치·순서로 보여 줍니다.
- 두 패널 모두 입력, `+1`, 정확한 결과 후보, float64 저장 결과를 위에서 아래로 분리했습니다.
- `ULP=2`, 두 저장 후보 `10¹⁶`·`10¹⁶+2`, LSB `0`·`1`, ties-to-even은 두 번째 상태 하단의 보조 설명으로 내렸습니다.
- 첫 상태에서는 두 번째 상태의 ULP·LSB 설명이 `display:none`인 별도 프레임에 있어 선노출되지 않습니다.
- 360px에서 SVG가 324px 너비로 렌더되도록 해당 상태만 `max-width:420px`로 제한했습니다.
- aggregate 생성기의 선택적 대상 인자를 추가해 `python .../ch2-v3-diagrams.py precision-loss-states`가 다른 자산을 다시 쓰지 않도록 했습니다.
- visual caption과 `body_md`를 상태 라벨과 동일하게 맞추고, 같은 `+1`의 결과 대비를 첫 문단으로 올렸습니다. 눈금 밀도·ULP·ties-to-even은 `[저장 이유]` 문단으로 내렸습니다.

## 보호한 정확성

- fixture `small=3`, `large=10000000000000000`을 유지했습니다.
- `3+1=4`, `10¹⁶+1`의 float64 동일성, `np.spacing(10¹⁶)=2` claims와 `VIZMATH.add`·`nextGap` 계산을 유지했습니다.
- ties-to-even이 보는 짝홀은 십진수 끝자리가 아니라 저장 가수의 마지막 비트라는 한정을 유지했습니다.
- 다른 Route-A HTML 5개의 SHA-256은 작업 전후 동일합니다.

## 자가신고

1. **모바일 보조 문구 크기** — 360px에서 첫 판단을 담당하는 등식·저장 결과는 크게 유지했고, ULP·LSB 문구는 의도적으로 한 단계 작게 배치했습니다. 실렌더에서 겹침 없이 읽히지만, 보조 문구가 주인공처럼 보이지 않도록 위계를 낮춘 선택입니다.
2. **상태 선노출** — 첫 상태 DOM snapshot에는 결과 파이프라인만 노출되고 ULP·LSB 텍스트는 나타나지 않았습니다. 두 번째 프레임은 계산 전 `display:none`, 버튼 전환 후 첫 프레임이 `display:none`임을 확인했습니다.
3. **기존 claim 구조** — `large_lost`의 기존 claim/ref 문면은 이번 범위에서 바꾸지 않았습니다. 큰 수 동일성과 ULP=2는 `mathcheck` 및 화면 fixture로 재확인했습니다.
4. **회귀 범위** — `concept.json`, `index.json`, 프론트 미러를 건드리지 않았습니다. 다른 자산은 선택 생성 전후 해시가 동일합니다.

## 검증

- `python3 -m py_compile .../src/ch2-v3-diagrams.py` — PASS
- `python3 .../src/ch2-v3-diagrams.py precision-loss-states` — PASS
- 같은 명령 재실행 전후 생성 HTML SHA-256 동일 — `c1e58ebfc01eba8feeb6eab9b676a09931a629f32e5830887981f68b6409a990`
- `backend/.venv/bin/python tools/viz/mathcheck.py .../precision-loss-states.html` — **1/1 PASS**
- section JSON 파싱·visual 1건·상태 해설 라벨 2/2 일치 — PASS
- 360×700 브라우저 실렌더:
  - `scrollWidth=clientWidth=360`, 가로 넘침 0
  - 문서 높이 499px, 600px 제한 안에서 잘림 0
  - 활성 SVG 324×333px
  - 두 상태 전환과 `aria-pressed` 갱신 정상
  - 페이지 출처의 warning/error 0; 확인된 warning은 브라우저 확장 content script에서만 발생
- 소유 외 Route-A HTML 해시 불변:
  - `matmul-structure-frames` `c2fc092c…`
  - `transpose-flip` `6517af4d…`
  - `rank-collapse-states` `5b77f19e…`
  - `broadcast-stamp-states` `71a7945d…`
  - `cpu-vs-gpu-painting` `69893967…`

## 검수 요청

첫 2초의 시선이 눈금 밀도가 아니라 왼쪽 `3 + 1 → 4`와 오른쪽 `10¹⁶ + 1 → 10¹⁶`의 대비에 머무는지, 그리고 두 번째 상태의 ULP·LSB가 보조 근거로 충분한지만 독립 검수해 주세요.
