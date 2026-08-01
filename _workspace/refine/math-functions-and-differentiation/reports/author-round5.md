# 챕터 3 접평면 확대 접근성 문면 교정 — Author Round 5

## 중계받은 결함

`tangent-plane-3d`의 `[확대]` SVG는 실제로 국소 축으로 전환되지만 `aria-label`이 “같은 축과 카메라에서 …”라고 선언해 화면의 확대 동작과 반대로 안내했습니다. 바로 아래 note는 “같은 카메라 방향에서 전체 범위와 … 확대 창”이라고 말하므로, 시각 정보와 화면낭독기 정보도 서로 모순됐습니다.

## 수정

- 생성 소스의 zoom 상태 `aria-label`을 다음과 같이 교정했습니다.
  - 이전: `같은 축과 카메라에서 접점 주변 곡면과 접평면을 겹쳐 비교`
  - 현재: `같은 카메라 방향에서 국소 축으로 확대해 접점 주변 곡면과 접평면을 겹쳐 비교`
- 생성 자산 `tangent-plane-3d.html`과 프론트 `assets.ts` 미러를 재생성·동기화했습니다.
- 본문, note, 상태 수, 축 범위, 카메라, 곡면·접평면, 색, MathML/수학 fixture, index는 수정하지 않았습니다.

## R4 보호 항목 보존

- `[전체 뷰]`: 회색 전체 곡면과 파란 접평면을 함께 표시합니다.
- `[확대]`: 같은 카메라 방향에서 `P=(0.6,0.4)` 주변의 국소 x/y/z 축으로 실제 확대합니다.
- 상태는 별도 SVG 2개이고 미선택 상태는 `display:none`입니다.
- Plotly·WebGL·`eval`·`atob`는 다시 도입하지 않았습니다.
- 다른 3D 자산 3개의 SHA-256은 R4와 동일합니다.
  - `partial-slice-3d.html`: `4639c24cfece07c130bdb3b99feaaff6a510ac845487639a30e837b050aefef6`
  - `derivative-zero-minimum.html`: `b61aaf7ab3918400c5424c833583a6f71089823a9d077c4d0e53cb1c8819c047`
  - `hessian-surfaces-states.html`: `c4c9a5c2fba3e5b24b64d629be557f7b56bbc1ceca4c491f9b789330d4faa853`

## 자동검사

- 생성 명령:
  - `MPLCONFIGDIR=/private/tmp/ssenbai-mpl backend/.venv/bin/python _workspace/content/math/functions-and-differentiation/visualizations/src/build-v3-html.py`
- `tangent-plane-3d.html` mathcheck: **1/1 PASS**
- 생성기 구문 검사: PASS
- 결정론 재생성: 두 번째 생성 후 SHA-256 동일
  - `tangent-plane-3d.html`: `97aaf2610b4961d4365f6f3108b7aa1f0900ee7842c4358a2e763d5dd88e804c`
- `python3 scripts/sync-viz-assets.py`: 프론트 미러 동기화 완료
- 소스·생성 HTML·프론트 `assets.ts`에서 새 문면 존재: PASS
- 소스·생성 HTML·프론트 tangent 자산에서 반려 문면 부재: PASS
- 프론트 tangent 문자열과 원본 HTML byte 동일: PASS

## 자가 점검

- 시각 학습자는 국소 축 전환을 보고, 화면낭독기 학습자는 “국소 축으로 확대”를 듣습니다.
- note의 “같은 카메라 방향”과 SVG `aria-label`의 “같은 카메라 방향”이 일치합니다.
- `aria-label`은 축이 같다고 주장하지 않으므로 실제 화면과 모순되지 않습니다.
- 이번 변경은 접근성 문면 한 곳과 그 생성물·미러에만 한정됐습니다.

## 독립 재검증 요청

`[확대]` 상태 SVG의 접근성 이름이 실제 국소 축 전환을 정확히 설명하는지, 반려 문면이 source/generated/frontend 세 경로에서 모두 사라졌는지 재검증을 요청합니다.
