# 챕터 2 2.4 숨김·`rank-collapse-states` 동일 SVG 회전 제어 — 저자 보고 Round 6

## 결과

- staging 2.4에서 `precision-loss-states` visual 블록을 제거했습니다. 자산과 공유 `index.json`은 건드리지 않았으므로 숨김 후보로 남습니다.
- visual 해설에만 있던 핵심을 짧은 text 블록으로 옮겼습니다. 같은 `+1`에 대해 `3 + 1 → 4`는 저장되고 `$10^{16}+1 → 10^{16}$`은 사라지는 대비와, `$10^{16}$` 부근 float64 ULP가 2라 정확한 후보가 두 저장 눈금 사이에 놓인다는 원인을 접기 밖 주 흐름에 보존했습니다.
- `rank-collapse-states`는 빌드 시 48개 WebP를 내장하고 런타임에 `<img src>`를 교체하던 방식을 폐기했습니다. 하나의 SVG에 바닥면·격자·x/y/z축·원점·A/B·투영선·그림자·출력 S 노드를 한 번 만들고, 정지와 재생 모두 동일한 `projector(angle)`로 재투영합니다.
- 사용자 재결정이 일반 3D Plotly 권장보다 구체적이므로, 이 자산은 외부 번들 없는 동일 SVG 렌더러를 사용했습니다. rAF 중 DOM을 재생성하지 않고 기존 31개 SVG 자식 노드의 좌표·가시성만 갱신합니다.

## 보존한 학습 계약

- fixture: `A=(1,1,3)`, `B=(1,1,1.5)`.
- claims: `same_xy=1`, `depth_gap=1.5`, `projected_gap=0`.
- 상태 수·순서·문면: `3D 물체 → 그림자 → 겹침`.
- 점진 공개:
  - `3D 물체`: 같은 `(x,y)` 위에서 z만 다른 A/B와 수직 관계만 보입니다.
  - `그림자`: 두 투영선과 중심이 같은 두 테두리를 보이되 S·복원 불가 결론은 아직 숨깁니다.
  - `겹침`: A/B를 약화하고 주황 출력 `S=(1,1)`과 복원 불가 story를 공개합니다.
- 화면 readout `x=1, y=1 같음`, `Δz=1.5 다름`, `xy 투영 거리=0`, 상태별 story·한국어 aria-label을 유지했습니다.
- A=primary blue, B=ink, 결과 S=orange의 역할 색을 유지했습니다.

## 회전·제어 계약

- 초기 상태: 자동재생 없이 `START_AZIMUTH=-49°`의 정지 장면입니다. 최초 정지 장면도 회전 중과 같은 `projector()`의 결과입니다.
- 우상단 가시 버튼은 정확히 두 개입니다.
  - 단일 토글 `▶` / `Ⅱ`: `aria-label`·`title`도 각각 `3D 회전 재생` / `3D 회전 일시정지`로 동기화됩니다.
  - `↻`: `aria-label`·`title`은 `원래 보기로 돌아가기`입니다.
- 재생은 `requestAnimationFrame`의 timestamp 차를 누적해 20,000ms 동안 유한한 360° 한 바퀴만 돕니다. 프레임 제한·프레임 이미지 교체·자동재생·무한반복이 없습니다.
- 일시정지는 현재 SVG 투영 좌표와 누적 시간을 유지하고, 재생은 그 각도와 남은 시간에서 이어집니다.
- 원래 보기는 즉시 최초 각도·누적 시간 0·정지로 돌아갑니다.
- 상태 변경도 즉시 최초 각도·정지로 돌아간 뒤 선택 상태를 렌더합니다.
- 20초 완료 시 최초 각도로 정확히 복귀하고 `▶`, `aria-pressed=false`, rAF 미예약 상태로 끝납니다.
- `prefers-reduced-motion`은 CSS 전환만 제거합니다. 소스에 `matchMedia`나 reduced-motion 조기 종료가 없으므로 자동재생 0은 유지하면서 사용자가 명시적으로 누른 Play는 동일한 코드 경로로 동작합니다.

## 결정론·정적 검증

| 검증 | 결과 |
|---|---|
| `python3 -m py_compile .../src/rank-collapse-states.py` | PASS |
| 생성기 연속 2회 실행 후 `cmp -s` | PASS, 바이트 동일 |
| `backend/.venv/bin/python tools/viz/mathcheck.py .../rank-collapse-states.html` | PASS, `1/1 통과` |
| 최종 HTML SHA-256 | `5db0f623af8545dab14d861baebe0192ee7192a1a46cbfa4dff90a8dbec2500f` |
| 최종 HTML 크기 | `13,260 bytes` |
| staging JSON 파싱 | PASS |
| staging 2.4 `precision-loss-states` 참조 | `0` |
| staging 2.4 visible visual 수 | `0` |
| replacement text(`3 + 1` + `ULP=2` 의미) | `1` |

시스템 Python의 첫 `mathcheck`는 `sympy`가 설치되지 않아 ref 평가 단계에서 실패했습니다. 저장소 표준 검증 환경인 `backend/.venv`로 같은 파일을 다시 검사해 세 claim 모두 통과했습니다. 이는 수치 불일치가 아니라 검증 환경 의존성 차이입니다.

정적 금지 항목 검색 결과 `data:image`, `<img>`, `rotation-frames`, Kaleido/Plotly, `FRAME_COUNT`, `Math.random`, `Date.now`, `new Date`, `matchMedia`, `fetch`, `XMLHttpRequest`, `WebSocket`, 외부 `script src`·`link href`는 소스와 생성 HTML에서 모두 0건입니다. `http://www.w3.org/2000/svg`는 `createElementNS`의 SVG 네임스페이스 문자열이며 네트워크 요청이 아닙니다.

## 브라우저 검증

로컬 HTTP로 최종 자산을 열고 Chrome에서 직접 확인했습니다. 브라우저 작업 뒤 임시 서버와 탭을 종료했습니다.

### 760px desktop

- `innerWidth=760`, `htmlScrollWidth=760`, `bodyScrollWidth=760`: 가로 overflow 0.
- motion controls: `x=665`, `width=81`, `right=746`.
- stage: `x=14`, `width=732`, `right=746`, `height=445.203125`.
- body 높이 `642px`로 현재 index의 `max_height_px=660` 안입니다.
- 첫 화면에서 깊이 z축·원점·x/y 바닥축·격자·같은 화면 x에 수직으로 놓인 A/B가 보였고, 회전 없이 핵심 판단이 성립했습니다.

### 360px mobile

- `innerWidth=360`, `htmlScrollWidth=360`, `bodyScrollWidth=360`: 가로 overflow 0.
- motion controls: `x=270`, `width=81`, `right=351`; 제목 `right=263`, 두 사각형은 겹치지 않았습니다.
- stage: `x=9`, `width=342`, `right=351`, `height=208.421875`.
- body 높이 `463px`; 버튼·상태·readout·story가 모두 한 iframe 높이 안에 들어왔습니다.
- 가시 우상단 제어는 `▶`와 `↻` 두 개뿐이며, 각 한국어 aria-label/title을 접근성 트리에서 확인했습니다.

### 상호작용 시나리오

1. **Play**: 0.7초 뒤 `▶→Ⅱ`, `aria-pressed false→true`, x축 끝 좌표와 바닥 polygon 좌표가 변했습니다. SVG 자식 노드 수는 전후 모두 31, `<img>` 수는 0이었습니다.
2. **Pause**: 클릭 직후와 0.4초 뒤의 바닥 polygon 문자열이 바이트 단위로 같았습니다. 현재 각도가 보존됐습니다.
3. **Resume**: 0.65초 뒤 바닥 polygon이 일시정지 좌표에서 다시 변했고 status가 `일시정지한 각도에서 ... 이어갑니다`로 바뀌었습니다.
4. **Reset**: 최초 바닥 polygon과 x축 좌표로 정확히 복귀했고 `▶`, `aria-pressed=false`, SVG 노드 31개를 유지했습니다.
5. **State change during play**: 재생 중 `그림자`를 누르자 최초 바닥 polygon으로 복귀하고 정지했습니다. 투영선·두 그림자는 보이고 S는 숨은 상태였습니다.
6. **Collapse**: 투영선은 유지, 그림자 테두리는 숨김, S와 출력 라벨은 공개, A/B opacity는 `0.42`가 됐습니다.
7. **20초 종료**: 실제로 20.5초 기다린 뒤 최초 polygon과 x축 좌표로 정확히 복귀했습니다. `▶`, `aria-pressed=false`, 자동 종료 status, SVG 노드 31개, `<img>` 0을 확인했습니다.

페이지 자체의 console error/warn은 0건이었습니다. Chrome 확장 content script에서 발생한 `MaxListenersExceededWarning`·`ObjectMultiplex` 경고만 있었고 자산 URL에서 나온 로그는 없었습니다.

## 결함 10유형 자가 점검

1. **본문 주장과 그림**: 같은 `(x,y)`·다른 z·투영 거리 0이 실제 좌표와 math claims에 일치합니다.
2. **목록 정합**: 3상태 수·순서·문면, story·aria-label을 보존했습니다.
3. **화면 인용**: 상태 라벨과 세 readout이 실제 DOM·접근성 트리에 있습니다.
4. **결론 변수**: x/y/z축·원점·동일 축척 바닥 격자·A/B 높이·투영선·공통 출력이 필요한 상태에 보입니다.
5. **좁은 폭**: 360px overflow와 제목/제어 겹침을 실측했습니다.
6. **색 문법**: A/B/S 역할 색은 상태와 회전 중 변하지 않습니다.
7. **무출처 단정**: 세계에 대한 새 빈도·최상급 주장을 추가하지 않았습니다.
8. **순서 주장**: 입력 차이→투영→겹침의 인과가 본문 상태 순서와 같습니다.
9. **자산 상호작용**: 2.4는 flow 배치만 해제했고 공유 index·자산은 보존했습니다. rank 내부 상태 전환은 회전 중에도 선택 상태의 동일 노드를 재투영합니다.
10. **실제 반영**: 소스·재생성 HTML·브라우저 DOM·최종 해시를 각각 다시 읽어 확인했습니다.

## 자가신고와 범위

- 수정한 파일은 staging 2.4, rank 생성기, 생성 HTML, 이 보고서뿐입니다.
- canonical `concept.json`, `visualizations/index.json`, frontend 미러, `notes.md`, 다른 섹션·자산은 수정하지 않았습니다.
- 공유 worktree에서 다른 에이전트의 변경을 되돌리는 명령을 사용하지 않았습니다.
- 남은 관찰: 브라우저 도구에는 `prefers-reduced-motion` 강제 에뮬레이션 capability가 없어 reduced 환경의 별도 화면 캡처는 만들지 못했습니다. 대신 CSS media rule과 Play JS 경로를 직접 검사해 reduced 상태가 Play를 차단할 분기 0건임을 확인했고, 일반 환경에서 동일 Play 경로의 pause/resume/reset/완료를 전부 실측했습니다.
