# 챕터 3 reduced-motion 명시적 재생 교정 독립 검증 — Round 7

## 판정: PASS

Round 6 대비 실제 변경은 생성 소스와 네 HTML에서 reduced-motion 재생 차단 두 줄을 제거한 것뿐이다. 최신 사용자 결정인 “자동재생은 없고, 사용자가 명시적으로 재생하면 reduced-motion 환경에서도 8초 동안 유한 360° 회전”과 일치한다.

실제 Chromium 360px에서 네 자산 모두 초기 회전 polygon 0·회전 scene 숨김·재생 pressed=false였고, `재생`을 누른 뒤 선택 상태의 196/197개 polygon이 나타났다. tangent에서는 정지 직후 프레임 고정, 8.3초 뒤 기존 정적 SVG 복귀, 회전 중 상태 전환 취소까지 직접 확인했다. 독립 rAF 하네스에서는 `matchMedia().matches=true`인 환경으로 네 자산을 다시 실행해 같은 결과를 확인했다. 학습을 실제로 방해하는 새 결함은 발견하지 못했다.

## 이전 라운드 지적 해소·보호 확인

| Round 6 항목 | 직접 확인한 결과 | 판정 |
|---|---|---|
| reduced-motion에서 명시적 재생까지 차단 | 소스·네 HTML에서 `matchMedia`와 회전 생략 문면이 0건이다. `matches=true` 하네스에서도 재생 후 rAF 1건과 196/197 polygon이 생겼다. | 해소 |
| 자동재생 없음 | 실제 Chromium 네 자산의 초기 scene은 숨김, polygon 0, pressed=false였다. 독립 하네스의 초기 예약 rAF도 0건이다. | 보존 |
| 8초 유한 회전·즉시 정지·상태 전환 취소 | 실제 Chromium과 독립 하네스에서 모두 성립했다. 완료·정지·상태 전환 뒤 예약 rAF가 남지 않았다. | 보존 |
| 정적 화면·상태·수학·공간 표현 | Round 6의 `.steps`, 전 `.frame`, note, `viz-math`, `viz-math-js`가 2/2/2/3 상태에서 byte-identical이다. | 보존 |
| Round 6의 “reduced-motion이면 회전 생략” 보호 문구 | 최신 사용자 결정과 직접 충돌하므로 이번 라운드의 보호 대상이 아니다. 명시적 재생 복원이 최신 정본이다. | 의도적 대체 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 대조군은 Round 6 격리 재생성본 `/tmp/ssenbai-r6-verify.N2zHdl/...`이며 당시 보고 해시와 정확히 일치한다.
- 생성 소스 diff는 `var reduced=window.matchMedia...` 선언 한 줄과 재생 handler의 `if(reduced && reduced.matches)...return` 한 줄 삭제가 전부다.
- 네 HTML도 각각 같은 두 줄만 삭제됐다. 자산마다 Round 6보다 188자·242B 작아졌다.
- `.steps`, 모든 정적 `.frame`, `.note`, `#viz-math`, `#viz-math-js`는 Round 6과 byte-identical이다. 상태 수·순서·문면, 정적 SVG, 수학 claim, 초기 카메라, 동적 투영식에는 diff가 없다.
- 현재 해시는 저자 신고와 일치한다: tangent `7c36ab46...0c60`, derivative `c819f28b...8b4`, partial `a1ef51e3...1119`, Hessian `fed92afc...660`.
- `concept.json` source/frontend는 byte-identical이다. 이번 라운드에서 본문·flow·실습 셀·index·프론트 미러의 Round 6 상태는 바뀌지 않았다.

## 명시적 재생·유한 종료·상태 전환 실제 검사

- 실제 Chromium 360×800의 네 자산에서 초기 회전 scene은 숨김, polygon 0, `aria-pressed=false`, 정지 disabled였다. 페이지 진입만으로 예약·표시된 회전은 없었다.
- 네 자산에서 `재생` 클릭 120ms 뒤 scene이 노출되고 `aria-pressed=true`, 정지 활성, live status “현재 상태를 한 바퀴 회전하고 있습니다.”가 됐다. tangent/derivative/partial은 polygon 197개, Hessian은 196개였다.
- tangent에서 재생 100ms 뒤 정지를 눌렀다. 500ms를 더 기다린 뒤에도 회전 SVG `innerHTML`이 byte-identical했고, pressed=false, 정지 disabled, “사용자가 회전을 정지했습니다.”가 유지됐다.
- tangent를 다시 재생하고 8.3초 뒤 확인했다. 회전 scene은 hidden/display:none, 정적 `full` 프레임은 display:block, pressed=false, 정지 disabled, 자동 정지 live 문면이었다.
- tangent 회전 중 `[확대]`를 누르자 회전 scene이 즉시 숨고 `zoom` 정적 프레임 하나만 선택·노출됐다. 상태 전환 뒤 pressed=false, 정지 disabled였다.
- `matchMedia().matches=true`인 독립 DOM/rAF 하네스에서 네 HTML을 다시 실행했다. 자동 rAF 0 → 명시적 재생 rAF 1 → 정지 rAF 0/프레임 고정, 또는 8,000ms 완료 rAF 0/정적 복귀가 모두 성립했다. 현재 JS는 `matchMedia`를 읽지 않으므로 사용자 클릭 뒤 동작은 motion preference와 무관하다.

## 360px·desktop overflow와 console 검사

- 360×800 실제 Chromium에서 네 자산 모두 재생 중 `body.clientWidth == body.scrollWidth == 360`, `stage.clientWidth == stage.scrollWidth == 338`이었다.
- 1200×800 실제 Chromium에서 네 자산 모두 `body.clientWidth == body.scrollWidth == 1200`, `stage.clientWidth == stage.scrollWidth == 1170`이었다.
- desktop의 회전 controls는 네 자산 모두 `top=10px`, viewport 오른쪽에서 `14px`, display:flex이었다. 360px 실제 screenshot에서도 제목 오른쪽의 재생·정지와 상태 버튼, 곡면·축·접평면이 겹치거나 잘리지 않았다.
- 브라우저 로그 중 `127.0.0.1:8767` 자산 URL의 warning/error는 0건이다. Chrome 확장 프로그램 URL의 경고는 자산과 무관해 제외했다.
- 브라우저 도구에는 reduced-motion emulation 기능이 없어 실제 Chromium의 OS preference를 reduce로 바꾸지는 못했다. 대신 소스·생성물에서 preference 분기가 0건임을 확인하고, `matches=true` 독립 실행으로 동일 상태기계를 검증했다.

## 결정론·mathcheck·자체완결 검사

- 생성기 `py_compile`은 PASS했다.
- 격리 복제본에서 전체 생성기를 연속 두 번 실행했다. 2.25초와 2.13초였고, 두 번의 네 해시가 서로 같으며 현재 생성물과 각각 byte-identical이었다.
- `tools/viz/mathcheck.py`를 네 현재 HTML에 직접 실행해 각각 1/1, 합계 4/4 PASS를 확인했다.
- 외부 `script/link/fetch/XHR/WebSocket`, `Math.random`, `Date.now`, `new Date`, `setInterval`, `eval`, `atob`는 네 HTML 모두 0건이다.
- 현재 파일 크기는 tangent 358,333B, derivative 367,414B, partial 389,334B, Hessian 564,159B다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

본문·flow·collapse는 변경되지 않았고 스테이징 7개 절의 collapse는 0개다. 재생을 누르지 않아도 Round 6과 byte-identical인 정적 SVG와 본문만으로 §2의 접평면·국소 확대·손실 바닥, §4의 두 편미분 절단, §5의 곡률 부호 비교에 도달한다. reduced-motion의 명시적 재생은 선택적 공간 관찰을 복원할 뿐 주 흐름의 전제가 아니다.

## 하류 인용 보존 확인

- §2의 `[전체 뷰]`, `[확대]`, 파란 접평면, 경사진/수평 접평면은 상태 버튼·정적 프레임·note와 함께 그대로다.
- §4의 `[y 고정 — x로 자르기]`, `[x 고정 — y로 자르기]`, 기울기 3과 2는 정적 프레임·alt·동적 수식에 그대로다.
- §5의 볼록·오목·안장 순서와 x 단면=검정·y 단면=주황의 곡률 부호 비교는 그대로다.
- §2→§4→§6의 미분·gradient·역전파 연결 본문은 바뀌지 않았다. 이번 라운드에서 사라진 교육 문장이나 하류 인용 앵커는 없다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓:** 재발 없음. 교육 화면·수식은 byte-identical이고 이번 변경은 재생 진입 조건만 바꿨다.
2. **목록 판본 어긋남:** 재발 없음. 상태 수·순서·문면은 2/2/2/3으로 같다.
3. **인용 문자열이 화면에 없음:** 재발 없음. 본문이 부르는 상태 문면과 강조 요소가 정적/동적 화면에 남아 있다.
4. **결론을 가르는 변수가 화면에 없음:** 재발 없음. 접/절단 평면, 접선, 두 단면, 중심점이 보존됐다.
5. **고정 높이·좁은 폭 잘림:** 재발 없음. 360px과 1200px 실제 Chromium에서 body/stage overflow 0이다.
6. **같은 문자열/개념의 색 충돌:** 재발 없음. 정적·동적 색 역할에 diff가 없다.
7. **무출처 빈도·최상급 단정:** 새 발생 없음. 본문 산문은 변경되지 않았다.
8. **순서 없는 것에 순서 주장:** 새 발생 없음. 상태 비교 순서와 선택 상태 한 바퀴 계약은 그대로다.
9. **자산 간 상호작용:** 네 자산 6쌍을 상태·수식·색·독립 DOM/rAF로 대조했다. 실제 브라우저에서도 자산별 초기화가 서로의 상태를 이어받지 않았다.
10. **“반영했다”가 실제로 반영됐는가:** 반영됐다. 차단 분기는 source/generated에서 0건이고 reduced=true 독립 실행과 실제 Chromium 명시적 클릭이 모두 회전을 시작했다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- 실제 Chromium의 motion preference 자체를 reduce로 에뮬레이션하지 못했다. 다만 현재 JS에는 해당 preference를 읽는 경로가 전혀 없고 `matches=true` 독립 실행도 통과해 기능 차이가 생길 경로는 발견되지 않았다.
- Round 6에서 관찰한 회전 layer의 정적 화면 대비 낮은 주석 밀도, 재생 시 stage 높이 변화, 교육용 overlay의 가림 순서는 이번 diff에서 바뀌지 않았다. 정적 화면만으로 판단이 완결돼 학습 훼손으로 보지 않는다.

## 자가신고 9건에 대한 판단

1. **reduced-motion 재생 차단 분기 제거:** 사실이다. source/generated 네 파일에서 관련 코드와 생략 문면이 0건이다.
2. **자동재생 미도입:** 사실이다. 실제 Chromium 네 자산과 독립 하네스의 초기 회전 작업은 0건이다.
3. **명시적 재생 시 reduced-motion에서도 유한 회전:** 사실이다. preference를 읽는 경로가 없고 `matches=true` 독립 실행에서 8초 종료까지 성립했다.
4. **정지·완료·상태 전환 계약 보존:** 사실이다. 실제 Chromium과 독립 하네스에서 직접 확인했다.
5. **변경 범위 한정:** 사실이다. Round 6 대비 source/generated diff는 두 줄 삭제뿐이고 정적 콘텐츠 묶음은 byte-identical이다.
6. **기존 상태·수식·색·claim·카메라·정적 SVG 보존:** 사실이다. 2/2/2/3 전 상태의 정적 frame과 수학 선언이 byte-identical이다.
7. **localhost 360px overflow·console PASS:** 사실이다. 독립 Chromium의 네 자산에서 overflow 0, 자산 URL warning/error 0이다. OS reduced-motion emulation만 별도 한계로 남는다.
8. **py_compile·결정론·신고 해시:** 사실이다. 격리 연속 2회와 현재 산출물이 byte-identical이다.
9. **mathcheck·외부/비결정 API 0건:** 사실이다. mathcheck 4/4이며 열거한 위험 경로는 모두 0건이다.

## 잘 된 점 (되돌리지 말 것)

- 자동재생 없이 사용자의 명시적 `재생`만 reduced-motion 환경에서도 8초 유한 회전을 시작하게 한 최신 접근성 결정을 되돌리지 말 것.
- 정확히 한 바퀴 뒤 초기 정적 SVG로 복귀하고 rAF를 남기지 않는 계약을 되돌리지 말 것.
- 정지 즉시 현재 각도를 고정하고, 상태 변경 즉시 회전을 취소해 새 정적 상태만 보이는 계약을 되돌리지 말 것.
- Round 6의 2/2/2/3 정적 프레임·상태 문면·수학 claim·카메라·색·접/절단 평면·단면곡선을 byte-identical로 보존한 것을 되돌리지 말 것.
- 우상단 controls, 360px·desktop overflow 0, 자산 console warning/error 0 상태를 되돌리지 말 것.
- 외부 런타임·비결정 API·무한 timer 없는 결정론과 격리 byte-identical 재생성, mathcheck 4/4를 되돌리지 말 것.
