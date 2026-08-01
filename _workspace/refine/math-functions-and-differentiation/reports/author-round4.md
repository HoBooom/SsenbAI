# 챕터 3 접평면 전체→확대 관찰 교정 — Author Round 4

## 교정 대상

- 대상: §2 `derivative-and-tangent`의 `tangent-plane-3d`
- 중계받은 결함: `[전체 뷰]`에는 본문이 말하는 접평면이 없고, `[확대]`는 전체 축을 유지한 채 패치만 더해 실제 확대가 아니며, 접평면 색도 본문의 파랑과 달랐습니다.
- 수정 범위: `_workspace/content/math/functions-and-differentiation/visualizations/src/build-v3-html.py`의 tangent 분기, 생성 자산 `tangent-plane-3d.html`, 프론트 미러. 본문·실습 셀은 수정하지 않았습니다.

## 실제 수정

1. **`[전체 뷰]`에 비교 대상을 복구했습니다.**
   - 회색 곡면과 파란 접평면을 첫 상태에서 함께 표시합니다.
   - 접점과 높이 기준선도 유지해 본문의 “곡면 위 한 점에 파란 접평면이 닿아 있다”는 관찰이 화면에서 성립합니다.

2. **`[확대]`를 실제 국소 창으로 바꿨습니다.**
   - 접점 `P=(0.6, 0.4)` 주위 `x∈[0.35,0.85]`, `y∈[0.15,0.65]`만 주 화면에 사용합니다.
   - z축도 국소 곡면과 접평면이 차지하는 `[0.2,0.95]`로 고정해, 곡면과 접평면의 겹침이 화면 대부분에서 보입니다.
   - 카메라 방향·원근 투영은 전체 뷰와 동일하게 유지했습니다.
   - 회색 곡면, 파란 접평면이라는 본문 색 문법을 두 상태에서 동일하게 유지했습니다.

3. **다음 상태 답 미노출 계약을 유지했습니다.**
   - 두 상태는 별도 SVG이고 선택되지 않은 상태는 `display:none`입니다.
   - 버튼 `aria-pressed`와 `.frame.on`은 선택 상태 하나에만 적용됩니다.

## 보호 항목 처리

- Plotly·WebGL·`eval(atob(...))`는 다시 도입하지 않았습니다.
- `partial-slice-3d`, `derivative-zero-minimum`, `hessian-surfaces-states`의 생성 SHA-256은 Round 3 값과 동일합니다. 세 자산의 절단면·접선·곡률 단면·고정 축/카메라를 건드리지 않았습니다.
- tangent의 **카메라 방향은 동일**하게 유지했습니다. 다만 두 상태의 동일 축 범위는 `[확대]`를 실제 확대 창으로 만들어야 한다는 핵심 관찰 계약과 직접 충돌하므로, tangent에 한해 전체 범위와 국소 범위를 각각 결정론적으로 고정했습니다. 이 변경이 이번 결함을 해소하는 본질적 수정입니다.
- `max_height_px=640`, 반응형 `svg{width:100%;height:auto}`, 동일 상태별 SVG viewBox, 2상태 수를 유지했습니다.
- `concept.json`, notebook, 다른 3D 생성 분기는 수정하지 않았습니다.

## 검증 결과

### 자동 게이트

- `backend/.venv/bin/python tools/viz/mathcheck.py` — 4개 3D 자산 **4/4 PASS**
- 생성기 구문 검사 — PASS
- Plotly / `eval(` / `atob(` — tangent 생성물 0건
- 결정론 재생성 — 2회 생성 후 SHA-256 동일
  - `tangent-plane-3d.html`: `224bdff2668b9e670f0b15f5c81d072307eca70503500e72de392c43e2fe178b`
  - `partial-slice-3d.html`: `4639c24cfece07c130bdb3b99feaaff6a510ac845487639a30e837b050aefef6`
  - `derivative-zero-minimum.html`: `b61aaf7ab3918400c5424c833583a6f71089823a9d077c4d0e53cb1c8819c047`
  - `hessian-surfaces-states.html`: `c4c9a5c2fba3e5b24b64d629be557f7b56bbc1ceca4c491f9b789330d4faa853`
  - `index.json`: `475f057a68888552c440faeb5029fb7c084b03750d205436520b6a1cd390f697`
- `python3 scripts/sync-viz-assets.py` — 프론트 미러 동기화 완료
- workspace/frontend `index.json` byte 비교 — PASS
- frontend `assets.ts`의 tangent 문자열과 원본 HTML 일치 — PASS

### worktree 제품 경로 확인

- 별도 worktree dev 경로에서 iframe 높이 640, SVG 2개, 활성 SVG 1개, 버튼 2개를 확인했습니다.
- `[확대]` 전환 뒤 활성 상태는 `zoom`, `aria-pressed=true`였고, 국소 눈금 `0.4/0.6/0.8`이 보이며 전체 범위 눈금 `-2`는 보이지 않았습니다.
- `[전체 뷰]` 전환 뒤 활성 상태는 `full`, 전체 범위 눈금과 파란 접평면 토큰이 실제 SVG에 존재했습니다.
- 768px: iframe 내부 `scrollWidth == clientWidth == 553`, `scrollHeight == clientHeight == 638`.
- 360px: iframe 내부 `scrollWidth == clientWidth == 226`, `scrollHeight == clientHeight == 638`.
- 루트 요청에 따라 추가 브라우저 검사는 중단했으며, localhost:3001 reseed와 최종 독립 제품 검증은 루트가 수행합니다.

## 자가 점검

- 본문 주장이 그림에서 거짓이던 두 지점(첫 상태의 접평면 부재, 둘째 상태의 비확대)을 해소했습니다.
- 본문이 지정한 파란 접평면을 두 상태 모두에 적용했습니다.
- 상태 버튼의 문면과 실제 변화가 `전체 범위 → 접점 주변 국소 범위`로 일치합니다.
- 다른 세 3D 자산과 본문·실습·index 계약의 회귀가 없음을 해시와 정합 검사로 확인했습니다.

## 독립 재검증 요청

Round 3의 단일 FAIL 사유인 `tangent-plane-3d`의 전체→국소 확대 관찰이 실제 제품 iframe에서 성립하는지 재검증을 요청합니다. 특히 `[전체 뷰]`의 파란 접평면 존재, `[확대]`의 국소 축 전환, 360px에서 곡면·접평면 구분과 overflow 0을 확인해 주세요.
