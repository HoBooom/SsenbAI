# 챕터 3 true-3D 동일 장면 회전 제어 독립 검증 — Round 8

## 판정: FAIL

정지와 재생은 네 자산 모두 같은 `#rotation-stage` SVG를 사용한다. 실제 Chrome에서 재생 전후 SVG/image/frame 수, viewBox, stage 크기, polygon/path/circle/text의 태그·class·문면 집합이 같았고 좌표만 변했다. 단일 `▶/Ⅱ` + `↻`, 20초 유한 360°, pause/resume/reset/state-change/종료 계약도 직접 실행에서 성립했다. 네 자산의 정적 장면은 축·눈금·바닥 grid/contour·wire mesh와 접평면·절단면·접선·곡률 단면을 실제 스크린샷에서 충분히 드러냈다.

그러나 제품의 고정 iframe 높이와 같은 `772×640` 실제 Chrome 조건에서 네 문서 모두 `clientHeight=640`, `scrollHeight=701`이었다. story 하단은 `640.84px`, note 하단은 `670.22px`여서 설명 하단이 최초 화면 밖으로 밀리고 내부 세로 스크롤이 생긴다. 최신 사용자 결정의 desktop overflow 0과 고정 높이 계약을 어기며, 저자 보고는 가로 overflow만 측정해 이를 놓쳤다. 학습자가 그림의 상태 의미와 색 규약을 보충하는 설명을 같은 화면에서 읽지 못하므로 FAIL이다.

## 이전 라운드 지적 해소·보호 확인

| Round 7 확정 항목 / 최신 사용자 결정 | 직접 확인한 결과 | 판정 |
|---|---|---|
| reduced-motion에서도 명시적 Play가 작동하고 자동재생은 없음 | 현재 source/generated에는 motion preference로 Play를 막는 분기가 없다. 초기 `data-running=false`, 예약 회전 없음이며 사용자가 누를 때만 rAF가 시작된다. | 보존 |
| 재생 순간 다른 정적 SVG·회전 SVG로 바뀌지 않음 | 네 자산 모두 SVG 1, image 0, `.frame` 0이다. 재생 전후 같은 `#rotation-stage`, `viewBox="0 0 740 500"`, stage 크기, 노드 집합을 유지했다. | 해소 |
| 단일 Play/Pause + Reset 2 controls | 네 자산의 `.rotation-controls button`은 `rotation-play`의 `▶/Ⅱ`와 `rotation-reset`의 `↻` 두 개뿐이다. `rotation-stop`과 보이는 텍스트 재생/정지 버튼은 없다. | 해소 |
| 8초가 아닌 20초 유한 한 바퀴 | `TURN_MS=20000`이 source/generated 네 파일에 있고, tangent를 실제 20.5초 실행한 뒤 최초 각도·정지로 돌아왔다. | 해소 |
| 상태 2/2/2/3·수학 fixture·정적 판단 의미 | 실제 상태 버튼과 전 9개 상태 스크린샷, `viz-math`, mathcheck에서 그대로다. | 보존 |
| 360px/desktop overflow 0 | 360px 가로 overflow와 컨트롤 겹침은 없었지만, desktop 고정 높이 640px에서 네 자산 모두 61px의 세로 overflow가 생겼다. | 미해소/새 결함 |

Round 7 생성물 자체는 저장소와 `/tmp`에 남아 있지 않아 byte diff를 재현할 수 없었다. 대조군은 `author-round7.md`·`critic-round7.md`에 기록된 구조·해시·동작과 최신 사용자 재결정이며, 현재 source/generated/브라우저를 직접 확인했다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- Round 7은 정적 matplotlib `.frame`과 별도 회전 scene, `재생`/`정지`, 8초 종료 뒤 정적 SVG 복귀 구조였다. Round 8 현재물은 초기부터 `#rotation-stage` 하나만 두고, `buildState()`에서 상태별 노드를 한 번 만들며 rAF에서는 `projectScene()`으로 좌표를 갱신한다.
- 네 HTML에서 SVG 1, image 0, `.frame` 0, controls 2, `rotation-stop` 0이다. `scene.innerHTML`, 8초 상수, 자동재생·무한 timer·랜덤 API·외부 네트워크 호출은 없다. 유일한 `http://` 문자열은 SVG namespace다.
- tangent 실제 재생 전후 node 639(`polygon 578/path 45/circle 1/text 15`), derivative 647, partial 650, Hessian 648이었다. 각 자산에서 태그·class·문면을 정렬한 노드 집합이 같고, SVG/viewBox/stage rect도 같았다. surface node의 painter 순서는 같은 node를 재배치할 뿐 교체하지 않는다.
- tangent stage는 desktop `770×520.265625`, 360px `334×225.671875`였고 재생 순간과 20초 종료 뒤에도 바뀌지 않았다. 네 자산 모두 desktop/360px에서 가로 scrollWidth는 clientWidth와 같았다.
- 격리 복제본에서 빌더를 두 번 실행했고 각 회차의 네 해시가 현재물과 byte-identical이었다. 현재 해시는 저자 보고의 `d8ab3ae5…`, `5e848e9c…`, `e15077d…`, `3838778f…`와 일치한다.

## 동일 장면·제어 상태머신 실제 검사

- tangent: reset 뒤 `-0.83775804`, `▶`, stopped. Play 뒤 `Ⅱ`, running, node 639/viewBox/stage 불변. pause 각도 `2.59600273`이 350ms 뒤에도 같았고 resume 뒤 `2.78770271`로 이어졌다.
- tangent를 실제 20.5초 실행한 뒤 `-0.83775804`, `▶`, stopped, “한 바퀴 회전이 끝나 원래 보기에서 정지했습니다.”가 됐다. SVG 1/image 0/frame 0/node 639는 그대로였다.
- tangent 회전 중 `확대` 전환은 회전을 취소하고 `zoom`, 최초 각도, stopped로 돌아갔다. 상태가 달라져 node 수는 535로 재구성됐지만 stage/viewBox는 같았다.
- derivative/partial/Hessian도 각각 실제 Play 전후 SVG 1/image 0/frame 0, stage/viewBox 불변, 노드 집합 동일을 확인했다. node 수는 647/650/648이었다. 세 자산은 source의 동일 `ROTATION_JS` 상태머신을 사용한다.
- `replaceChildren()`는 상태 구성의 `clearLayers()`에서만 호출되고 rAF `frame()`은 `projectScene()`만 호출한다. 재생·일시정지·재개·reset 동안 새 SVG·image·frame을 만들거나 교체하는 경로가 없다.

## 실제 스크린샷 공간감·핵심 강조 판정

- `tangent-plane-3d`: 전체 상태에서 굽은 surface wire와 파란 접평면, 접점 P, 높이 guide가 분리돼 보였다. 확대 상태에서는 국소 축과 접평면·곡면의 작은 차이가 가장자리와 mesh로 드러났고, 계산한 최대 차이 `0.087803…`은 본문 `0.0878`과 일치했다.
- `derivative-zero-minimum`: 같은 그릇 곡면과 바닥 contour 위에서 경사진 주황 접평면과 최저점의 파란 수평 접평면이 명확히 대비됐다. `기울기 ≠ 0`/`기울기 = 0`도 실제 화면에 있었다.
- `partial-slice-3d`: 두 상태 모두 수직 절단면, 같은 색의 굵은 단면곡선, 검정 접선, 점 P와 높이 guide가 함께 보였다. x/y 방향의 절단 차이가 화면에서 직접 판단됐다.
- `hessian-surfaces-states`: 그릇·뒤집힌 그릇·안장의 형태와 검정 x 단면·주황 y 단면, `λx/λy` 부호가 세 상태 모두 읽혔다. 안장에서는 두 단면의 반대 굽음이 특히 분명했다.
- 360px에서 네 자산은 clientWidth=scrollWidth=360, SVG `334×225.671875`, 740:500 비율 유지였다. controls와 제목 글자·상태 버튼·stage의 가시 내용은 겹치지 않았고 핵심 강조와 축 라벨도 잘리지 않았다.
- desktop iframe 조건에서는 장면 자체와 controls는 겹치지 않았지만, 문서 높이 701px가 선언된 640px를 넘겨 story/note가 화면 아래로 밀렸다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

스테이징 7개 절의 collapse는 0개이고 본문·flow는 이번 라운드 대상에서 바뀌지 않았다. 회전을 누르지 않아도 정적 장면만으로 §2 접평면·바닥 후보, §4 두 편미분 절단, §5 곡률 부호 비교에 도달한다. 다만 desktop 고정 iframe에서는 자산 note가 최초 화면 밖에 있어, “접기를 열지 않는 경로”와 별개로 시각자료 설명을 같은 화면에서 완결해 읽는 경로가 깨진다.

## 하류 인용 보존 확인

- §2 `[전체 뷰]`/`[확대]`, 접점 P, 파란 접평면, 최대 차이 `0.0878`, `[경사진 지점]`/`[최저점]`은 상태·화면·계산과 일치한다.
- §4 `[y 고정 — x로 자르기]`/`[x 고정 — y로 자르기]`, 점 `(1.5,1.0)`, 기울기 3/2는 상태 story와 화면 요소에 남아 있다.
- §5 볼록→오목→안장, x 단면 검정/y 단면 주황, 고유값 부호 `(+,+)/(-,-)/(+,-)`가 버튼·화면·`viz-math`에 남아 있다.
- 이번 라운드에서 본문 문장은 사라지지 않았고, §2→§4→§6의 미분·gradient·역전파 연결도 그대로다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓:** 새 거짓 없음. 핵심 수치·기울기·곡률 부호와 `0.0878`을 직접 계산/렌더로 확인했다.
2. **목록 판본 어긋남:** 재발 없음. 상태 수·순서·문면은 2/2/2/3이고 본문과 일치한다.
3. **인용 문자열이 화면에 없음:** 재발 없음. 상태 이름·점·기울기·부호는 실제 렌더에 있다.
4. **결론을 가르는 변수가 화면에 없음:** 재발 없음. 접평면·절단면·단면·접선·부호가 각 상태에 노출된다.
5. **고정 높이·좁은 폭 잘림:** **재발.** 360px은 맞지만 desktop 772×640에서 네 자산 모두 scrollHeight 701이며 story/note가 640px 밖으로 밀린다.
6. **같은 문자열/개념의 색 충돌:** 재발 없음. 네 자산에서 primary/orange/ink 역할은 일관된다.
7. **무출처 빈도·최상급 단정:** 새 발생 없음. 본문 산문은 변경되지 않았다.
8. **순서 없는 것에 순서 주장:** 새 발생 없음. 상태 순서는 비교 범주이고 회전은 각 상태에서 독립적이다.
9. **자산 간 상호작용:** 네 자산 6쌍을 상태·색·controls·공통 상태머신으로 대조했다. iframe별 자체완결이고 서로의 상태/rAF를 참조하지 않는다.
10. **“반영했다”가 실제로 반영됐는가:** 동일 장면·20초·controls·결정론 주장은 반영됐다. 그러나 “desktop overflow 0”은 가로만 측정한 보고여서 실제 세로 overflow와 불일치한다.

## 아쉬운 점

### [심각도: 중대] 네 자산 모두 desktop 고정 높이에서 설명 하단이 최초 화면 밖으로 밀림
- **위치**: `visualizations/index.json`의 네 자산 `sandbox.max_height_px=640` 및 네 생성 HTML의 전체 문서 높이
- **무엇이 아쉬운가**: 실제 Chrome 772×640에서 네 자산 모두 `scrollHeight=701`이다. `scene-story` 하단은 `640.84px`, `.note` 하단은 `670.22px`여서 내부 세로 scrollbar가 생기고 note는 최초 화면에 보이지 않는다. 저자 보고의 overflow 검사는 `clientWidth==scrollWidth`만 기록해 이 차이를 놓쳤다.
- **왜 문제인가**: note는 상태 간 비교 규칙과 색·강조의 의미를 자산 내부에서 닫는 설명이다. desktop 학습자는 그림과 이 설명을 한 화면에서 함께 읽지 못하고 별도의 iframe 내부 스크롤을 발견해야 하므로, 시각자료의 판단 경로가 끊긴다. 최신 사용자 결정의 desktop overflow 0도 직접 위반한다.

## 남은 관찰 (PASS 사유 아님)

- tangent의 곡면 fill은 매우 옅은 cream이고 wire는 접평면과 같은 primary blue다. 실제 전체/확대 스크린샷에서는 면 채움과 mesh 구조로 둘을 구분할 수 있었고 핵심 판단은 성립했으므로 별도 FAIL 사유로 올리지는 않았다.
- surface painter 정렬은 같은 polygon node를 depth 순으로 `appendChild`해 DOM 순서만 바꾼다. node 교체나 장면 swap은 아니며 실제 화면의 가림 순서를 유지한다.
- Chrome 로그의 warning은 확장 프로그램 URL에서만 나왔고 네 localhost 자산 URL의 warning/error는 0건이었다.

## 자가신고 4건에 대한 판단

1. **회전 중 DOM 동일성을 node 수뿐 아니라 source 경로로 확인:** 사실이다. 독립 검증도 네 자산에서 node 집합·SVG/viewBox/stage를 대조했고 rAF가 `projectScene()`만 호출함을 확인했다.
2. **perspective/painter 정렬·wire mesh·floor grid·축·tick·강조 overlay로 공간 기준 유지:** 사실이다. desktop 전 9개 상태와 360px 네 대표 상태의 스크린샷에서 공간감과 핵심 증거가 식별됐다.
3. **상태 변경 때만 노드를 재구성하고 최초 각도·정지로 복귀:** 사실이다. tangent 실제 회전 중 상태 전환과 나머지 상태 렌더에서 확인했다.
4. **시스템 Python의 sympy 부재, 프로젝트 venv의 mathcheck 4/4:** 사실이다. 시스템 Python은 `ModuleNotFoundError: sympy`, venv mathcheck는 4/4 PASS였다.

추가로 저자 본문의 **desktop overflow 0** 주장은 사실이 아니다. 가로 overflow는 0이지만 고정 높이 640px 대비 문서 701px로 세로 overflow가 네 자산 모두 발생한다.

## 결정론·수학·자체완결 검사

- source compile: PASS.
- `backend/.venv/bin/python tools/viz/mathcheck.py <4 assets>`: 4/4 PASS.
- 격리 복제본 빌드 2회: 네 해시가 서로 같고 현재물과 byte-identical.
- fixture/claim: 접점 높이 `0.5848708561971804`, 경사진 점 높이 `.982`, 편미분 `3`, Hessian `[2,-2]` 보존.
- 외부 script/link/fetch/XHR/WebSocket, random/date/interval/eval/atob, 자동재생·무한회전: 0건. SVG namespace 외 외부 URL 없음.

## 잘 된 점 (되돌리지 말 것)

- 정지와 재생을 하나의 `#rotation-stage` scene graph로 통일하고 SVG/image/frame/viewBox/높이 swap을 제거한 구조를 되돌리지 말 것.
- 재생 중 polygon/path/circle/text 노드 집합, 축·눈금·바닥 grid/contour·surface/wire mesh·상태별 강조 요소를 보존하고 좌표만 투영하는 계약을 되돌리지 말 것.
- 단일 `▶/Ⅱ` Play/Pause와 `↻` Reset, 정확히 두 controls를 되돌리지 말 것.
- 20초 유한 360°, 현재 각도 pause, 이어서 resume, reset/상태 변경/자연 종료의 최초 각도·정지 계약을 되돌리지 말 것.
- 자동재생·무한회전·랜덤·외부 네트워크·비결정 timer가 없는 자체완결 구조를 되돌리지 말 것.
- 2/2/2/3 상태와 각 상태의 story/alt/note, fixture/claims, 선택 상태만 구성하는 점진 공개를 되돌리지 말 것.
- tangent의 접평면/높이 기준, derivative의 경사·수평 접평면, partial의 절단면·단면·접선, Hessian의 두 곡률 단면과 부호를 실제 정지/회전 장면에 함께 남긴 것을 되돌리지 말 것.
- 360px의 가로 overflow 0, 740:500 비율, controls·제목·상태 버튼·stage 가시 내용의 무겹침을 되돌리지 말 것.
- 격리 byte-identical 재생성, mathcheck 4/4, strict-CSP 자체완결을 되돌리지 말 것.
