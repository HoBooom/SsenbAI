---
name: learner-web-frontend
description: "SsenbAI 프론트엔드 구현 표준. Next.js/TypeScript 프로젝트 구조, 개념+실습 통합 학습 페이지, [MVP] 블록 배치형 빈칸 채우기 캔버스(슬롯+하단 블록 팔레트, 클릭/드래그 배치, 슬롯 매칭 검증), static_output 표시(reveal_on_complete), 블록코딩 아키텍처 빌더(DAG), 관리/교수자 콘솔. WSS 셀 실행 스트리밍·코드 타이핑은 [향후 고도화]. Next.js·노트북 UI·블록 배치 캔버스·블록빌더·대시보드 구현 시 반드시 이 스킬을 사용. frontend-engineer 전용."
---

# Learner Web Frontend — Next.js 구현 표준

SsenbAI의 학습자 웹 + 관리/교수자 콘솔을 Next.js/TypeScript로 구현하는 표준. 모든 시각 스타일은 `paper-and-ink-design-system` 스킬을 따른다(이 스킬은 구조·동작 담당).

## 1. 프로젝트 구조

```
src/
├── app/                    # Next.js App Router
│   ├── (learner)/          # 학습자 웹: 코스·레슨·노트북·빌더·뉴스
│   │   ├── courses/ lessons/[id]/ notebooks/[id]/ builder/ news/
│   ├── (console)/          # 관리/교수자: 권한 분기 대시보드
│   │   ├── admin/llm-usage/ admin/cms/ instructor/classes/
│   └── (auth)/             # 로그인·구독
├── components/
│   ├── notebook/           # [MVP] 블록 배치 캔버스(슬롯+블록 팔레트)·슬롯 매칭·static_output 렌더
│   ├── builder/            # 블록 캔버스·노드·shape 검증 (아키텍처 빌더)
│   └── ui/                 # 디자인 시스템 컴포넌트 (paper-and-ink-design-system)
├── hooks/                  # use*.ts — API 호출. 응답 타입은 계약과 일치
├── lib/                    # api client, ws client, types(계약 미러)
└── types/                  # shared-types.md 미러
```

## 2. API 연동 정합성 (경계면 버그 예방 — 최우선)

`backend-engineer`·`ai-compiler-engineer`가 통지한 **실제 응답 shape**에 정확히 맞춘다.

- 훅의 `fetchJson<T>` 제네릭은 실제 응답을 보장하지 않는다. 계약(`_workspace/contracts/api-spec.md`)의 케이스(snake/camel)·래핑(`{items,total}`)을 확인하고, 래핑되면 훅에서 **unwrap**한다.
- 타입 정의(`types/`)는 계약을 미러링한다. 필드명 케이스가 API와 어긋나면 런타임에 `undefined`가 된다(컴파일은 통과) — 이것이 가장 흔한 버그.
- [MVP] 블록 검증은 **동기 응답**(슬롯 매칭 결과 + `static_output`)이다. [향후 고도화 — AI 컴파일러] LLM 시뮬레이션 셀은 즉시 응답(202 + `run_id`)과 WSS 최종 결과를 구분한다 — 즉시 응답에서 비동기 결과 필드(`metrics` 등)에 접근하지 않는다.

## 3. 통합 학습 페이지 (명세 §4, 기획 F1)

좌측 개념 / 우측 실습 2-pane.

- 좌: 마크다운/수식(KaTeX)/다이어그램 렌더. 관련 논문 바로가기. **[변경됨 2026-07-12] 전 트랙 개념 = 단일 `body` 본문 — Easy/Master 깊이 토글은 폐지**(이중학습 방지, 전략 v1.1). DepthToggle 컴포넌트 제거는 dev-ledger F-DEPTH-001, 그때까지 레거시 depth 레슨은 easy 우선 폴백 렌더.
- **math flow 렌더(2026-07-07 확정)**: 섹션에 `body.flow`가 있으면 **ConceptFlow가 렌더 정본** — [시각→설명] 교차 블록을 순서대로 렌더(text=MarkdownKatex / visual=iframe(VisualizationFrame — 자체완결 HTML 정본 경로) 또는 FrameViewer(동결 레거시 frames)+아래 해설 / formula=FormulaDisplay 중앙 display 패널 / code=CodeIllustration 재사용)하고, 레거시 필드(SummaryCard·body_md·media·code_illustration)는 그 섹션에서 렌더하지 않는다. flow가 없는 섹션은 기존 경로 폴백(기존 4챕터 회귀 0). **FrameViewer**: `type:"frames"` viz의 상태 버튼 유사 인터랙션 — default_state로 시작, 버튼 클릭 시 미리 렌더된 프레임(이미지 src) 즉시 교체(mount 시 전 상태 프리로드로 깜빡임 제거·임의 순서 점프), (from→to) 전환 클립이 있으면 `<video muted playsInline autoPlay>` 1회 재생 후 프레임 정지(`prefers-reduced-motion` 시 클립 생략), `aspect_ratio` 고정 박스(레이아웃 시프트 방지). **[개정 2026-07-27 — DESIGN v3 §1] 신규 2D viz는 `type:"interactive"` 자체완결 HTML이며 `VisualizationFrame`(sandbox iframe + srcDoc)이 렌더 정본이다 — 라우팅은 ConceptFlow의 기존 분기(`type==="frames" && assetBaseUrl` → FrameViewer, 그 외 → VisualizationFrame)로 이미 처리되므로 프론트엔드 변경 없음. FrameViewer는 기존 frames 자산 렌더용으로 유지하되 신규 frames 등록은 없다.** 3D Plotly viz(DESIGN v2 §5)도 같은 iframe 경로로 렌더하며 자체 rAF 자동 회전을 갖는다(FrameViewer 미사용). frames 에셋 해석은 `VizBundle.assetBaseUrl` 기준 상대 경로 — 현재는 mock/api 모드 공통 `/content/{track}/{slug}/visualizations`(sync 스크립트가 public/으로 복사; frames는 결정론 정적 에셋이라 데이터 소스 무관). [향후] 백엔드 `GET /lessons/{id}/visualizations/assets/{path}`(api-spec §2 — 확장자 content-type·traversal 가드) 구현 시 api 모드만 해당 엔드포인트로 전환(`vizAssetBaseUrl` 한 함수 수정).
- - **구조 편집 v4(2026-07-09)**: 편집 모드에서 flow 블록을 주피터식으로 관리 — 블록 사이 삽입선의 `+ 텍스트`/`+ 시각자료`(이 목차에 묶인 자료(viz `bound_section` == 현재 section id) 중 미배치분만 썸네일 picker로 선택 배치 — 목차별로 정리된 자료만 노출), 블록 우상단 `↑ ↓` 상하 이동, `✕ 삭제`(텍스트)·`🙈 숨김`(시각자료), **`+ 접기`로 접기 영역 추가 + `⤵ ⤴`로 접기 안팎 이동**(2026-07-28 — 접기 안에서도 같은 삽입선으로 텍스트·시각자료·코드를 넣는다, 접기 중첩 금지). **시각자료 숨김은 삭제가 아님** — viz 에셋은 index.json에 상시 보존되므로 picker에 다시 나타나 재배치 가능하고, 세션 내에서는 hiddenViz 풀이 작성한 body_md까지 보존해 재배치 시 복원. 안정 키(k)라 이동/추가/삭제가 registry(flow.{k}.field) 편집과 어긋나지 않는다 — **접기 자식도 자기 키를 가지므로 중첩 안팎으로 옮겨도 편집 중인 값이 따라간다**. 초안 트리 연산(삽입·이동·중첩 안팎·저장 조립)은 `edit/flowDraft.ts` 순수 함수로 분리해 검증 가능하게 둔다. 저장 시 빈 텍스트 블록·**내용 없는 접기 영역**을 드롭하고 `default_open=false`는 키를 생략하며(스키마 기본값) 제목 없는 접기는 저장 전에 막는다, visual.body_md는 게이트(비어있지 않음) 위해 신규 배치 시 viz 제목으로 시드. 시각자료 블록의 **caption(시각자료 하단 파란 설명)**도 body_md와 함께 그 자리 편집 가능(EditableMarkdown, 경로 flow.{k}.caption).
- - **코드 셀 숨김/재배치(2026-07-16)**: 코드 셀(type: "code")도 시각자료와 동일한 숨김 모델 — 블록 컨트롤 `🙈 숨김`으로 세션 내 hiddenCode 풀에 보관(편집 중 explanation_md까지 registry에서 수집·보존), 삽입선 `+ 코드` 픽커(코드 앞 3줄 미리보기 + framework 칩)에서 선택해 재배치 시 복원. 코드 셀은 외부 id가 없어 보관 시의 안정 키(k)로 식별. **신규 코드 셀 작성은 미지원**(코드 본문 잠금 정책 유지 — 사용자 확정). 저장/취소 시 풀 초기화.
- - **frames 상태 내부 step 버튼(2026-07-16, viz.v1 additive)**: `states[].steps`([{id,label,frame,alt?}]) 존재 시 FrameViewer 컨트롤이 2줄 — 윗줄 = 각 상태 열 위의 step 버튼(클릭 = 상태 전환+해당 스텝 표시), 아랫줄 = 상태 버튼. steps 없는 viz는 종전 단일 세그먼트 컨트롤 그대로. 상태 버튼 = 굵은 축(CPU/GPU), steps = 세밀 진행(CPU step 20→21→22 = 한 스텝에 픽셀 1칸, GPU 발사 전→발사 — cpu-vs-gpu-painting). `frame`은 steps[0].frame 폴백, 전 스텝 프레임 mount 프리로드.
- **접기 영역 렌더(collapse, 2026-07-28)**: flow `collapse` 블록은 네이티브 `<details>`/`<summary>` + Paper & Ink 스킨으로 렌더한다(`ConceptFlow`의 `CollapseView`). 커스텀 버튼+state를 쓰지 않는 이유 — disclosure 시맨틱·키보드 조작이 공짜이고 Chromium은 접힌 내용도 브라우저 찾기(Ctrl+F)로 자동 펼친다. 자식 블록은 **항상 마운트**되므로 접었다 펴도 내부 시각자료의 상태 선택이 남는다. 기본 상태는 `default_open`(생략=접힘). 편집 모드에서는 접기를 **항상 펼친 패널**로 렌더하고(접힌 내용은 편집할 수 없다) 제목은 평문 입력(`EditablePlainText` — 버튼 안에 문단을 넣을 수 없어 EditableMarkdown을 쓰지 않는다), 학습자 초기 상태는 [기본 접힘/기본 펼침] 칩으로 따로 정한다.
- **보기 모드 세그먼트(2026-07-28)**: 개념+실습이 함께 있는 절의 스티키 바에 [개념만 보기 | 코드만 보기 | 같이보기]. 한쪽만 보기는 **언마운트가 아니라 CSS 숨김**(`ResizableSplit`의 `hide` prop) — 실습의 블록 배치·검증 결과·구현 탭 선택이 지역 상태라 언마운트하면 풀던 문제가 초기화된다. 선택은 localStorage(`ssenbai:section-view-mode`)에 기억하되 SSR은 항상 같이보기로 렌더한 뒤 마운트 후 복원(하이드레이션 안전 — 분할 비율 복원과 같은 방식). 편집 중에는 토글을 숨기고 같이보기로 고정(개념·실습을 함께 저장하므로 반대쪽 편집 필드가 언마운트되면 안 된다). 2단이 아닐 때 관련 개념 드로어는 본문 우측 패딩으로 자리를 비운다.
- **가독성 리듬 렌더(2026-07-09, math-track §2b)**: flow text 블록 안의 `>` 콜아웃은 `.concept-prose blockquote` 강조 카드(accent-surface 배경·라운드·파란 좌측 보더 — 도입 훅·한 줄 정리용), `###`는 `.concept-prose h3` 구간 소제목(19px/700·상단 여백 확대 = 쉬는 구간). `strong`(볼드)은 색을 강제하지 않는다(2026-07-09 사용자 결정 — 붉은 강조는 명시적 `data-color="emphasis"` 스팬만). 코드 박스(CodeIllustration)의 "코드로 보기 · NumPy" 헤더 라벨은 제거됨.
- **코드 미니 사전(2026-07-09)**: 읽기 전용 코드(PyCode — CodeIllustration·StudyView)에서 사전 등록 토큰(NumPy/PyTorch/TF 함수·메소드·속성·kwarg)을 클릭하면 설명 팝오버(DictPopover — 이름·라이브러리/종류·요약·signature·파라미터·반환·예시·주의·공식문서 링크). 데이터·조회는 `lib/code-dictionary/`(로컬 해시맵, 외부 API 없음 — aliasMap과 apiDictionary 분리, import alias 파싱+관용 기본값, dotted-path 최장 접두 매치, 괄호 스택 kwarg 판정). 평소엔 평범한 코드·hover 시에만 밑줄 힌트(.tok-dict), 사전에 없는 토큰·주석/문자열 내부는 클릭 불가, Esc/바깥클릭/닫기버튼/스크롤로 닫힘, 페이지당 1개. 실습 캔버스(CodeSkeleton)는 슬롯 클릭 충돌로 미적용(후속 후보). 챕터별 맥락 해설 없음 — 전역 사전. **관리자 편집(2026-07-09)**: content.edit 권한이면 팝오버 우상단 편집/저장 — `PUT /code-dictionary/{key}`(0009 오버라이드 테이블, git dual-write `_workspace/content/code-dictionary-overrides.json`, 시드 업서트 무손실), `GET /code-dictionary` 오버라이드를 `lib/code-dictionary/store`(useSyncExternalStore)가 정적 사전 위에 병합. 정체성 필드(key/kind/library)는 편집 불가, 필드를 비우면 정적 값 복원. 팝오버는 스크롤 시 닫히지 않고 토큰 추적(닫기 = ×·Esc·토글).
- **사전 고도화(2026-08-04)**: ① **라이브러리 목적** — `kind:"library"` 엔트리에 `purpose`(왜 불러오나)·`typicalUses`·`importForms`. import 문 전체가 클릭 대상(모듈 경로·`as` 별칭·from-import 이름 — `resolveImportPath`가 alias 정규화 없이 경로 그대로 조회, 미등록이면 상위 경로로 폴백). `lex()`는 2차 패스로 그 코드에서 실제 쓰인 API를 모아 `usage{alias, used[]}`로 라이브러리/모듈 팝오버에 붙인다(정적 사전 아님 — 코드마다 다름). ② **파이썬 문법 키워드**(entries/python-keywords.ts, `kind:"keyword"`) — DEFAULT_BARE 경유로 KEYWORDS 분기에서 조회. ③ 키워드·빌트인은 클릭 가능해져도 구문 색 유지(`.tok-dict.tok-keyword`/`.tok-builtin`을 hover 규칙보다 앞에 둔다 — 같은 특이도에서 뒤가 이김). ④ 편집 가능 필드에 purpose/typicalUses 추가(라이브러리·모듈 kind일 때만 폼 노출, 백엔드 `_DICT_ENTRY_FIELDS` 동기). ⑤ **커버리지**: 콘텐츠 코드 셀 전수 감사(scripts 없이 lex 로직 복제 스크립트)로 미등록 토큰을 뽑아 저작한다 — matplotlib(Axes/Figure 수신자 루트)·scikit-learn(Estimator 수신자 루트, 학습 결과 속성은 이름 끝 `_`)·문법 키워드·예외 클래스·표준 모듈까지 포함. 새 라이브러리를 넣을 때는 (a) types의 DictLibrary, (b) aliases의 DEFAULT_PREFIX/BARE, (c) index의 ALL_ENTRIES와 RECEIVER_ROOTS 네 곳을 함께 갱신해야 한다. 수신자 루트 키(Axes.set 등)는 API 맵이 아니라 METHOD_INDEX에 들어가므로 kwarg 조회는 `entryByKey`가 양쪽을 본다.
- 수학 레거시 섹션(flow 부재)의 정리 카드(SummaryCard — `narrative` 존재 시 서사형)·읽기 전용 예시 코드(CodeIllustration + `static_output`)는 content-schema §3.1 렌더 규칙 유지(재저작 시 flow로 이관).
- 우: 블록 배치형 실습(아래 §4). 진행률·북마크 상태는 `user_cell_state` API와 동기화.
- **개념 전용 레슨(수학 트랙 기본)**: `GET /lessons/{id}/notebook` 404(`NOTEBOOK_NOT_FOUND`)가 정상 케이스 — 개념 단독 레이아웃으로 렌더한다. 섹션 상세 페이지 `/lessons/{lessonId}/s/{no}`에서 섹션 단위 학습을 제공하고, 섹션 진도는 `PUT /me/progress` 섹션 갱신(`{lesson_id, section_id, state}` — `studying`은 `completed`를 강등하지 않는 업그레이드 전용)으로 저장하며 전 섹션 completed 시 레슨 완료 처리된다(api-spec §4).
- **연습 난이도 = 시스템 순차 졸업**(easy → medium → hard, 단일 학습 경로). 유저가 임의로 고르는 토글이 아니라 시스템이 졸업시킨다. easy는 가볍게 통과하도록 설계해 초반 이탈을 줄인다. (좌측 개념은 2026-07-12부터 단일 본문 — Easy/Master 토글은 폐지, DepthToggle 제거는 dev-ledger F-DEPTH-001.)
- **커리큘럼 접근 = 자유 접근 [2026-07-06 확정]**: 발행(published)된 레슨은 순서와 무관하게 누구나 접근 가능하다. `prerequisites`는 "권장 선행" 참고 정보로만 렌더하고, 잠금 배지·클릭 차단·접근 게이트 UI를 만들지 않는다. 접근 자유는 위 난이도 순차 졸업과 별개 축 — 졸업 잠금(GraduationBar)은 유지한다.
- **인라인 콘텐츠 편집(F-CONTENT-001, 2026-07-07)**: 검수 권한(instructor+)·api 모드·draft/in_review에서 SectionView 헤더에 편집/저장 — 자체 경량 WYSIWYG(`lib/inline-md.ts` 왕복 모델: 볼드·문단·하드브레이크·원자 토큰(수식/코드스팬)·제한 스타일 스팬, 구조 포함 필드는 MD 소스 폴백, 불변식 serialize(parse(x))≡x + 공백 자가치유). 저장 = `PUT /lessons/{id}/concept`(낙관적 잠금, git dual-write). 서식은 **제한 스타일 스팬만**(content-schema §3.2 — data-color/size/align 토큰 enum, 렌더는 `remark-style-spans` 표적 변환·전면 rehype-raw 금지). 외부 에디터 라이브러리·execCommand 스타일 명령(foreColor 등) 도입 금지.

## 4. 블록 배치형 빈칸 채우기 캔버스 (명세 §4.1) [변경됨]

[MVP] 실습은 **블록 배치형 빈칸 채우기(Parsons)**다. 셀 코드에 빈칸(슬롯)을 두고, 셀 하단의 코드 **블록 팔레트**에서 블록을 **클릭/드래그로 슬롯에 배치**한다('객관식/보기 중 택1'이 아니라 블록을 올바른 위치·순서로 배치하는 방식 — 이 표현을 쓰지 말 것).

- **캔버스**: 셀 코드 골격(빈칸 표시) + 하단 블록 팔레트. CodeMirror는 읽기 전용 코드 렌더에만 쓰고, 슬롯/블록은 별도 인터랙션 레이어로 구현. 셀 변형 데이터: `full_solution, slots, block_split.blocks, distractors(medium만), static_output, outputs?(typed output §4.5), reveal_on_complete, hints`.
- **블록 팔레트**: `block_split.blocks`(정답 블록) + medium이면 `distractors`(오답 블록)를 섞어 제시. easy/hard는 정답 블록만. easy는 `hints`(빈칸별 주석)를 표시, medium은 축소, hard는 없음. **[3차 개정 2026-07-12]** 셀은 `implementations[]` 기반 — 구현 1개=단일 렌더, 2개=탭 병기 렌더(자동 분기). 셀 변형 데이터에 `outputs?`(typed output)가 추가된다 — 스키마 §4.5 확정(2026-07-29), 렌더 규칙은 아래 "출력 표시" 항목. (`is_illustrative`는 P-Gate 유예.)
- **검증**: `POST`로 배치 결과(슬롯→블록 매핑)를 보내 **슬롯 매칭(결정론)** 결과를 동기로 받는다. 실행이 아니다. 틀린 슬롯을 시각적으로 표시.
- **출력 표시(typed output — content-schema §4.5 / `contracts/notebook-cell-outputs.md` 정본, 갱신 2026-07-29)**: 노출 타이밍은 `reveal_on_complete`: easy=`false`(항상 표시), medium/hard=`true`(정답 블록 구성 완료 시 공개).
  - **하위호환 seam은 함수 하나다** — `resolveOutputs(variant, intentionalError): CellOutputItem[]`. `variant.outputs`가 비어있지 않으면 그대로, 아니면 `static_output`이 비었으면 `[]`, 아니면 `[{type: classifyOutput(...), text: static_output}]`. 모든 렌더 경로(문제 풀기·코드 학습·개념 예시 코드)가 이 함수를 통과한다.
  - **타입별로 실제 다르게 그린다**(주피터처럼): `stream`은 `<pre>` · `table`은 **진짜 `<table>`**(헤어라인 구분선, 숫자 열 우측 정렬, `index` 있으면 좌측 인덱스 열, `dtypes`/`caption`은 표 아래 회색 줄, 가로 스크롤은 **표 자신의 `overflow-x:auto` 안에서** — 본문이 가로로 밀리면 안 된다) · `image`는 `<img>`(`width`/`height` 속성으로 박스 예약해 CLS 0, `loading="lazy"`, 흰 매트 + 헤어라인 프레임 — 다크 테마에서 **반전하지 않는다**) · `error`는 정적 트레이스백을 가독성 있게.
  - **이미지 경로**: `src`는 레슨 `outputs/` 기준 상대 경로다. base는 문서 필드가 아니라 `lessonId`에서 파생한다 — `outputsBase("ml.problem-design") === "/content/ml/problem-design/outputs"`.
  - **공개 전에는 `<img>`를 DOM에 내보내지 않는다**(reveal 게이트 — 기밀 경계가 아니라 렌더 게이트).
  - `OutputType`은 `stream|table|image|error`다. **`chart`는 폐기**(저작 불가 타입이었고 placeholder 문장에 잘못된 라벨만 붙였다). `classifyOutput`(레거시 문자열 경로 전용)의 반환은 `stream|error`로 좁히고, `error` 판정은 `intentional_error` 또는 `Traceback (most recent call last)` 또는 `^\s*\w+(Error|Exception|Warning): ` 행 매칭으로만 한다 — 구 `"error"` 부분문자열 매칭은 정상 출력 38변형을 붉은 에러 프레임으로 오탐 렌더시켰다(셋째 절에 정당하게 걸리는 9변형은 정탐이라 `error`로 남는다).
- 셀 상태: 대기/배치중/정답/오답.

> **[향후 고도화 — AI 컴파일러]** LLM 시뮬레이션 셀이 도입되면: 코드 직접 **타이핑 모드**(`full_solution`+`slots`로 무비용 졸업 확장) + `POST /notebooks/{id}/cells/{cid}/execute` → `run_id` → `WSS /ws/exec/{run_id}` 점진 스트리밍 렌더(에폭 로그 append, loss 곡선) + `meta.cache_hit`·`meta.llm_cost_usd`·"학습용 시뮬레이션" 표식(명세 §3.8, §4.3). MVP는 블록 배치 모드만 제공한다.

## 5. 블록코딩 아키텍처 빌더 (명세 §5)

- 레이어 블록(Conv/Pool/Norm/Activation/FC/Attention) 드래그·연결. 내부 표현 = 계산 그래프(DAG): 노드(레이어+하이퍼파라미터), 엣지(텐서 흐름).
- **실시간 유효성 검사**: 차원 적합성·누락 연결·shape 전파를 즉시 표시. shape 전파는 `ai-compiler-engine`의 결정론 공식과 **동일 로직**을 공유한다(중복 구현 금지 — 공용 모듈/계약으로). 불일치 노드를 시각적으로 강조.
- **양방향 변환**: 블록 그래프 ↔ PyTorch 코드(생성/역파싱).
- `POST /architectures/predict`로 예상 정확도·param·FLOPs·추론지연을 받아 "내 모델 vs 기준 모델" 비교 표시. 변경 시 예측 즉시 갱신.

## 6. 관리/교수자 콘솔 (명세 §9)

권한 분기 대시보드(React/Next). 모듈:
- **학습 분석 + 리텐션**(★ MVP): 단원 통과율·이탈 지점 + **리텐션 두 지표 분리**(D1/D7 달력 재방문 · 난이도 진행 깊이). 순차 졸업(easy→medium→hard) 진행 코호트.
- **콘텐츠 CMS**: 코스/레슨/셀 작성·버전관리, 블록 배치형 셀 저작(`full_solution`/`block_split`/`distractors`(medium)/`static_output`), 2축 난이도 변형.
- **교수자**: 반 개설·학생 초대·과제 배정·자동채점+수동검토·진도 대시보드.
- **[향후 고도화 — AI 컴파일러] LLM 비용 모니터링**: 실행당 원가·캐시 적중률·모델 티어별·코스별 비용(`/admin/llm-usage`). MVP는 런타임 LLM 0이므로 축소(향후 게이트 착수 시 활성화).

권한 분기는 역할(learner/instructor/org_admin/super_admin)에 따라 라우트·메뉴를 가드한다.

## 7. 라우팅·상태 정합성

- 모든 `href`/`router.push()`/`redirect()`가 실제 존재하는 App Router 경로를 가리키도록 파일 구조와 교차 확인한다. route group `(group)`은 URL에서 제거됨에 유의.
- 모든 데이터 화면에 로딩·에러·빈 상태를 둔다. [MVP] 블록 검증 대기·오답 배치를 명시적으로 처리. [향후 고도화] 셀 실행 대기·실패·골든미스 처리.

## 출력

모듈 완성 시 새 라우트·소비 응답 shape을 `qa-integration`에 통지한다. 응답 shape이 렌더에 부적합하면 추측으로 굳히지 말고 해당 엔지니어에게 팀 메시지로 조정 요청한다.
