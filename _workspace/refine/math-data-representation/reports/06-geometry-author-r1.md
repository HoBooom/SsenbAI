# §1.6 `embedding-analogy` 기하 시각자료 개선 — Author R1

## 판정

**저자 자기 점검: 검증 요청 가능**

사용자 목표인 “`king` 벡터에서 `man` 벡터를 빼고 `woman` 벡터를 더하면 왜 `queen`을 가리키는가”를 동일 좌표계의 네 단계 기하 구성으로 바꾸었습니다.

## 변경 범위

- 수정: `visualizations/src/embedding-analogy.py`
- 재생성: `visualizations/embedding-analogy.html`
- 좁은 본문 수정: `sections/06-ai-link-embeddings.json`의 `embedding-analogy` 해설 한 블록
- 미수정: `concept.json`, `visualizations/index.json`, frontend, 다른 절, 코드 블록, `static_output`

## 설계-우선 기록

1. **난점**: 종전 자료는 `man→woman`과 `king→queen`을 “비슷한 의미 방향”으로만 보여 주어, `king-man+woman`의 뺄셈·덧셈이 좌표에서 어떤 이동인지 읽기 어려웠습니다.
2. **표현**: 축·눈금·산점·벡터가 핵심이므로 matplotlib→`mplsvg` 경로 C를 유지했습니다. 모든 상태에서 동일 원점·축척·격자·viewBox를 사용했습니다.
3. **스토리보드**:
   - **[① king 위치벡터]** 원점에서 `king=(0.99,0.02)`까지 위치벡터를 확립합니다.
   - **[② −man 이동]** `-man=(-0.02,-0.03)`을 `king` 끝점으로 평행이동하여 중간점 `king-man=(0.97,-0.01)`에 도착합니다.
   - **[③ +woman 이동]** 중간점에서 `woman=(0.01,0.98)`만큼 이동하여 결과 `(0.98,0.97)`에 도착합니다.
   - **[④ queen 확인]** `man→woman`과 `king→result`가 같은 변위임을 평행사변형으로 보이고, `result`와 `queen`의 오차 `0.022`를 공개합니다.
4. **관찰 뒤 판단**: 학습자는 벡터의 합·차를 “점끼리 억지로 연산하는 것”이 아니라, 위치벡터의 성분 계산과 끝점에 붙이는 평행이동으로 동시에 읽을 수 있습니다. 또한 `woman-man` 관계를 `king`에 옮긴 결과가 `queen`의 최근접 위치를 가리킨다는 것을 판단할 수 있습니다.

## 보호 항목

- fixture 유지:
  - `king=(0.99,0.02)`
  - `man=(0.02,0.03)`
  - `woman=(0.01,0.98)`
  - `queen=(0.97,0.95)`
  - `apple=(0.10,0.55)`
- 결과 유지: `(0.98,0.97)`
- queen 거리 유지: 실제값 `0.0223606798…`, 화면·본문·코드 표시는 `0.022`
- 절 `id`, `title`, citations, 코드, `static_output`, 하류 연결 문면 유지
- `apple`은 fixture와 코드에서 유지했습니다. 이번 기하 자료에서는 연산의 네 점과 결과에 집중하기 위해 화면에 미리 노출하지 않았습니다.

## 검증 증거

### 생성·수학

- `backend/.venv/bin/python tools/viz/mathcheck.py .../embedding-analogy.html`
  - **1/1 PASS**
- Python assert:
  - `king-man=(0.97,-0.01)`
  - `king-man+woman=(0.98,0.97)`
  - `distance(result,queen)=0.022360679775…`
  - `woman-man == result-king`
- 재생성 SHA-256:
  - 2회 연속 `20fd7ca4fc9cd81fce933fa9fccd871ac030e5484ffa8dbd5d129a1ba613896b`
- 네 SVG의 `viewBox`:
  - 모두 `0 0 316.306902 310.597937`

### 상태·접근성·보안

- 버튼/본문 라벨 exact:
  - `① king 위치벡터`
  - `② −man 이동`
  - `③ +woman 이동`
  - `④ queen 확인`
- `lang="ko"`, 상태별 `<svg role="img" aria-label>`, 버튼 `aria-pressed` 확인
- 다음 상태의 `queen`과 오차는 ④ 상태 전까지 DOM 렌더에서 숨김
- `Math.random`, `Date.now`, `new Date`, 외부 `http(s)` 참조 0건
- `viz-math`와 `viz-math-js` 존재

### 실제 렌더

- 독립 HTML을 브라우저에서 네 상태 전부 클릭해 확인했습니다.
- 매우 좁은 내부 폭 288px에서도 가로 overflow 0, 라벨 잘림·겹침을 수정 후 재검증했습니다.
- 약 360px 내부 폭: 네 상태 모두 동일 SVG `292×286.7`, 상태 전환 레이아웃 점프 0
- 태블릿 내부 폭 672px: 네 상태 모두 동일 SVG `606.4×595.5`, 가로 overflow 0
- 데스크톱 내부 폭 1017px: 네 상태 모두 동일 SVG `952×934.8`, 가로 overflow 0
- 로컬 자료 URL에 귀속된 console error/warning 0건
- Chrome 확장 자체 경고는 페이지 검증 결과에서 제외했습니다.

## 결함 10유형 자가신고

1. 본문-그림 수치/관계 거짓: 발견 없음
2. 목록·상태 판본 어긋남: 발견 없음
3. 본문 인용 문자열 화면 부재: 발견 없음
4. 결론 변수 미노출: 최종 상태에 result·queen·오차 모두 노출
5. 좁은 폭 잘림: 발견 없음
6. 색 의미 충돌: 발견 없음
7. 무출처 빈도·최상급 단정: 추가 없음
8. 근거 없는 순서 주장: 추가 없음
9. 자산 간 상호작용: 이번 변경은 단일 자산·단일 visual 해설에 한정
10. 실제 반영 여부: 소스·생성 HTML·브라우저 렌더에서 각각 확인

## 남은 비차단 관찰

- 보호된 fixture에서 `man=(0.02,0.03)`이므로 `−man` 이동은 전체 축에 비해 의도적으로 짧습니다. 확대해 과장하지 않고, 굵은 accent 화살표·상단 좌표·`−man` 라벨을 함께 사용해 실제 크기를 보존하면서 판독성을 확보했습니다.
- 제품 통합 화면의 iframe 높이·본문 병합·재시드는 리더 단계에서 확인합니다.
