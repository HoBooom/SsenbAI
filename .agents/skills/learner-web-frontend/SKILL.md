---
name: learner-web-frontend
description: "SsenbAI 프론트엔드 구현 표준. Next.js/TypeScript 프로젝트 구조, 개념+실습 통합 학습 페이지, [MVP] 블록 배치형 빈칸 채우기 캔버스(슬롯+하단 블록 팔레트, 클릭/드래그 배치, 슬롯 매칭 검증), static_output 표시(reveal_on_complete), 블록코딩 아키텍처 빌더(DAG), 관리/교수자 콘솔. WSS 셀 실행 스트리밍·코드 타이핑은 [향후 고도화]. Next.js·노트북 UI·블록 배치 캔버스·블록빌더·대시보드 구현 시 반드시 이 스킬을 사용. frontend-engineer 전용."
---

# Learner Web Frontend — Next.js 구현 표준

SsenbAI의 학습자 웹 + 관리/교수자 콘솔을 Next.js/TypeScript로 구현하는 표준. 모든 시각 스타일은 `apple-design-system` 스킬을 따른다(이 스킬은 구조·동작 담당).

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
│   └── ui/                 # 디자인 시스템 컴포넌트 (apple-design-system)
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

- 좌: 마크다운/수식(KaTeX)/다이어그램 렌더. 관련 논문 바로가기. **[변경됨 2026-07-12] 전 트랙 개념 = 단일 `body` 본문 — Easy/Master 깊이 토글은 폐지**(이중학습 방지, 전략 v1.1). **[완료 2026-07-13, F-DEPTH-001]** DepthToggle 렌더·상태는 SectionView·ConceptPane에서 제거됨 — 단일 `body` 렌더가 표준이고 레거시 depth 레슨은 easy 본문 폴백 렌더, `DepthToggle.tsx` 파일은 미사용 보존(재도입 금지).
- **math flow 렌더(2026-07-07 확정)**: 섹션에 `body.flow`가 있으면 **ConceptFlow가 렌더 정본** — [시각→설명] 교차 블록을 순서대로 렌더(text=MarkdownKatex / visual=FrameViewer(frames) 또는 iframe(레거시 html)+아래 해설 / formula=FormulaDisplay 중앙 display 패널 / code=CodeIllustration 재사용)하고, 레거시 필드(SummaryCard·body_md·media·code_illustration)는 그 섹션에서 렌더하지 않는다. flow가 없는 섹션은 기존 경로 폴백(기존 4챕터 회귀 0). **FrameViewer**: `type:"frames"` viz의 상태 버튼 유사 인터랙션 — default_state로 시작, 버튼 클릭 시 미리 렌더된 프레임(이미지 src) 즉시 교체(mount 시 전 상태 프리로드로 깜빡임 제거·임의 순서 점프), (from→to) 전환 클립이 있으면 `<video muted playsInline autoPlay>` 1회 재생 후 프레임 정지(`prefers-reduced-motion` 시 클립 생략), `aspect_ratio` 고정 박스(레이아웃 시프트 방지). 실시간 인터랙션(슬라이더·rAF) 신설 금지. frames 에셋 해석은 `VizBundle.assetBaseUrl` 기준 상대 경로 — 현재는 mock/api 모드 공통 `/content/{track}/{slug}/visualizations`(sync 스크립트가 public/으로 복사; frames는 결정론 정적 에셋이라 데이터 소스 무관). [향후] 백엔드 `GET /lessons/{id}/visualizations/assets/{path}`(api-spec §2 — 확장자 content-type·traversal 가드) 구현 시 api 모드만 해당 엔드포인트로 전환(`vizAssetBaseUrl` 한 함수 수정).
- - **구조 편집 v4(2026-07-09)**: 편집 모드에서 flow 블록을 주피터식으로 관리 — 블록 사이 삽입선의 `+ 텍스트`/`+ 시각자료`(이 목차에 묶인 자료(viz `bound_section` == 현재 section id) 중 미배치분만 썸네일 picker로 선택 배치 — 목차별로 정리된 자료만 노출), 블록 우상단 `↑ ↓` 상하 이동, `✕ 삭제`(텍스트)·`🙈 숨김`(시각자료). **시각자료 숨김은 삭제가 아님** — viz 에셋은 index.json에 상시 보존되므로 picker에 다시 나타나 재배치 가능하고, 세션 내에서는 hiddenViz 풀이 작성한 body_md까지 보존해 재배치 시 복원. 안정 키(k)라 이동/추가/삭제가 registry(flow.{k}.field) 편집과 어긋나지 않는다. 저장 시 빈 텍스트 블록만 드롭, visual.body_md는 게이트(비어있지 않음) 위해 신규 배치 시 viz 제목으로 시드. 시각자료 블록의 **caption(시각자료 하단 파란 설명)**도 body_md와 함께 그 자리 편집 가능(EditableMarkdown, 경로 flow.{k}.caption).
- **가독성 리듬 렌더(2026-07-09, math-track §2b)**: flow text 블록 안의 `>` 콜아웃은 `.concept-prose blockquote` 강조 카드(accent-surface 배경·라운드·파란 좌측 보더 — 도입 훅·한 줄 정리용), `###`는 `.concept-prose h3` 구간 소제목(19px/700·상단 여백 확대 = 쉬는 구간). `strong`(볼드)은 색을 강제하지 않는다(2026-07-09 사용자 결정 — 붉은 강조는 명시적 `data-color="emphasis"` 스팬만). 코드 박스(CodeIllustration)의 "코드로 보기 · NumPy" 헤더 라벨은 제거됨.
- **코드 미니 사전(2026-07-09)**: 읽기 전용 코드(PyCode — CodeIllustration·StudyView)에서 사전 등록 토큰(NumPy/PyTorch/TF 함수·메소드·속성·kwarg)을 클릭하면 설명 팝오버(DictPopover — 이름·라이브러리/종류·요약·signature·파라미터·반환·예시·주의·공식문서 링크). 데이터·조회는 `lib/code-dictionary/`(로컬 해시맵, 외부 API 없음 — aliasMap과 apiDictionary 분리, import alias 파싱+관용 기본값, dotted-path 최장 접두 매치, 괄호 스택 kwarg 판정). 평소엔 평범한 코드·hover 시에만 밑줄 힌트(.tok-dict), 사전에 없는 토큰·주석/문자열 내부는 클릭 불가, Esc/바깥클릭/닫기버튼/스크롤로 닫힘, 페이지당 1개. 실습 캔버스(CodeSkeleton)는 슬롯 클릭 충돌로 미적용(후속 후보). 챕터별 맥락 해설 없음 — 전역 사전. **관리자 편집(2026-07-09)**: content.edit 권한이면 팝오버 우상단 편집/저장 — `PUT /code-dictionary/{key}`(0009 오버라이드 테이블, git dual-write `_workspace/content/code-dictionary-overrides.json`, 시드 업서트 무손실), `GET /code-dictionary` 오버라이드를 `lib/code-dictionary/store`(useSyncExternalStore)가 정적 사전 위에 병합. 정체성 필드(key/kind/library)는 편집 불가, 필드를 비우면 정적 값 복원. 팝오버는 스크롤 시 닫히지 않고 토큰 추적(닫기 = ×·Esc·토글).
- 수학 레거시 섹션(flow 부재)의 정리 카드(SummaryCard — `narrative` 존재 시 서사형)·읽기 전용 예시 코드(CodeIllustration + `static_output`)는 content-schema §3.1 렌더 규칙 유지(재저작 시 flow로 이관).
- 우: 블록 배치형 실습(아래 §4). 진행률·북마크 상태는 `user_cell_state` API와 동기화.
- **개념 전용 레슨(수학 트랙 기본)**: `GET /lessons/{id}/notebook` 404(`NOTEBOOK_NOT_FOUND`)가 정상 케이스 — 개념 단독 레이아웃으로 렌더한다. 섹션 상세 페이지 `/lessons/{lessonId}/s/{no}`에서 섹션 단위 학습을 제공하고, 섹션 진도는 `PUT /me/progress` 섹션 갱신(`{lesson_id, section_id, state}` — `studying`은 `completed`를 강등하지 않는 업그레이드 전용)으로 저장하며 전 섹션 completed 시 레슨 완료 처리된다(api-spec §4).
- **연습 난이도 = 시스템 순차 졸업**(easy → medium → hard, 단일 학습 경로). 유저가 임의로 고르는 토글이 아니라 시스템이 졸업시킨다. easy는 가볍게 통과하도록 설계해 초반 이탈을 줄인다. (좌측 개념은 2026-07-12부터 단일 본문 — Easy/Master 토글은 폐지, DepthToggle 제거 완료 F-DEPTH-001 2026-07-13.)
- **커리큘럼 접근 = 자유 접근 [2026-07-06 확정]**: 발행(published)된 레슨은 순서와 무관하게 누구나 접근 가능하다. `prerequisites`는 "권장 선행" 참고 정보로만 렌더하고, 잠금 배지·클릭 차단·접근 게이트 UI를 만들지 않는다. 접근 자유는 위 난이도 순차 졸업과 별개 축 — 졸업 잠금(GraduationBar)은 유지한다.
- **인라인 콘텐츠 편집(F-CONTENT-001, 2026-07-07)**: 검수 권한(instructor+)·api 모드·draft/in_review에서 SectionView 헤더에 편집/저장 — 자체 경량 WYSIWYG(`lib/inline-md.ts` 왕복 모델: 볼드·문단·하드브레이크·원자 토큰(수식/코드스팬)·제한 스타일 스팬, 구조 포함 필드는 MD 소스 폴백, 불변식 serialize(parse(x))≡x + 공백 자가치유). 저장 = `PUT /lessons/{id}/concept`(낙관적 잠금, git dual-write). 서식은 **제한 스타일 스팬만**(content-schema §3.2 — data-color/size/align 토큰 enum, 렌더는 `remark-style-spans` 표적 변환·전면 rehype-raw 금지). 외부 에디터 라이브러리·execCommand 스타일 명령(foreColor 등) 도입 금지.

## 4. 블록 배치형 빈칸 채우기 캔버스 (명세 §4.1) [변경됨]

[MVP] 실습은 **블록 배치형 빈칸 채우기(Parsons)**다. 셀 코드에 빈칸(슬롯)을 두고, 셀 하단의 코드 **블록 팔레트**에서 블록을 **클릭/드래그로 슬롯에 배치**한다('객관식/보기 중 택1'이 아니라 블록을 올바른 위치·순서로 배치하는 방식 — 이 표현을 쓰지 말 것).

- **캔버스**: 셀 코드 골격(빈칸 표시) + 하단 블록 팔레트. CodeMirror는 읽기 전용 코드 렌더에만 쓰고, 슬롯/블록은 별도 인터랙션 레이어로 구현. 셀 변형 데이터: `full_solution, slots, block_split.blocks, distractors(medium만), static_output, reveal_on_complete, hints`.
- **블록 팔레트**: `block_split.blocks`(정답 블록) + medium이면 `distractors`(오답 블록)를 섞어 제시. easy/hard는 정답 블록만. easy는 `hints`(빈칸별 주석)를 표시, medium은 축소, hard는 없음.
- **검증**: `POST`로 배치 결과(슬롯→블록 매핑)를 보내 **슬롯 매칭(결정론)** 결과를 동기로 받는다. 실행이 아니다. 틀린 슬롯을 시각적으로 표시.
- **출력 표시(static_output)**: 검증 결과에 포함된 `static_output`을 출력 영역에 렌더. 노출 타이밍은 `reveal_on_complete`: easy=`false`(항상 표시), medium/hard=`true`(정답 블록 구성 완료 시 공개). 출력 타입별 컴포넌트(`stream`/`chart`/`table`/`error`)는 `static_output`을 동일하게 렌더한다 — `error`는 정적 트레이스백을 가독성 있게.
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

## 8. 진단 퍼널·가격·미리보기 라우트 (F-DIAG-001·F-UX-HOME-001, 2026-07-13)

- **`/diagnosis` · `/diagnosis/result`**: 진단 퍼널 페이지 — **자체 크롬**(Chrome이 `/diagnosis` 경로에서 전역 nav/footer를 숨기고 페이지가 자체 상단 바 렌더), 앱블루 진행바. 결과 페이지 구성 = 준비도 요약 / 6영역 스코어 / 문항 리뷰 / 추천 시작점 / 저장 게이트(비로그인 결과 저장 시 가입 유도) + Pro 카드. 익명 세션은 `X-Diagnostic-Token` 헤더 기반이며 프론트는 localStorage `ssenbai:diag`에 보관 — LoginV2/SignupV2가 로그인·가입 성공 후 **claim 훅**으로 세션을 계정에 귀속한다. 계약 정본 = `_workspace/contracts/api-spec.md` §8.
- **`lib/api.ts` 진단 함수 5종 + mock 시임**: 세션 시작·문항 조회·응답 제출·결과·claim(+퍼널 `POST /events`). 백엔드 부재/실패 시 `content/assessments/diag-core-mock.ts` mock 폴백으로 프론트 단독 개발·데모가 성립한다(다른 mock 시임과 동일 패턴).
- **`/pricing`**(`components/pricing/PricingV2`): Free / Pro 월간 ₩12,900 / Pro 연간 ₩109,000 — **UI만**(실 결제는 F-BILL-001 보류), Pro 버튼은 `pro_cta_click` 퍼널 이벤트만 발신.
- **`/preview/ml`**(`components/preview/MLSectionPreview` + `content/ml-preview.ts` 정적 데이터): ML 챕터 5.3 XGBoost·5.4 LightGBM **3열 정적 미리보기** — 개념 단일 본문(깊이 토글 없음), 빈칸 퀴즈는 로컬 채점(API 없음). CurriculumV2 ML 패널에서 링크.
- **Chrome 분기 규칙(갱신)**: 전역 크롬 숨김 = `/admin` · `/s/`(학습 섹션) · **`/diagnosis` · `/preview`**(자체 크롬).
- **GlobalNav CTA 상태 분기**: 비로그인 = 코랄 CTA **"무료 실력 진단" → `/diagnosis`** + "가격" 링크 노출, 로그인 = "이어서 학습" → 학습 복귀. Footer에도 실력 진단·Pro 가격 링크.

## 출력

모듈 완성 시 새 라우트·소비 응답 shape을 `qa-integration`에 통지한다. 응답 shape이 렌더에 부적합하면 추측으로 굳히지 말고 해당 엔지니어에게 SendMessage로 조정 요청한다.
