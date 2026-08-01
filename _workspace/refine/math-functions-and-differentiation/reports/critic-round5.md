# 챕터 3 접평면 확대 접근성 교정 검증 — Round 5

## 판정: PASS

Round 4의 단일 중대 결함이 해소됐다. `[확대]` SVG의 접근성 이름은 실제 제품에서 **“같은 카메라 방향에서 국소 축으로 확대해 접점 주변 곡면과 접평면을 겹쳐 비교”**로 노출된다. 반려 문면 **“같은 축과 카메라에서…”**는 생성 소스·생성 HTML·프론트 미러·실제 제품 DOM에서 모두 사라졌다.

새 문면은 실제 국소 x/y/z축, visible note의 “같은 카메라 방향” 및 전체→확대 관찰과 일치한다. 이번 변경이 Round 4의 시각·반응형·상태·CSP·수학·결정론·미러 보호 항목을 훼손한 증거도 발견하지 못했다.

## 이전 라운드 지적 해소 확인

| Round 4 지적 | 직접 확인한 결과 | 판정 |
|---|---|---|
| 확대 상태 `aria-label`이 실제 국소 축 전환을 “같은 축”이라고 반대로 설명 | 소스·HTML·frontend·실제 `localhost:3001` 활성 확대 SVG에서 새 문면을 확인했다. 반려 문면은 네 경로 모두 0건이다. | 해소 |
| 접근성 설명과 visible note가 모순 | 새 aria는 “같은 카메라 방향”·“국소 축으로 확대”, note는 “같은 카메라 방향에서 전체 범위와 접점 주변 확대 창”이라고 말해 같은 변화를 설명한다. | 해소 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 변경은 `build-v3-html.py`의 tangent zoom 상태 alt 한 문면과 그 생성 HTML·frontend 미러에 한정된다.
- 반려 문면 `같은 축과 카메라에서 접점 주변 곡면과 접평면을 겹쳐 비교`는 source/generated/frontend/product DOM에서 0건이다.
- 새 문면 `같은 카메라 방향에서 국소 축으로 확대해 접점 주변 곡면과 접평면을 겹쳐 비교`는 네 경로에 모두 존재한다.
- tangent SHA-256은 저자 신고와 같은 `97aaf2610b4961d4365f6f3108b7aa1f0900ee7842c4358a2e763d5dd88e804c`다.
- 다른 세 3D HTML은 Round 4 보호 해시와 정확히 같다: partial `4639c24...aefef6`, derivative-zero `b61aaf7a...19c047`, Hessian `c4c9a5c2...faa853`.
- workspace/frontend `concept.json`과 `visualizations/index.json`은 각각 byte-identical이고, 네 HTML은 `frontend/.../assets.ts`의 대응 문자열과 모두 byte-identical이다.

## 실제 제품 iframe·접근성 검사

- `localhost:3001/lessons/math.functions-and-differentiation/s/2`에서 `[확대]`를 눌러 활성 프레임이 `zoom` 하나, `full`은 `display:none`, `aria-pressed=true`는 확대 버튼 하나임을 확인했다.
- 활성 SVG의 `aria-label`은 새 문면과 글자 그대로 일치했다. 제품 iframe 내부 HTML에 반려 문면은 없었다.
- 실제 확대 상태 눈금은 x `0.4/0.6/0.8`, y `0.2/0.4/0.6`, z `0.2/0.4/0.6/0.8`로 국소 축 전환 설명과 일치했다.
- 768px에서 `scrollWidth == clientWidth == 553`, `scrollHeight == clientHeight == 633`; 360px에서 `scrollWidth == clientWidth == 226`, `scrollHeight == clientHeight == 402`였다.
- 360/768px 제품 경로 console error는 0건이었다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

본문·flow·collapse는 변경되지 않았고 7개 절 collapse는 0개다. sighted 경로는 `[전체 뷰]`의 전체 곡면·접평면에서 `[확대]`의 국소 축·겹침으로 진행한다. 화면낭독기 경로도 이제 “국소 축으로 확대”를 명시해 같은 관찰 순서와 인과로 “미분은 국소 평면 근사”라는 목표에 도달한다.

## 하류 인용 보존 확인

- §2 본문의 `[전체 뷰]`·`[확대]`, “파란 접평면”, “같은 점 근처를 확대”, “이 좁은 창”은 시각 화면과 접근성 설명 모두에서 성립한다.
- visible note와 aria가 모두 같은 카메라 **방향**과 국소 축 확대를 말해 더 이상 서로 충돌하지 않는다.
- §2→§4→§6의 미분·국소 변화율·gradient·유한차분 연결 문장은 변경되지 않았다.
- 다른 세 3D 자산은 Round 4 해시 그대로여서 상태 라벨·기준면·본문 인용이 보존됐다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓:** 재발 없음. 전체·확대 화면, visible note, aria가 같은 현상을 설명한다.
2. **목록 판본 어긋남:** 재발 없음. 상태 수 2/2/2/3, 버튼 문면, tangent note·aria가 일치한다.
3. **인용 문자열이 화면에 없음:** 재발 없음. 파란 접평면·국소 확대·국소 축이 실제 화면과 접근성 이름에 있다.
4. **결론을 가르는 변수가 화면에 없음:** 재발 없음. 국소 눈금과 곡면·접평면의 겹침이 화면에 있고 aria도 축 전환을 명시한다.
5. **고정 높이 선언값이 좁은 폭에서 잘림:** 재발 없음. 360/768px 확대 상태 overflow 0이다.
6. **같은 문자열이 두 자산에서 다른 색:** 재발 없음. tangent의 곡면=회색·접평면=파랑이 유지되고 다른 세 자산은 해시 그대로다.
7. **무출처 빈도·최상급 단정:** 새 발생 없음. 본문 산문은 변경되지 않았다.
8. **순서 없는 것에 순서 주장:** 재발 없음. 전체→확대 순서는 실제 축 범위 축소와 두 면의 국소 겹침으로 근거가 있다.
9. **자산 간 상호작용:** 4개 자산의 6쌍을 변경 해시·축·색·기준면 역할로 대조했다. 새 충돌은 없다.
10. **“반영했다”가 실제로 반영됐는가:** 반영됐다. 새 문면은 source/generated/frontend/product 네 경로에 있고 반려 문면은 네 경로에서 없다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- 360px 실제 iframe 폭은 226px라 숫자 눈금이 작다. 그러나 전체/확대의 범위 차이와 두 면의 구분이 가능하고 잘림·overflow가 없어 학습 훼손 결함으로 보지 않았다.
- tangent의 두 상태는 동일 카메라 방향에서 서로 다른 축 범위를 사용한다. 이는 실제 확대를 위한 확정 계약이며, 새 aria가 그 차이를 정확히 드러낸다.

## 자가신고 4건에 대한 판단

1. **aria 문면 교정:** 사실이다. 새 문면이 source/generated/frontend/product에 존재한다.
2. **반려 문면 완전 제거:** 사실이다. 네 경로에서 0건이다.
3. **본문·note·시각·상태 보호:** 사실이다. 실제 제품 상태 전환과 DOM을 확인했고 concept는 source/frontend에서 동일하다.
4. **자동검사·다른 자산 보호:** 사실이다. mathcheck 4/4, byte-identical 재생성 4/4, 미러 정합, 다른 세 3D 해시 보존을 확인했다.

## 자동·정합 검증

- `backend/.venv/bin/python tools/viz/mathcheck.py ...` — 4/4 PASS.
- 임시 복제본에서 `build-v3-html.py`를 실행한 뒤 네 HTML을 원본과 비교 — 4/4 byte-identical.
- 네 HTML에서 Plotly·`eval(`·`atob(`·canvas·비결정 API — 0건.
- source/frontend `concept.json`·`index.json` byte 비교 — PASS.
- 원본 HTML ↔ frontend `assets.ts` 대응 문자열 byte 비교 — 4/4 PASS.

## 잘 된 점 (되돌리지 말 것)

- 확대 SVG의 새 접근성 문면과 반려 문면 제거를 되돌리지 말 것.
- `[전체 뷰]`의 회색 전체 곡면·파란 접평면·접점·높이 기준선을 되돌리지 말 것.
- `[확대]`의 P±0.25 국소 x/y축·국소 z축, 같은 카메라 방향·원근 투영을 되돌리지 말 것.
- 두 상태의 곡면=회색·접평면=파랑 색 문법과 visible note의 “같은 카메라 방향”, “확대 창”, “접평면은 파란색” 설명을 되돌리지 말 것.
- 선택 상태 하나만 노출하고 다음 상태를 `display:none`으로 숨기는 계약, 2개 버튼, `aria-pressed`, 동일 SVG `viewBox`를 되돌리지 말 것.
- Plotly·WebGL·`eval(atob(...))` 없는 자체완결 토큰 SVG와 strict-CSP 실제 제품 렌더를 되돌리지 말 것.
- `max_height_px=640`에서 360/768px 무잘림·무overflow·console error 0 상태를 되돌리지 말 것.
- `partial-slice-3d`의 절단면·단면곡선·접선, `derivative-zero-minimum`의 기울어진/수평 접평면, Hessian의 볼록·오목·안장 비교를 되돌리지 말 것.
- mathcheck 4/4, byte-identical 결정론 재생성, source/frontend/index 동기화를 되돌리지 말 것.
- Round 3~4에서 보호한 확정 본문·실습 셀·code/static output과 §1 모델-함수 대응, §4 gradient 방향성·등고선 연결을 되돌리지 말 것.
