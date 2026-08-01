# 챕터 3 제품 iframe 세로 overflow 교정 독립 검증 — Round 9

## 판정: PASS

Round 8의 유일한 FAIL은 해소됐다. 실제 Chrome에서 제품 iframe과 같은 `772×640`, 모바일 `360×640`을 각각 적용하고 네 자산의 전 9개 상태를 정지→회전→reset으로 전수 검사했다. 모든 경우 `documentElement.scrollHeight == clientHeight == 640`이었고 story/note가 완전히 보였다. 회전 중에도 높이·위치가 변하지 않았다.

Round 8 보호 항목도 유지됐다. 네 자산 모두 같은 단일 `#rotation-stage` SVG에서 좌표만 갱신하며, SVG/viewBox/stage/node 집합은 재생 전후 동일했다. `▶/Ⅱ` + `↻`, 20초 유한 회전, pause/resume/reset/state-change/자연 종료, 2/2/2/3 상태, 수학 fixture, 공간 기준, 결정론과 mathcheck에 회귀가 없다. 학습을 실제로 방해하는 새 결함은 발견하지 못했다.

## 이전 라운드 지적 해소 확인

| Round 8 FAIL | 직접 확인한 결과 | 판정 |
|---|---|---|
| `max_height_px=640`인데 desktop 문서가 701px여서 story/note가 최초 화면 밖으로 밀림 | 실제 Chrome `772×640`의 전 9개 상태에서 정지·회전·reset 모두 scrollHeight 640, story bottom `594.234375`, note bottom `621.609375`였다. 내부 세로 scrollbar가 없고 두 설명이 완전히 보였다. | 해소 |
| 저자 overflow 보고가 가로만 측정됨 | Round 9 독립 검사는 documentElement의 가로·세로 client/scroll, story/note bounding rect, 정지·회전 상태를 함께 측정했다. | 해소 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- Round 8 검증 때 보존한 격리 대조본 `/tmp/ssenbai-r8-critic.BX12eC/...`은 `critic-round8.md`의 네 해시와 일치한다.
- 생성 소스의 실제 diff는 세 CSS 변경뿐이다: body `padding-bottom:12px`, SVG 표시 폭 상한 `770px→650px`, `.note{margin:8px 0 0}`.
- 현재 네 HTML에서 이 세 CSS 차이만 역적용하면 각 파일이 Round 8 대조본과 byte-identical이다. 자산별 현재 크기는 Round 8보다 41자 늘었고 renderer, JS 상태머신, DOM, 상태/story/note 문면, `viz-math`, fixture/claim에는 다른 diff가 없다.
- 현재 해시는 저자 신고와 일치한다: tangent `beca90cc…c959`, derivative `1e86e5e0…8189`, partial `4d6db207…a08c`, Hessian `bd746c07…4252`.

## 제품 크기 전 9상태 실제 검사

### 772×640

| 자산 | 상태 | 정지/회전 scroll `(W,H)` | story bottom | note bottom | SVG 표시 크기 | 판정 |
|---|---|---:|---:|---:|---:|---|
| `tangent-plane-3d` | full / zoom | `772×640` | `594.234375` | `621.609375` | `650×439.1875` | PASS |
| `derivative-zero-minimum` | slope / minimum | `772×640` | `594.234375` | `621.609375` | `650×439.1875` | PASS |
| `partial-slice-3d` | x-slice / y-slice | `772×640` | `594.234375` | `621.609375` | `650×439.1875` | PASS |
| `hessian-surfaces-states` | bowl / dome / saddle | `772×640` | `594.234375` | `621.609375` | `650×439.1875` | PASS |

- 전 상태에서 `scrollWidth=clientWidth=772`, `scrollHeight=clientHeight=640`이다.
- story/note의 top과 bottom이 viewport 안이고 회전 180ms 뒤에도 bounding rect가 byte-for-byte 같은 수치였다.
- controls는 h1의 예약된 우측 padding 영역 안에 있고 제목 글자·상태 버튼과 겹치지 않았다.
- 재생 전후 stage는 `650×439.1875`, `viewBox="0 0 740 500"`로 불변이었다.

### 360×640

| 자산 | 상태 | 정지/회전 scroll `(W,H)` | 최대 story bottom | 최대 note bottom | SVG 표시 크기 | 판정 |
|---|---|---:|---:|---:|---:|---|
| `tangent-plane-3d` | full / zoom | `360×640` | `363.453125` | `410.203125` | `334×225.671875` | PASS |
| `derivative-zero-minimum` | slope / minimum | `360×640` | `362.3125` | `409.0625` | `334×225.671875` | PASS |
| `partial-slice-3d` | x-slice / y-slice | `360×640` | `362.3125` | `389.6875` | `334×225.671875` | PASS |
| `hessian-surfaces-states` | bowl / dome / saddle | `360×640` | `381.0625` | `427.8125` | `334×225.671875` | PASS |

- 전 상태에서 가로·세로 overflow 0, story/note 완전 노출, 회전 중 위치 불변이다.
- h1 우측 content 한계와 controls 사이에 여유가 있고, 상태 버튼·stage와 겹치지 않았다.
- 740:500 비율, 축·눈금·핵심 label의 가시성이 유지됐다.

## 동일 장면·회전 제어 회귀 검사

- 네 자산의 전 9개 상태에서 재생 전후 SVG 1, image 0, `.frame` 0이었다.
- tangent full/zoom node 639/535, derivative slope/minimum 647/646, partial 두 상태 650/650, Hessian bowl/dome/saddle 648/648/644였다. 각 상태에서 재생 전후 태그·class·문면을 정렬한 polygon/path/circle/text node 집합과 node 수가 같았다.
- 모든 상태에서 재생 전후 stage rect와 `viewBox="0 0 740 500"`가 같고 story/note 위치도 같았다. 재생 순간 image/frame/viewBox/축/높이 swap과 레이아웃 점프는 0이다.
- 보이는 rotation controls는 정확히 `▶/Ⅱ` 토글과 인접한 `↻` 두 개다. `rotation-stop`, 텍스트 재생/정지 버튼, 세 번째 control은 없다.
- tangent에서 pause 각도 `-0.54851161`이 350ms 뒤에도 같았고 resume 뒤 `-0.35998463`로 이어졌다. 회전 중 zoom 전환은 즉시 `-0.83775804`, stopped, `▶`로 돌아갔다.
- tangent를 실제 20.5초 실행한 뒤 `-0.83775804`, stopped, `▶`, “한 바퀴 회전이 끝나 원래 보기에서 정지했습니다.”가 됐다. 종료 뒤에도 scroll 772×640, story/note 완전 노출, SVG 1/image 0/frame 0/node 639였다.
- source의 rAF는 Round 8과 byte-identical하며 `projectScene()`만 호출한다. `replaceChildren()`은 상태 구성 때만 호출된다. 자동재생·무한회전·랜덤·외부 네트워크 경로는 없다.

## 실제 스크린샷 공간감·학습 증거

- 772px에서 SVG가 650px로 줄었지만 네 장면 모두 축·눈금·바닥 grid/contour·wire mesh가 읽혔다. 화면의 불필요한 공백이 줄고 story/note까지 한 화면에 함께 들어왔다.
- tangent 확대 상태에서 국소 축, 접점 P, 파란 접평면, surface mesh와 가장자리 차이가 구분됐다.
- derivative 경사/최저점은 주황 경사 접평면과 파란 수평 접평면, 바닥 contour가 명확히 대비됐다.
- partial 두 상태는 절단면·굵은 단면곡선·검정 접선·P와 높이 guide가 함께 보였다.
- Hessian 세 상태는 그릇·뒤집힌 그릇·안장, 검정 x 단면·주황 y 단면, `λx/λy` 부호가 읽혔다.
- 360px에서도 동일 핵심 요소와 상태 버튼, story/note가 잘리지 않았다. Round 8에서 보호한 정적 판단 의미는 축소 후에도 충분하다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

스테이징 7개 절의 collapse는 0개이고 본문·flow는 변경되지 않았다. 회전을 누르지 않는 경로에서도 §2의 접평면·바닥 후보, §4의 두 편미분 절단, §5의 곡률 부호 비교에 도달한다. Round 8에서 깨졌던 desktop 자산 note의 최초 노출도 복원돼, 접힌 내용을 열거나 iframe 내부를 스크롤하지 않고 시각자료의 비교 규칙까지 읽을 수 있다.

## 하류 인용 보존 확인

- §2 `[전체 뷰]`/`[확대]`, 접점 P, 파란 접평면, 최대 차이 `0.0878`, `[경사진 지점]`/`[최저점]`은 상태·화면·계산에 남아 있다.
- §4 `[y 고정 — x로 자르기]`/`[x 고정 — y로 자르기]`, `(1.5,1.0)`, 기울기 3/2는 버튼·story·화면 요소에 남아 있다.
- §5 볼록·오목·안장, x 단면 검정/y 단면 주황, 고유값 부호 `(+,+)/(-,-)/(+,-)`가 세 상태에 남아 있다.
- CSS 세 항목 외 Round 8과 byte-identical이므로 사라진 본문·상태·note/story·fixture/claim·하류 앵커는 없다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓:** 재발 없음. 장면·수식은 Round 8과 동일하고 실제 축소 렌더에서도 핵심 관계가 보인다.
2. **목록 판본 어긋남:** 재발 없음. 상태 수·순서·문면은 2/2/2/3이다.
3. **인용 문자열이 화면에 없음:** 재발 없음. 상태 이름·점·기울기·부호는 실제 렌더에 있다.
4. **결론을 가르는 변수가 화면에 없음:** 재발 없음. 접평면·절단면·단면·접선·부호가 노출된다.
5. **고정 높이·좁은 폭 잘림:** Round 8 결함 해소. 두 viewport×9상태×정지/회전에서 가로·세로 overflow 0, story/note 완전 노출이다.
6. **같은 문자열/개념의 색 충돌:** 재발 없음. CSS 색 역할에는 diff가 없다.
7. **무출처 빈도·최상급 단정:** 새 발생 없음. 본문 산문은 변경되지 않았다.
8. **순서 없는 것에 순서 주장:** 새 발생 없음. 상태 계약은 그대로다.
9. **자산 간 상호작용:** 네 자산 6쌍을 상태·색·controls·높이·공통 상태머신으로 대조했다. iframe별 자체완결이고 서로의 상태/rAF를 참조하지 않는다.
10. **“반영했다”가 실제로 반영됐는가:** 반영됐다. 저자 신고 수치는 772px/360px 전 9개 상태의 독립 Chrome 측정과 일치했다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- tangent의 매우 옅은 cream surface와 primary-blue wire/접평면 조합은 Round 8과 동일하다. 축소 후 실제 전체/확대 화면에서도 mesh와 면 채움으로 구분됐으며 이번 diff가 만든 회귀는 아니다.
- surface painter 정렬은 같은 polygon node의 DOM 순서만 바꾼다. node 교체·새 장면 생성은 아니며 node 집합과 학습 요소는 보존된다.
- Chrome 확장 프로그램 자체 warning은 있었지만 네 `127.0.0.1:8779` 자산 URL의 warning/error는 0건이었다.
- 저자가 신고한 body 자체 높이 `634px`은 독립 측정 결과에 따로 기록하지 않았다. documentElement 640/640, story/note rect와 실제 무스크롤 화면만으로 높이 계약은 충분히 확인했으며 이 미측정 수치를 PASS 근거로 쓰지 않았다.

## 자가신고 4건에 대한 판단

1. **Round 8의 불완전한 overflow 주장을 철회하고 세로·story/note까지 측정:** 사실이다. 독립 측정도 같은 결과를 냈다.
2. **두 viewport에서 최초 상태가 아니라 9개 상태 전수 검사:** 사실이다. 각 상태를 직접 선택하고 정지·회전·reset을 측정했다.
3. **장면을 비율 왜곡하지 않고 740:500을 유지한 채 표시 폭만 조정:** 사실이다. desktop `650×439.1875`, mobile `334×225.671875`로 두 경우 모두 1.48 비율이다.
4. **772px에서 note 여유 약 18.39px, body content 높이 634px:** note 여유는 사실이다(`640-621.609375=18.390625`). body 634px은 독립 결과에 따로 기록하지 않아 미확인이며, 대신 documentElement client/scroll 640/640과 실제 무스크롤 화면을 확인했다.

## 결정론·수학·자체완결 검사

- source compile: PASS.
- `backend/.venv/bin/python tools/viz/mathcheck.py <4 assets>`: 4/4 PASS.
- 격리 복제본 빌드 2회: 네 해시가 서로 같고 현재물과 byte-identical.
- fixture/claim: 접점 높이 `0.5848708561971804`, 경사진 점 높이 `.982`, 편미분 `3`, Hessian `[2,-2]` 보존.
- `rotation-stop`, `.frame`, `<img>`, `scene.innerHTML`, 8초 상수, fetch/XHR/WebSocket, random/date/interval: 네 생성물 모두 0건. SVG namespace 외 외부 URL 없음.

## 잘 된 점 (되돌리지 말 것)

- `772×640`과 `360×640`의 전 9개 상태에서 정지·회전 모두 가로·세로 overflow 0, story/note 완전 노출을 되돌리지 말 것.
- SVG 표시 폭을 바꾸면서 `viewBox="0 0 740 500"`와 740:500 비율, 투영·좌표·수학 장면을 보존한 것을 되돌리지 말 것.
- 정지와 재생을 하나의 `#rotation-stage` scene graph로 유지하고 SVG/image/frame/viewBox/축/높이 swap을 제거한 구조를 되돌리지 말 것.
- 재생 중 polygon/path/circle/text node 집합과 축·눈금·바닥 grid/contour·surface/wire mesh·상태별 강조 요소를 보존하는 계약을 되돌리지 말 것.
- 단일 `▶/Ⅱ` Play/Pause와 인접 `↻` Reset, 정확히 두 controls를 되돌리지 말 것.
- 20초 유한 360°, 현재 각도 pause, 이어서 resume, reset/상태 변경/자연 종료의 최초 각도·정지 계약을 되돌리지 말 것.
- 2/2/2/3 상태, 선택 상태만 구성하는 점진 공개, 각 상태의 story/alt/note와 fixture/claims를 되돌리지 말 것.
- tangent의 접평면/높이 기준, derivative의 경사·수평 접평면, partial의 절단면·단면·접선, Hessian의 두 곡률 단면과 부호를 되돌리지 말 것.
- 자동재생·무한회전·랜덤·외부 네트워크 없이 strict-CSP에서 자체완결되는 구조와 byte-identical 재생성, mathcheck 4/4를 되돌리지 말 것.
