# Frontend Prototype Notes — Learner Core Journey (mock)

Front-only prototype validating the SsenbAI product shape (home → curriculum → learning page with concept + block-placement notebook). All data is mock fixtures behind a one-layer seam.

## How to run

```bash
cd frontend
npm install
npm run build      # production build (passes)
npm run dev        # http://localhost:3000
```

Routes:
- `/` — value hero + 3 track cards (ml/nlp/cv) from curriculum.
- `/curriculum` — tracks × levels × lessons, free access (prerequisites shown as advisory "권장 선행" info, no lock).
- `/lessons/cv.image-classifier-cnn` — THE core screen (concept left, block notebook right). Other lesson ids render a "준비 중" state (only this lesson has authored content).

## Tech
- Next.js 15 (App Router) + TypeScript, React 19.
- Tailwind v4; `design.md` Paper & Ink tokens encoded as CSS variables in `src/app/globals.css` (`@theme`). Warm ink `#37352F`, hairline `#E9E9E7`, cream `#F7F6F3`, marketing coral `#EB5757`, in-app blue `#2EAADC`, 3–8px angular radii, Inter/Pretendard stack.
- `react-markdown` + `remark-math` + `rehype-katex` (+ katex CSS) for concept `body_md`.

## Structure

```
src/
  app/
    globals.css                     # design tokens — ONLY file with raw hex
    layout.tsx                      # global nav (black bar) + footer
    page.tsx                        # home (server)
    curriculum/page.tsx             # curriculum browse (server)
    lessons/[lessonId]/page.tsx     # learning page (server shell + client panes)
  components/
    ui/        Button, ButtonLink, Pill, Card, Tile
    curriculum/ TrackCard, LessonList
    concept/   ConceptPane, DepthToggle, MarkdownKatex
    notebook/  BlockNotebook, FrameworkTabs, GraduationBar, BlockCell,
               CodeSkeleton, BlockPalette, OutputPanel
    architecture/ ArchitectureDiagram
  lib/
    types.ts    # mirrors content-schema + verify API
    api.ts      # THE single data entry point (fixtures now, fetch later)
    verify.ts   # deterministic slot matching → BlockVerifyResponse
    cell.ts     # shared drop-position/palette geometry (UI + verify share it)
  content/      # fixtures: curriculum.json + cv/image-classifier-cnn/*
```

## Data seam design (the important part)

- **`lib/api.ts` is the only data entry point.** Components never import fixtures (verified by grep: only `api.ts` imports `@/content/`). Functions: `getCurriculum / getLesson / getConcept / getNotebook / getApplied / verifyCell`. All `async`, returning the exact future-REST shapes — backend swap = replace bodies with `fetch`, keep types.
- **`lib/verify.ts`** mirrors `POST /notebooks/{id}/cells/{cid}/verify`. Pure, deterministic, no execution/LLM. Returns `{ cell_id, difficulty, framework, correct, slot_results[], outputs[], reveal_on_complete, meta:{deterministic:true, llm_cost_usd:0} }`. `api.verifyCell` looks up the cell fixture and delegates — same contract a server would honor.
- **`lib/cell.ts`** derives drop positions + palette from a variant and is shared by the UI and verify, so rendering and matching can't drift.

## Block-placement mechanics (content-schema §4)

- Click-to-place: clicking a palette block fills the first empty slot; clicking a filled slot clears it (returns the block to the palette). Auto-verifies when all slots are filled.
- **Two render modes from one schema:**
  - inline (easy/medium): `slots` are interleaved inside the `full_solution` code skeleton; each slot expects one block.
  - whole-cell (hard): the single `slots[0].answer === full_solution`, so positions are derived from `block_split.blocks` and the learner orders the line-group blocks vertically to reconstruct the cell.
- **Palette**: `block_split.blocks` + `distractors` (medium only), seeded-shuffled (stable per cell/framework/difficulty). A palette note states "정답 블록만 (오답 없음은 의도된 설계)" for easy/hard so reviewers don't read missing distractors as a bug.
- **Output reveal**: `reveal_on_complete=false` (easy) → `static_output` always visible; `=true` (medium/hard) → revealed only after correct. Output type inferred (stream/table/chart/error); the intentional-error cell renders its static traceback in the error surface.
- **Graduation**: notebook-level, system-driven. Start at easy (only easy unlocked). Solving every code cell at the active difficulty unlocks the next (easy→medium→hard). The GraduationBar locks not-yet-earned levels (not a free user toggle). This is a SEPARATE axis from the concept Easy/Master depth toggle.

## Product-shape decisions a reviewer should confirm

1. **Graduation granularity = notebook-level** (solve all code cells at a difficulty → next unlocks), framework-agnostic. Faithful to "system sequential graduation" but the exact unlock rule (all cells vs. a threshold) is a product call.
2. **Code skeleton uses styled `<pre>` monospace, not CodeMirror.** Slots are inline substrings of `full_solution`, so interactive regions must interleave with code; a single editor would fragment. Plain read-only `<pre>` + custom slot/block layer is cleaner and lighter. (Deviation from the "CodeMirror optional" suggestion — documented intentionally.)
3. **[2026-07-06 정책 변경] Curriculum access is fully open.** Prerequisite locking was removed (`prereqsMet`/"잠김" badge deleted from `CurriculumBrowser.tsx`); `prerequisites` now renders as an advisory "권장 선행" line in the expanded chapter row. Learners with prior AI background pick lessons freely. `MOCK_COMPLETED` (in `api.ts`) remains only to drive progress dots in mock mode. Difficulty graduation easy→medium→hard (decision #1) is a separate axis and unchanged.
4. **Verify is synchronous** (MVP block matching). The response carries `meta.deterministic:true` and `meta.llm_cost_usd:0`, ready for the future AI-compiler async/streaming path without shape changes.
5. **Framework default = PyTorch** on the notebook (arbitrary; all three are authored and switchable).

## Verification results
- `npm run build`: PASS (Next 15.5.19; 6 routes; lesson page SSG via `generateStaticParams`).
- `npm run dev`: starts, all routes return HTTP 200 (`/`, `/curriculum`, `/lessons/cv.image-classifier-cnn`).
- Inline hex: 0 in `src/components`; all hex confined to `src/app/globals.css` (tokens file).
- Seam: only `lib/api.ts` imports `@/content/`; components depend solely on `lib/api.ts` + `lib/types.ts`.

## Deviations summary
- CodeMirror dropped in favor of styled `<pre>` skeleton (see decision #2).
- Console/login/builder screens out of scope (learner core journey only, per plan).

---

# v2 design-comp rebuild (2026-07) — screen layouts

Faithful rebuild against `frontend/design-ref/BRIEF.md` + `ssenbai-v2-app.dc.html`. Data seam,
`lib/verify`, `lib/cell`, and block mechanics above are UNCHANGED — this pass is look/layout +
new screens (Home, News) + Study mode. Tokens rewritten in globals.css (single blue `#3b5bff`,
Black Han Sans + Noto Sans KR); no inline hex in `src/app`/`src/components`.

## Screens
1. **Home `/`** (`app/page.tsx`) — `components/home/`: `Hero` (mascot via `MASCOT`, floating code
   cards, doodle arrow), `PopularLessons` (scroller from `getCurriculum`), `WhyCards`,
   `Testimonials` (client carousel), `CtaBanner`, shared `primitives.tsx`.
2. **Curriculum `/curriculum`** — `components/curriculum/CurriculumBrowser.tsx` (client): subject
   sidebar (math/ml/nlp/cv) + chapter rows with progress dots + legend (free access — no prerequisite locks);
   `math` = coming-soon. Replaces v1 TrackCard/LessonList (deleted).
3. **Lesson `/lessons/[lessonId]`** — breadcrumb + title/☆/`CV · L3` pill + statement; two sticky
   panes. LEFT `ConceptPane` restyled (sections stacked, no section-nav, Easy/Master kept, Master
   citations, arch diagram kept for model lessons). RIGHT `PracticePane` (client) = framework tabs +
   Study↔Problem switch: `StudyView` (In/Out full_solution + `PyCode` highlight + static_output) and
   `ProblemView` (graduation + `BlockCell` placement, verify seam intact). New: `PyCode` (dep-free
   Python highlighter → `.tok-*` classes).
4. **News `/news`** (NEW route) — `app/news/page.tsx` (server) + `components/news/NewsGrid.tsx`
   (client): category chips + 3-col cards from `getNews()`, related_lesson link.

## Chrome
`layout.tsx` now wires done `GlobalNav`+`SubNav`+`Footer` and loads fonts via `next/font/google`
(`--font-black-han` / `--font-noto`, consumed by globals.css).

## Approximations vs comp
- Hero absolute-pixel mascot/cards → responsive relative layout.
- Progress dots derived from `MOCK_COMPLETED` (comp has finer per-lesson progress not in fixtures).
- PopularLessons shows 6 lessons (openable first) with thumb/card alternation.
- "내 정보" → `/me` stub (no screen designed, as in comp).

## v2 verification (this run)
- `npm run build`: PASS (Next 15.5.19; 7 routes incl. `/news`; lesson SSG).
- curl 200: `/`, `/curriculum`, `/lessons/cv.image-classifier-cnn`, `/news` (+ coming-soon lesson).
- `grep hex` src/app+src/components (excl globals.css) → 0; `grep @/content` src/components → 0.
- Removed superseded v1 files: `ui/Tile`, `curriculum/TrackCard`, `curriculum/LessonList`,
  `notebook/BlockNotebook`.

## Responsive pass (2026-07-02)
Scope: home + global nav. Goal: no layout breakage on narrow viewports, centered
stacking, and hero mascot+cards scaling as one image.

- **Hero** (`home/Hero.tsx`): explicit `flex-col → min-[1200px]:flex-row` (1200 because
  the 60px nowrap headline needs ~600px). Stacked mode centers copy/buttons; headline
  uses `clamp(28px,8.5vw,60px)`. Added missing `px-6` to the container.
- **Mascot stage = one image**: stage is now a `@container` wrapper + fixed
  `aspect-[560/620]` canvas (the desktop rendering). Children positioned in % and
  sized in `cqw` (1cqw = 5.6px at full width) — arrow, card widths, and
  `FloatingCodeCard` internals (radius/padding/type/dots, `primitives.tsx`) all scale
  proportionally. `WindowDots` now accepts CSS-length size/gap (other callers unchanged).
- **GlobalNav**: wordmark hidden <480px (`Logo wordClassName` prop), links 13px <sm,
  "내 정보" hidden <md, CTA compact <sm — fits 375px.
- **WhyCards / PopularLessons / CtaBanner**: stack + center below lg/md/lg with
  desktop order preserved (WhyCards text first on mobile via `order-*`).
- **Testimonials**: tighter card padding/quote size <sm.

Verification: `npm run build` PASS; Playwright(Chrome) screenshots at
1440/1200/1024/768/480/375 — `scrollWidth - clientWidth = 0` at every width;
visual check confirms hero composition scales uniformly (375·768·1024·1200·1440).

## Responsive pass 2 (2026-07-02)
- **Hero↔Lessons gap** (`Hero.tsx`, `PopularLessons.tsx`): mascot canvas trimmed
  560×620 → 560×570 (bottom dead space −50px; top-% remapped so pixel positions are
  identical: men 7.6%, arrow 21.8%, cards 47.9/41.3/31.5/52.2%, alphabet bottom 2.1%).
  Hero container `pb-5` on stacked mode; PopularLessons `pt-[86px]` → `pt-10`.
  Result: at 1440×800 the LESSONS eyebrow + card tops are visible above the fold.
- **Mobile hamburger nav** (`GlobalNav.tsx`): <md collapses to logo + 44px hamburger
  (aria-label/aria-expanded, ☰↔✕); links+actions move to an opaque `bg-canvas`
  dropdown under the header (vertical ITEMS list + 내 정보/학습하기 buttons,
  closes on navigation). ≥md desktop nav unchanged; previous <md shrink hacks and
  `Logo wordClassName` prop reverted.
- **Curriculum tracks horizontal** (`CurriculumBrowser.tsx`): <lg the subject
  sidebar becomes a horizontal `overflow-x-auto` card row (cards `w-[208px]
  shrink-0`), chapters stack below full-width without the left border; ≥lg
  two-column sticky layout unchanged.

Verification: build PASS; Playwright(Chrome) — home 1200/768/375 & curriculum
768/1280 hOverflow=0; fold shot 1440×800 shows next-section content; nav closed
(logo+hamburger) / open (opaque dropdown) at 375; curriculum 768 horizontal
tracks vs 1280 desktop unchanged — all visually confirmed.

## mock→api 전환 (2026-07-02, F-LEARN-001 + F-AUTH-001 frontend)

Data-source switch: `NEXT_PUBLIC_DATA_SOURCE` = `mock`(기본) | `api`,
`NEXT_PUBLIC_API_BASE_URL`(기본 `http://localhost:8000`). 함수 시그니처·반환
타입 불변; mock 경로 코드 보존.

- **`lib/config.ts`** (신규) — DATA_SOURCE / API_BASE_URL (빌드타임 상수).
- **`lib/api.ts`** — api 모드: getCurriculum→GET /curriculum,
  getLesson/Concept/Notebook/Applied→GET /lessons/{id}[/…] (404→null),
  getNews→GET /news, verifyCell→POST /notebooks/{id}/cells/{cid}/validate
  (Bearer, 클라이언트 전용). 모든 응답은 경계면에서 shape 체크(맹목적
  `as T` 캐스팅 없음, 불일치 시 명시적 throw). 에러 envelope
  `{error:{code,message}}` 파싱. 신규 `getProgress()`(비로그인/오류→빈
  ProgressDoc; mock은 MOCK_COMPLETED 변환) + `putProgress()`(api 모드
  전용, 실패 무시). `hasContent()`는 여전히 로컬 BUNDLES 기준(양 모드
  공히 cv.image-classifier-cnn만 저작됨 — 시드와 동형).
- **`lib/auth.ts`** (신규) — login/logout/getAccessToken/authHeaders/
  getStoredUser + `authFetch`(401→refresh 1회(single-flight, 회전 쌍
  저장)→재시도, 실패 시 세션 클리어). localStorage 키 `ssenbai.access` /
  `ssenbai.refresh` / `ssenbai.user`; 세션 변화는 `ssenbai:auth` window
  이벤트로 브로드캐스트(React 컨텍스트 없음).
- **`lib/types.ts`** — ProgressDoc/ProgressUpdate 추가(shared-types.md 그대로).
- **`app/login/page.tsx`** (신규, 클라이언트) — bg-hero 위 카드 폼, 데모
  계정 힌트(클릭 시 이메일 채움), mock 모드 안내 배너, 성공 시 홈 이동.
- **`app/admin/page.tsx`** (신규) — 관리 콘솔 준비-중 스텁.
- **`nav/GlobalNav.tsx`** — mock 모드: 기존 "내 정보"(/me) 그대로. api
  모드: 비로그인→"로그인"(/login), 로그인→이름+로그아웃;
  instructor/org_admin/super_admin만 "관리"(/admin) 항목. SSR은 항상
  로그아웃 상태로 렌더 후 mount에서 동기화(hydration 안전). 모바일
  드롭다운 동일 반영.
- **진도 소비**: `curriculum/page.tsx`(서버)는 getProgress() 사용 — api
  모드 서버에서는 빈 문서, `CurriculumBrowser`가 mount 후 클라이언트에서
  재로드. `BlockCell`은 정답 판정 시 putProgress 호출.

주의: api 모드의 콘텐츠 GET은 `cache:"no-store"`이므로 해당 라우트는
동적 렌더로 전환됨(빌드는 mock 모드 기준 SSG 유지). 검증: mock 모드
`npm run build` PASS(9 routes, +/login +/admin); 인라인 hex 0(globals.css
외); `@/content` import는 lib/api.ts 한 곳 유지.

## 2026-07-02 — 소셜 로그인(F-AUTH-002) 프론트 연동
- `login/page.tsx` 고도화: 소셜 버튼 4종(google/github/kakao/naver, 인라인 SVG 로고) + `GET /auth/oauth/providers`로 enabled 조회(비활성=흐림+클릭 시 SSENBAI_OAUTH_* 안내, fetch 실패/mock 모드=섹션 비활성 안내), `?error=` 배너; 클릭 시 `/auth/oauth/{p}/authorize?redirect_uri={origin}/oauth/callback`로 이동.
- 신규 `app/oauth/callback/page.tsx`: fragment(`#access_token..`) 파싱 즉시 `history.replaceState`로 제거 → `storeTokens`→`hydrateUser`(GET /me)→`/`, `#error=`면 `/login?error={code}`; `lib/auth.ts`에 `storeTokens`/`hydrateUser` export(기존 ssenbai.* 키·AUTH_EVENT 재사용, login()도 storeTokens 경유로 리팩터).
- 브랜드 컬러는 globals.css `.btn-google/.btn-github/.btn-kakao/.btn-naver` + Google G 4색 `.g-logo-*`로만(인라인 hex 0 유지). `npm run build` PASS(10 routes, +/oauth/callback).

## 2026-07-03 — 마이페이지 /me (F-ACCOUNT-001)
- 신규 `lib/account.ts`: patchProfile(PATCH /me → 성공 후 hydrateUser로 localStorage user 갱신+AUTH_EVENT), putPassword(PUT /me/password, 204), getIdentities(GET /me/identities `{items}` unwrap, 5종), getActivity(GET /me/activity), getMe(created_at 포함 확장 계약). 실패 시 `{error:{code,message}}` 파싱 → `AccountApiError(code 보존)` throw — 화면은 INVALID_CREDENTIALS를 "현재 비밀번호가 올바르지 않습니다."로 분기.
- 신규 `app/me/page.tsx`(클라이언트): 좌 사이드바("내 정보": 계정 관리/나의 활동, 활성=bg-accent-surface text-primary, <lg는 상단 가로 탭) + 우 콘텐츠. 계정 관리 = 기본정보(이름 인라인 수정→patchProfile, 이메일, 역할 뱃지, 가입일=GET /me created_at) · 연결된 로그인(5종, password=이메일 로그인+자물쇠, 연결됨/미연결 뱃지, 조회 전용) · 비밀번호(password identity 유무로 변경 폼(현재+새+확인, 토글)/설정 폼(새+확인 상시) 분기, 새≥8·확인 일치 클라이언트 검증, 설정 성공 시 identities 재조회). 나의 활동 = 4 요약 카드(최근 학습일 null→"아직 없음") + 최고 통과 난이도 + /curriculum 링크.
- 가드: api 모드 비로그인 → router.replace("/login") (AUTH_EVENT 구독으로 페이지 체류 중 로그아웃도 처리). mock 모드 → 안내 카드만.
- 소셜 아이콘 공용화: 신규 `components/site/BrandIcons.tsx`(Google/GitHub/Kakao/Naver) — login/page.tsx는 임포트 전환(동작 불변), /me 연결된 로그인 카드가 재사용(브랜드 컬러는 기존 .btn-* 클래스).
- `nav/GlobalNav.tsx`: AccountMenu 드롭다운 맨 위 + 모바일 패널에 "계정 설정"(/me, 기어 아이콘) 추가.
- 검증: `npm run build` PASS(12 routes, +/me). 인라인 hex 0 유지.
- qa-integration 통지 사항: 신규 라우트 `/me`; 소비 shape = GET /me(created_at 확장), GET /me/identities, GET /me/activity, PATCH /me, PUT /me/password (api-spec.md §1 계약 그대로).

## 2026-07-04 — 계정 관리 고도화 F-ACCOUNT-002
- signup에 전화번호(필수, `/^[\d-]{9,20}$/`)+마케팅 동의 체크박스(register body `{..,phone,marketing_opt_in}`); account.ts를 새 계약으로 교체 — patchProfile 부분 업데이트(ProfilePatch, PATCH 응답 UserOut 직접 파싱·name 변경 시만 hydrateUser), deleteAccount(DELETE /me `{password?|confirm_email?}`), getActivity 새 shape `{completed_lessons,in_progress_lessons,last_learned_at,daily[]}`(구 correct_cells/max_difficulty 제거).
- /me 계정 관리 탭: 기본정보에 학교·전화번호 인라인 수정 행(EditableRow 공용화, 빈 값="미입력", 전화번호 보조문구) + 알림 설정 카드(토글 스위치 2개 role="switch", 켜짐 bg-primary/꺼짐 bg-dot-idle, 즉시 PATCH 낙관적 업데이트·실패 롤백) + 계정 삭제 카드(err 토큰 위험 영역, password identity면 비밀번호/아니면 이메일 확인 → deleteAccount → logout() 로컬 클리어 → "/"); 나의 활동 탭: 아이콘 타일 요약 3카드 + 일일 활동 잔디(주×요일 히트맵, globals.css `.grass-1/2/3` 신규, 셀 title="YYYY-MM-DD · n개", 월 라벨, ssb-scroll).
- 검증: `npm run build` PASS(13 routes). 인라인 hex 0 유지(잔디 3단계는 globals.css 토큰 클래스). qa-integration 통지: 소비 shape 변경 = POST /auth/register(phone·marketing_opt_in), PATCH /me 부분 업데이트, DELETE /me, GET /me/activity 신 shape — 백엔드 동시 배포 필요.

## Side rail nav (2026-07-04)
- 커리큘럼·학습(/curriculum, /lessons/*) 페이지는 상단 GlobalNav 대신 **우측 접이식 사이드 레일**(SideRail.tsx,
  md+ 전용, 접힘 60px 아이콘/펼침 224px 오버레이+라벨, 홈·커리큘럼·학습·뉴스 + 하단 계정 설정/로그인/로그아웃).
- layout.tsx → Chrome.tsx(클라이언트)가 pathname으로 상단바/레일을 분기. 모바일(<md)은 기존 상단 바+햄버거 유지.
- sticky 오프셋 보정: curriculum 138px→24px, lessons 84px→16px (상단바 부재).
- E2E: 레일 렌더/토글, 홈 복귀 시 상단바 복원, 모바일 레일 숨김 확인 (검증 포트 8010/3010).

## Nav smoothness pass (2026-07-04)
- 콘텐츠 GET(getDoc) no-store → next.revalidate=60 (발행 콘텐츠 불변 전제, 60s 데이터 캐시 + Link prefetch 활용).
  콘텐츠 페이지 4곳(홈/커리큘럼/레슨/뉴스) `export const dynamic="force-dynamic"` — 빌드 시 백엔드 불요,
  요청 시 렌더 + 데이터 캐시 병행.
- loading.tsx 스켈레톤 3종(curriculum/lessons/news) — 클릭 즉시 골격 표시.
- 전환 애니메이션: 루트 template.tsx page-enter(0.25s ssbFade) + 크롬 스왑(chrome-enter 0.2s, GlobalNav/SideRail).
- 측정: 레슨 TTFB 77ms(콜드)→25ms(웜), 클라이언트 전환 홈↔커리큘럼↔레슨 123~500ms(페이드 포함).

## Home section animations (2026-07-04)
- 히어로: rise 스태거(헤드라인→서브카피→CTA→마스코트, 0.55s/80ms 간격 ssbRise).
- 아래 섹션 4개(PopularLessons/WhyCards/Testimonials/CtaBanner): Reveal.tsx(IntersectionObserver 1회,
  rootMargin -10%) 스크롤 리빌 — 서버 렌더 children 유지, 클래스 토글만.
- prefers-reduced-motion 시 전체 비활성. E2E: rise 딜레이 단계·초기 대기·스크롤 후 전 섹션 등장 확인.

## Math sub-topics (2026-07-04)
- ssenbai-content 흐름: curriculum-author 저작(11챕터×6=66항목, _workspace/content/math/sub_topics.json)
  → content-reviewer 사전 심사 통과(직접 수정 2건: 고유벡터·concentration 문구, 참고 지적 5건 — qa/review-math-subtopics.md).
- 배선: LessonRef.sub_topics(types.ts) + 0005(lessons.sub_topics jsonb) + 직렬화/시드 + ChapterRow 펼침 영역
  번호 리스트 렌더. 재시드 왕복 diff=0, pytest 137 passed, API==픽스처, E2E 펼침 렌더 확인.

## Math lessons 1-4 (concept-only) 등록 (2026-07-04)
- 콘텐츠 스키마 신설: 개념 전용(concept-only) 레슨 — manifest=concept+notes만, notebook 404가 정상(content-schema §3).
- seed 일반화: 레퍼런스 하드코딩 → _workspace/content/*/*/lesson.json 스캔, status는 metadata 그대로
  (curriculum.json과 불일치 시 fail-loud 가드), 왕복 검증 다중 레슨 대응. cv lesson.json status=published로 동기화.
- lesson_doc manifest 조건부 재구성(_lesson_manifest) + get_visible_lesson selectinload(notebook).
- 프론트: 레슨 페이지 conceptOnly 분기(개념 단독 860px 폭 + "개념 학습 레슨" 배지), LessonBundle.notebook nullable,
  BUNDLES에 math 4레슨(mock 미리보기용), openable을 api 모드에서 status==published 기준으로 전환.
- MarkdownKatex: 한국어 CommonMark 엣지("**용어(설명)**은" 리터럴 ** 노출) — 닫는 ** 앞 U+200B 삽입 보정.
- 검증: seed 왕복 diff=0(5레슨), pytest 137, API 가드(instructor 200/learner·anon 404/notebook 404),
  mock 미리보기 E2E(개념 전용 레이아웃·Easy/Master·KaTeX 282·리터럴 ** 0).
- 한계(후속): api 모드 프론트는 서버 컴포넌트가 무토큰 fetch라 in_review 미리보기 불가 — Phase B 검수 큐(F-ADMIN-001)에서 해결.

## Sub-topic nav + reviewer preview (2026-07-05)
- 세부 목차 인터랙션: openable 레슨의 sub_topic 행 → Link(/lessons/{id}#concept-N) + group hover
  (행 bg-accent-surface, 번호 칩 primary 반전, "학습하기 →" 노출). 비-openable은 정적 유지.
  ConceptPane article에 id=concept-N + scroll-mt-24 앵커(sub_topics와 1:1 순서 규약).
- 검수자 미리보기(api 모드): 레슨 페이지 서버 404 시 LessonPreviewClient 폴백 — authFetch로 재조회,
  성공 시 LessonView + "검수 미리보기 · 미발행" 배지(마운트 후 해시 스크롤 직접 처리).
  레슨 뷰는 LessonView.tsx로 추출(서버/클라이언트 공유). CurriculumBrowser는 REVIEWER_ROLES
  (instructor/org_admin/super_admin) 세션이면 in_review 레슨도 openable(learner 불변).
- E2E: instructor 링크 6개+hover+#concept-2 스크롤(y=95)+배지 / learner 비링크+준비 중 / cv two-pane 회귀.
- E2E 함정 추가: 로그인 상태에선 계정 메뉴 버튼도 aria-expanded — 챕터 행 셀렉터에 :not([aria-haspopup]) 필요.

## Citations 미표시 (2026-07-05)
- 운영 결정: citations(참고 문헌)는 내부 검수·근거 추적용으로 데이터에만 보존, 학습자 화면 미표시
  (출처 표기 시비·문의 예방). ConceptPane 렌더 제거 + content-schema §3에 규칙 명문화(저작 시 기록은 유지).

## Math viz pipeline + assets (2026-07-05)
- 파이프라인(신규): 0006 lessons.viz_assets(JSONB {id:html}) + GET /lessons/{id}/visualizations(index)
  ·/{viz_id}(text/html, CSP 헤더) — 가드는 레슨 동일. seed 게이트(외부참조·allow-same-origin 금지).
- 프론트: VisualizationFrame(sandbox iframe srcDoc + :root 토큰 주입) → ConceptPane body.media 렌더.
  수급: api=getViz(60s 캐시)/미리보기=authFetch, mock=fixtures index.json+assets.ts(scripts/sync-viz-assets.py 생성).
- 저작: math 4레슨 × 3에셋 = 12개(tensor-shapes/norm-distance/cosine-similarity/matmul-stepper/
  broadcasting-viz/condition-number/tangent-slope/chain-rule-pipeline/gradient-field/gd-simulator/
  momentum-adam-race/lr-schedule) — 실제 수식 계산, 토큰 폴백, 심사 통과(직접 수정 4건, qa/review-math-viz.md).
- E2E: 4레슨 시각화 렌더(고유 3개씩, tensor-shapes는 2섹션 바인딩으로 4프레임), gd-simulator 스텝 인터랙션,
  cv 기존 viz 2개 최초 렌더, anon 404 가드. 왕복 diff=0(manifest에 visualizations 추가), pytest 137.

## Section split + section progress + emphasis color (2026-07-05)
- 세부 목차 단위 페이지: /lessons/{id}/s/{no}(1-based, concept.sections=sub_topics 순서),
  SectionView(단일 섹션+해당 media viz+Easy/Master+이전/다음+마지막은 "챕터 완료"), 미리보기 폴백 sectionNo.
- 진도 계약 확장: PUT /me/progress 유니온(섹션: {lesson_id, section_id, state}), GET에 section_states.
  0007 user_section_states — studying 강등 방지, 개념 전용 레슨 전 섹션 completed→레슨 completed.
  진입=studying, 다음/완료 클릭=completed. sub_topics[i].section_id 병기(curriculum.v1, 왕복 유지).
- 커리큘럼: sub_topics 있는 레슨은 챕터 학습하기 버튼 제거(실습형 유지), 세부 목차 링크→섹션 페이지,
  행 우측 3단계 도트(section_states), studyingFrom에 섹션 키 합류.
- 강조색: --color-emphasis(#d92d20) + .concept-prose strong 붉은색.
- 검증: pytest 143(신규 섹션 진도 6), E2E(버튼 제거·s/2 렌더·강조색 rgb(217,45,32)·다음 이동·도트 done/studying·cv 회귀).

## 개념 정리 카드 + 예시 코드 셀 (concept §3.1)
- types.ts: ConceptFormula/ConceptSymbol/ConceptSummary/ConceptCodeIllustration 추가, ConceptSection에 summary?·code_illustration? 선택 필드.
- SummaryCard.tsx: one_liner 강조 + formulas[](display KaTeX+note) + symbols[](2열 dl) + media(단일 viz id→VisualizationFrame 재사용). surface-code 카드, 그림자 없음.
- CodeIllustration.tsx: PyCode(읽기전용) + static_output(항상 표시, reveal 없음, classifyOutput 라벨) + explanation_md(MarkdownKatex). 새 렌더 기술 없음.
- ConceptPane/SectionView: h3 아래·본문 위 SummaryCard, 본문·media 아래 CodeIllustration. depth 토글과 무관 항상 표시. 선택 필드라 없으면 미렌더(회귀 없음).
- 검증: npx tsc --noEmit 통과(exit 0). 실콘텐츠(linear-algebra-numerics)는 동시 저작 중이나 필드 부재 시 컴파일·회귀 무해.

## 콘텐츠 인라인 편집 (F-CONTENT-001 슬라이스1, 2026-07-07)
진입점 = SectionView 헤더. 검수 권한(instructor/org_admin/super_admin) + api 모드 + 편집가능 상태
(draft·in_review)일 때만 [✏️ 편집]/[저장]/[취소] 노출(learner·비로그인·mock·published/approved 미노출,
권한은 클라이언트 getStoredUser로 판정해 하이드레이션 안전). in_review 수학 레슨은 LessonPreviewClient→SectionView
경로로 커버(previewBadge). 편집은 개념 산문을 그 자리(구글독스식)에서 수정 → PUT /lessons/{id}/concept.

### 에디터 아키텍처 (lib/inline-md.ts = 순수·DOM-free, lib/inline-dom.ts = 브라우저 DOM→md)
- 왕복 모델: 볼드 `**..**`, 문단 `\n\n`, 강제 줄바꿈(하드브레이크) `  \n`. 수식 `$..$`/`$$..$$`·코드스팬·
  링크·이미지·원시HTML태그 `<..>` = **원자 보호 토큰**(편집 불가 칩 `.cm-atom`, 직렬화 시 원본 그대로 복원).
- WYSIWYG 판정 = 이중 보장: (1) 토크나이저가 안전 노드(문단·텍스트·볼드·하드브레이크·원자)만 인식,
  (2) `serialize(parse(x))===x` 바이트 동일일 때만 wysiwyg 확정. 위배/구조 포함(헤딩·목록·인용·표·코드펜스·
  소프트 줄바꿈 `\n`·italic `*..*`·미완결 링크 `[..]`(( 없음)은 literal로 흡수)) → **원시 마크다운 textarea 소스 모드**
  (`.cm-source`, 무손실). 조용한 재작성 없음.
- 편집기 값 = 비제어. InlineEditor는 dirty가 아니면 원본 문자열 그대로 반환(무손실), dirty면 WYSIWYG는
  serializeDom(contentEditable), 소스는 textarea.value. contentEditable 초기 innerHTML은 imperative 1회 주입
  (React가 편집분을 재조정으로 지우지 않도록 JSX children 없음). Enter=새 문단, Shift+Enter=`<br>`(→`  \n`),
  Cmd/Ctrl+B=볼드(execCommand), 붙여넣기=평문만. 외부 에디터 라이브러리 미도입.
- 저장 수집: ConceptEditContext registry(path→getValue). SectionView가 concept 사본(structuredClone)의 현재 섹션에
  setByPath로 반영 후 전체 문서 PUT. 편집 대상만 렌더-사이트에서 EditableMarkdown/FormulaDisplay(pathPrefix)/
  CodeIllustration(pathPrefix)로 교체 — 편집 아니면 기존 MarkdownKatex와 완전 동일(학습자·ConceptPane 무변경).
- 편집 대상 필드(계약 §7.3): flow text/visual `body_md`·code `explanation_md`·formula `note`/`plain`,
  레거시 `body.body_md`, `summary.one_liner`(소스 모드)·`summary.narrative.*_md`·`summary.formulas[].note/plain`,
  `code_illustration.explanation_md`. 잠금(1차): `formula.katex`·`code.code`·`visual.viz` — 편집 모드에서 🔒 LockBadge.
  존재하지 않는 필드는 편집기 미노출(빈 키 오염 방지).

### API·에러 (lib/api.ts)
- putConcept(lessonId, concept, expectedUpdatedAt?) → authFetch PUT. 성공 시 응답 concept로 상태 갱신 + updated_at을
  다음 저장 토큰으로 보관 + 편집모드 종료. 낙관적 잠금 토큰 = lesson.metadata.updated_at(신규 optional, 백엔드
  미노출 시 미포함 동작). 실패는 ApiError(status/code/detail): EDIT_CONFLICT(덮어쓰기 경고·재조회 안내)·
  EDIT_FORBIDDEN_STATUS·CONCEPT_INVALID(변경분 유지)·FORBIDDEN·LESSON_NOT_FOUND·CONTENT_EXPORT_FAILED를
  한국어 배너로 구분 표시. 응답 shape는 경계면 검증(isConceptEditResponse).

### 하드브레이크 렌더
- `  \n`(trailing 2-space)은 CommonMark 네이티브 하드브레이크 → micromark/react-markdown이 `<br>` 렌더
  (micromark 검증 완료). remark-breaks 불필요 — MarkdownKatex 무변경.

### 검증
- 왕복 항등: inline-md.ts standalone tsc 컴파일 후 5개 레슨 concept.json 편집대상 전 필드(67개) parse→serialize.
  결과: WYSIWYG 59 / SOURCE 폴백 8 / **mismatch 0**(wysiwyg 확정 필드는 전부 바이트 동일, 소스 폴백은 구조적
  근거 — italic·소프트브레이크 term리스트·md 목록). DOM 편집 왕복 e2e는 QA(백엔드 PUT 완성 후).
- npx tsc --noEmit 통과 + npm run build 성공(10 라우트).

## F-CONTENT-001 슬라이스2 — 인라인 서식(색·크기·정렬) (2026-07-07)

제한 스타일 스팬(content-schema §3.2, 게이트 §8-16)을 슬라이스1 왕복 모델 위에 additive 확장. 계약:
`<span data-color="primary|emphasis|muted">`·`<span data-size="small|large">`(한 span에 color·size 복수 허용)·
`<span data-align="left|center|right">`(**문단 전체 단일 래퍼** — `<p>` HTML 블록은 내부 md/KaTeX를 죽이므로 금지,
decision-inline-editor.md 추보로 정정 확정). 값은 디자인 토큰 enum만(원시 hex·`style=`·`<font>` 금지).

### 왕복 모델 (lib/inline-md.ts)
- 스타일 스팬을 **1급 편집 노드**로 승격: `Inline`에 `{t:"span", color?, size?, c:Inline[]}` 추가(원자 아님 — matchAtom보다
  먼저 매칭). 정렬은 **블록 속성**: `Doc = Block[]`, `Block = {align?, nodes:Inline[]}`. 직렬화 정준형 = span 속성 순서
  `data-color`→`data-size` 고정, 정렬 `left`(기본값) 미직렬화, 정렬 문단은 `<span data-align="…">…</span>` 전체 래핑.
- 파서: 인라인 span은 `matchStyleSpanInline`(color/size만, data-align 인라인은 소스 폴백), 문단 정렬은 `matchFullAlignWrapper`
  (블록 전체를 감싼 align-only 래퍼만). `findSpanClose`가 원자(수식·코드) 스킵 + 중첩 span depth 카운트로 매칭 close 탐색.
  닫힘 없는 스팬·enum 밖 값·비허용 속성(`style=`/`class=`/`data-foo`)은 **소스 폴백**, 그 외 원시 HTML은 슬라이스1대로 원자(literal).
  왕복 불변식(`serialize(parse(x))===x` 또는 공백 자가치유) 유지 — 비정준(속성 역순 등)은 소스 폴백(무손상).

### DOM 직렬화 (lib/inline-dom.ts)
- `<span data-color|data-size>`(enum valid) → 정준 markdown span, 무효/부재 style attr span은 unwrap. `<p>`/`<div>`의
  `data-align`(center|right; left=미직렬화) → 문단 내용을 `<span data-align>`로 래핑. 위생(문단 끝 trailing space·하드브레이크)은
  **래핑 전 inner에 적용**(trailing space가 `</span>` 안에 갇히지 않게). cm-atom 우선 판정 유지.

### 렌더러 (lib/remark-style-spans.ts + concept/MarkdownKatex.tsx)
- **전면 rehype-raw 금지.** react-markdown이 원시 HTML을 literal escaped 텍스트로 렌더하는 기존 시맨틱 유지. remark(mdast)
  단계 플러그인이 계약 3패턴+enum에 정확히 일치하는 `<span data-…>`…`</span>` 쌍만 `hName:"span"`+`hProperties`로 변환
  (중첩 span depth 매칭·재귀 → 내부 볼드·KaTeX·중첩 스팬 정상). enum 밖·비패턴 HTML은 미변환 → literal 유지(회귀 0).
  값이 검증된 enum이라 XSS/임의 style 표면 없음. **플러그인은 팩토리 자체를 전달**(`[remarkMath, remarkStyleSpans]`) — 호출 결과를
  넘기면 transformer가 attach-time에 실행돼 무동작(검증 중 확인한 함정).

### 에디터 툴바 (components/lesson/edit/InlineToolbar.tsx + lib/inline-edit-commands.ts)
- 각 WYSIWYG 필드 포커스 시 필드 상단에 고정 미니 툴바: [B] · 색(기본·파랑·강조·회색) · 크기(기본·작게·크게) · 정렬(좌·중·우).
  버튼 mousedown preventDefault로 선택 영역 보존. **execCommand 스타일 명령(foreColor 등) 금지** — Range 기반 직접 DOM 조작:
  `toggleStyleSpan`(선택 래핑/동일값 토글 해제/타값 리태그)·`clearStyleSpan`·`toggleAlign`(커서 문단 `<p data-align>` 토글, left=해제).
  볼드만 execCommand('bold')(=`<strong>`, style 속성 아님). active 상태는 selectionchange로 갱신, 붙여넣기 평문 유지.

### CSS (app/globals.css — 토큰만)
- `.concept-prose [data-color=…]`→var(--color-primary|emphasis|muted), `[data-size=small]`→0.85em/`large`→1.2em,
  `[data-align]`→display:block+text-align. 학습자 렌더·에디터 공통. 툴바 `.cm-toolbar/.cm-tool` 토큰 기반.

### 검증 (scripts/roundtrip-check.mjs — 재실행 가능)
- 콘텐츠 코퍼스 **78 프로즈 필드**(원시 HTML 필드 0) 왕복 항등 실패 **0**(wysiwyg 63 / source 15). 기존 콘텐츠에 스팬/HTML이
  전무하므로 슬라이스2 로직(`<span` 게이트)이 기존 판정에 영향 0 — 회귀 없음.
- 슬라이스2 스팬 케이스 **20/20**: 색·크기·조합(한 span)·정렬·중첩·볼드+수식·볼드 내 span·다문단 정렬 + 거부(비enum·미닫힘·
  속성역순·인라인 align·align+color 혼합→소스 폴백; `style=`/`data-foo`/`<div>`→원자 literal 바이트 동일).
- 렌더러 프로브 **9/9**(react-markdown 실스택): 유효 스팬→요소, `<div>`/`<span style>`/비enum→literal(회귀 0). Korean+
  fixKoreanEmphasis 경로에서 span 내 볼드·KaTeX 정상 확인.
- `npx tsc --noEmit` 통과 + `npm run build` 성공(10 라우트).

## 2026-07-13 — ML 트랙 정적 미리보기(/preview/ml) + DepthToggle 제거(F-DEPTH-001)

**신규 라우트: `/preview/ml`** (qa-integration 통지용)
- `src/app/preview/ml/page.tsx` → `src/components/preview/MLSectionPreview.tsx` — 시안 SectionML.dc.html 충실 구현.
  전역 Chrome 없이 자체 3열(좌 272px 크림 코스패널·중앙 개념|실습 2열·우 232px 글로벌 레일, 양쪽 접이식).
  Chrome의 /preview 전역 내비 숨김 분기는 타 에이전트 담당(이 페이지는 그것을 전제로 풀폭).
- 데이터: `src/content/ml-preview.ts` — 정적(백엔드 API 소비 없음). TOC 9챕터, SECS 5-3(XGBoost 정규화)·5-4(LightGBM).
  시안의 easy/master 이중 텍스트는 **단일 body로 통합 저작**(이중 깊이 폐지 반영), 5.3 수식 카드는 상시 노출.
- 우 레일 링크: 홈(/)·커리큘럼(/curriculum)·학습하기(활성)·Tech 뉴스(/news)·**가격(/pricing — 라우트는 타 에이전트 신설 예정, 현재 미존재)**.
  로그인 시 아바타+계정 설정(/me)+로그아웃(lib/auth logout()), 비로그인 시 /login·/signup.
- CurriculumV2: 머신러닝 과목 상세 패널(준비 중 안내 아래)에 "미리보기 — 5.3·5.4 열람 가능 →" 링크 1개 추가.

**DepthToggle 제거(F-DEPTH-001)**
- SectionView.tsx: depth 상태·DepthToggle 렌더 제거, `body = section.body ?? section.depth?.easy`(레거시 easy 우선 폴백).
  스티키 바는 canEdit일 때만 렌더(편집 컨트롤 전용). 인라인 편집·진도 기록·FrameViewer 경로 무변경.
- ConceptPane.tsx: depth 상태·토글 제거, 동일 easy 폴백.
- DepthToggle.tsx 파일은 미사용 상태로 보존(레저 증거·후속 정리용). `Depth` 타입(types.ts)도 레거시 데이터 폴백용 보존.

**검증**: `npx tsc --noEmit` 통과. dev 스모크 — /preview/ml 200(본문·배지·퀴즈 렌더), /lessons/math.data-representation/s/1 200(배지·하단 CTA 정상, Master 문자열 0), /curriculum 200.

## 2026-07-13 — 관리 콘솔 "진단 문항" 검수 뷰 (AdminV2 확장)

**뷰 전환**: AdminV2 콘솔 상단바에 세그먼트 탭("콘텐츠 검수" ↔ "진단 문항") — 기본은 기존 칸반 뷰.
- 신규 컴포넌트: `src/components/admin/DiagItemsPanel.tsx` (기존 칸반·최근편집·역할 가드 무변경, Console에 뷰 상태만 추가).

**소비 계약(backend-engineer 병렬 구현분 — shape 그대로)**
- `GET /admin/diagnostics/items?status=&item_type=&q=` (authFetch, `{items}` 래핑 unwrap + 경계면 shape 검증) → `getAdminDiagItems(filters)` (lib/api.ts).
- `PUT /admin/diagnostics/items/{item_key}/status` body `{status}` → `putAdminDiagItemStatus(itemKey, status)`; 무효 전이 409는 ApiError로 받아 상세 패널 인라인 에러 표시.
- 타입: `AdminDiagnosticItem` (lib/types.ts — 비리댁션: options[].correct·explanation_md 포함).

**UI**: 요약 스트립(상태 4칩 카운트 + 전체 + 6유형 커버리지 — TYPE_STYLE 재사용), 필터 바(상태·유형 셀렉트 + q 디바운스 300ms 서버사이드), 헤어라인 목록 테이블(item_key 모노·유형/난이도/상태 칩·gap_tag·수정일), 행 클릭 → 하단 확장 상세(stem/선택지/해설 MarkdownKatex, stimulus 크림 pre, 정답 그린 ✓+보더, concept_tags·binds_lesson·content_version 메타), 상태 전이 버튼은 유효 전이만(draft→검수요청 / in_review→승인·반려 / approved→발행·반려 / published→회수 confirm). 전이 성공 시 items+allItems 로컬 패치로 목록·카운트 즉시 반영.

**mock/api 분기**: mock(DATA_SOURCE=mock)은 diag-core-v1 뱅크 사상(read-only, status=published 고정, 정답·해설 포함) — 전이 버튼 비활성 + "API 모드에서 사용 가능" 캡션. **mock 모드 /admin 정책 변경**: 기존 "콘솔 미제공" 안내 카드 → 읽기 전용 콘솔 렌더(상단바 배지 "mock · 읽기 전용"). api 모드 역할 가드(instructor/org_admin/super_admin)는 기존 그대로.

**검증**: `npx tsc --noEmit`·`npm run build` 통과. 신규 라우트 없음(/admin 내 뷰) — qa-integration은 mock 정책 변경분과 admin diagnostics 경계면 확인 요망.

## 2026-07-20 — static_output 렌더 가시성 개선 (CellOutput 공용화)

**배경**: 사용자 피드백 "출력이 실제 출력처럼 안 보이고 선이 얇다". 출력 렌더가 CodeIllustration/StudyView/OutputPanel 3벌 중복(라벨 11px vs 12px 불일치 포함).

**변경**:
- 신규 `components/notebook/CellOutput.tsx` — static_output 공용 렌더러. `attached`(기본): 코드 셀 프레임 하단 섹션(border-t 구분선), `standalone`: 문제 풀기용 단독 프레임. 라벨 12px/600 + 상태 점(success/danger — 상태 점만 원형 허용), 출력 텍스트 text-ink, 표면 `bg-code-inline`(#EBECED), 에러는 err-surface/err-border 유지.
- 코드+출력 = 한 실행 단위: CodeIllustration·StudyView의 코드 박스와 출력을 `rounded-md border-muted(#9B9A97) bg-surface-code` 단일 프레임으로 통합(주피터 In/Out 구조). 헤어라인 → 잉크 톤(ink-muted) 1px 승격.
- CodeSkeleton(문제 풀기 코드 캔버스) 테두리도 border-muted로 통일. OutputPanel은 reveal 로직만 유지하고 CellOutput(standalone)에 위임 — reveal placeholder는 border-dashed border-faint로 강화.

**검증**: tsc·roundtrip-check 0 회귀. Playwright(chrome)로 3노출면 실렌더 확인 — 개념 code 블록(math.optimization s/1, mock), 코드 학습·에러 트레이스백(cv s/1·s/4), 문제 풀기 standalone(easy 즉시 공개). 신규 라우트 없음.

## 2026-07-20 — 학습 페이지 레이아웃 3축 개선(전폭 2단 · TOC 오버레이 · 리사이저블 스플리터)

**변경 파일**: `components/lesson/ResizableSplit.tsx`(신규 공용), `LessonView.tsx`, `SectionView.tsx`, `CurriculumToc.tsx`, `next.config.ts`(NEXT_DIST_DIR 오버라이드).

1. **전폭 2단**: LessonView 2단 분기·SectionView hasPractice 분기의 `mx-auto max-w-[1280px]` 캡 제거 → `w-full px-5`(우측 SideRail 60px는 앱 셸 pr 유지). 2단 모드 헤더도 `px-5`로 본문과 좌측 정렬 일치. **개념 전용 단일 컬럼은 기존 820/860px 읽기 폭 그대로**(수학 트랙 회귀 0). 페인 내부에 읽기 폭 캡(좌 개념 860px·우 실습 980px, mx-auto) — 전폭에서 산문 행 길이 폭주 방지(design.md 학습 측정폭 기준).
2. **TOC 오버레이 통일**: `xl:pl-[var(--toc-w)]` 본문 push 제거, 전 구간 스크림+fixed 드로어(스크림 `xl:hidden` 제거). 열림 상태 localStorage 복원(OPEN_KEY) 폐지 — 오버레이는 항상 닫힘 시작. ESC 닫기 추가(스크림 클릭과 동일). 너비 드래그·WIDTH_KEY는 유지.
3. **ResizableSplit(공용)**: lg+ 가운데 핸들(세로 헤어라인, 호버/드래그 시 app blue=--color-primary 힌트, pill 없음). flex-basis %(CSS 변수 --split) 방식이라 양 페인 lg:sticky+독립 스크롤과 공존. 한계 30~70% 클램프, 더블클릭 50:50, localStorage `ssenbai:lesson-split` 공유(레슨/섹션 페이지 동일 키), role="separator"+aria-valuenow+좌우 화살표 2%씩. lg 미만 세로 스택에서는 핸들 숨김.

**검증**: tsc·roundtrip 0 회귀. Playwright 20항목 전부 PASS(cv s/1·레슨 전폭+스플리터, 드래그 클램프/리셋/새로고침 유지, TOC 오버레이·ESC·스크림, math 단일 컬럼 유지, lg 미만 핸들 숨김). 콘솔 에러 0(기존 VisualizationFrame srcDoc 하이드레이션 경고 1건은 선재 — `typeof window` 분기, 본 변경과 무관). 신규 라우트 없음.

## 2026-07-20 — 실습 존 주피터 워크스페이스 재구성(데스크+시트 · In/Out 거터 · 리사이즈 그래버)

**변경 파일**: `components/notebook/NotebookDesk.tsx`(신규), `StudyView.tsx`, `CellOutput.tsx`, `OutputPanel.tsx`, `ProblemView.tsx`, `lesson/LessonView.tsx`, `lesson/SectionView.tsx`, `lesson/ResizableSplit.tsx`, `app/globals.css`(토큰 3종).

1. **존 분리 — 회색 데스크 + 흰 노트북 시트**: 우측 실습 페인 전체를 `NotebookDesk`로 감쌈 — 데스크 `--color-desk`(#EBECED, 신규 토큰·code-inline 계열) 위에 흰 시트(rounded-lg + shadow-card = 1px 링+얕은 그림자). 크림(canvas-soft)은 코드 표면(surface-code)과 겹쳐 분리감이 죽어 배제. 데스크는 스크롤 컨테이너 유일 자식 + `lg:min-h-[calc(100vh-32px)]`(페인 max-h와 동일)로 시트가 짧아도 끊기지 않음. 적용: LessonView(PracticePane)·SectionView(SectionPractice — 접힘 "이전 단계 보기" 포함 시트 안). 좌측 개념 페인·수학 단일 컬럼은 무변경.
2. **주피터 셀 문법(StudyView)**: `In [n]:` 거터(우정렬 mono 11.5px/600, `--color-jup-in` #0B6E99 네이비) + 코드 박스(rounded-md border-muted bg-surface-code 유지), `Out[n]:` 거터 신설(`--color-jup-out` #D9730D 적갈). 마크다운 셀은 박스 제거 → 시트 위 산문(pl-[68px] 거터 정렬). In/Out 번호 연속(inCounter 유지). ProblemView 마크다운도 산문화, BlockCell 프레임·팔레트·거터 상호작용은 기존 유지.
3. **CellOutput variant API**: `standalone` bool → `variant: "attached"|"standalone"|"jupyter"`. jupyter+비에러 = 맨 `<pre>`(프레임·라벨 없음 — Out 거터가 출력임을 말하므로 "출력 (stdout)" 라벨은 중복이라 제거, 주피터 관례), 에러만 상태 점+라벨 유지한 err 프레임. attached(개념 CodeIllustration)·standalone(OutputPanel) 렌더는 종전과 동일.
4. **리사이즈 그래버**: ResizableSplit 디바이더 세로 중앙에 상시 그래버 마크(h-12 w-[5px] rounded-full — 스크롤바 썸 시각 언어) — 평시 dot-idle(#C4C3C0) → 호버 muted → 드래그/포커스 app blue. 기존 클램프·더블클릭·저장·키보드·col-resize 동작 불변.

**검증**: tsc·roundtrip 0 회귀. Playwright 실렌더 — cv s/1(데스크+시트·In/Out 거터·그래버·호버 블루), s/4(에러 트레이스백 Out[n] 거터+err 프레임 정상), 레슨 페이지 문제 풀기 모드 동일 구조, math.optimization s/1(mock :3100 별도 distDir → 검증 후 종료) 단일 컬럼 회귀 0. 콘솔 에러 0(레슨 페이지 VisualizationFrame srcDoc 하이드레이션 경고 1건은 선재·기지). :3000 api 서버는 미변경 유지. 신규 라우트 없음 — qa-integration은 CellOutput variant 계약(3 소비처)·NotebookDesk 래핑 경계 확인 요망.

## 2026-07-20 — 주피터 워크스페이스 사용자 피드백 5건 보완

**변경 파일**: `notebook/NotebookDesk.tsx`(header 슬롯), `PracticePane.tsx`(데스크 조립 이관+prelude), `SectionPractice.tsx`, `StudyView.tsx`, `CellOutput.tsx`, `CodeSkeleton.tsx`, `OutputPanel.tsx`, `BlockCell.tsx`, `BlockPalette.tsx`, `ProblemView.tsx`, `lesson/LessonView.tsx`, `lesson/SectionView.tsx`, `lesson/ResizableSplit.tsx`, `concept/CodeIllustration.tsx`.

1. **곡률 축소**: 시트·데스크·코드 셀 박스·출력 프레임(standalone)·CodeSkeleton·BlockCell 프레임·팔레트·"이전 단계 보기" 접힘 블록 전부 `rounded-slot`(3px)로 통일(주피터의 각진 감각 — 4px보다 3px 선택). CellOutput attached는 프레임 3px − border 1px = `rounded-b-[2px]`.
2. **헤더 문구**: PracticePane study 모드 라벨 "실습 · 코드 학습" → "코드로 이해하기"(문제 풀기 모드는 "실습 · 문제 풀기" 유지). HomeV2·MLSectionPreview의 동일 문자열은 별도 정적 화면이라 범위 외(무변경).
3. **상단 흰 띠 제거 — 구조 재편**: 페인 헤더를 시트 안(bg-canvas sticky)에서 **데스크 위로 이동** — NotebookDesk에 `header` 슬롯(sticky top-0 bg-desk) 신설, 헤더가 모드 상태에 의존하므로 데스크+시트 조립을 PracticePane으로 이관(LessonView·SectionView의 NotebookDesk 래핑 제거, SectionPractice는 접힘 컨텍스트를 `prelude` prop으로 시트 안에 전달). SectionView 우측 페인 `mt-7` 제거로 데스크가 페인 상단부터 시작. 스크롤 시 헤더가 회색 위에 고정 — 흰 띠 0(스크린샷 확인).
4. **리사이즈 거터 재구성**: 1px 라인+dot-idle 그래버(안 보인다는 피드백) → **가시적 거터 밴드 12px(bg-desk, mx-1 흰 갭으로 윤곽)** + 중앙 그래버 바 5×48px 상시 `bg-muted`(#9B9A97), 호버/드래그/포커스 app blue. 드래그 중 거터는 accent-surface. 클램프·더블클릭·localStorage·키보드·aria 불변. 확대 스크린샷으로 그래버 상시 가시 확인(computed bg rgb(155,154,151) 실측).
5. **개념 code 블록 미니 주피터**: CodeIllustration을 hairline 카드 → "회색 데스크(rounded-slot bg-desk) + 흰 시트(shadow-card)" 소형 워크스페이스로 재구성, 시트 안은 우측과 같은 셀 문법(잉크 테두리 코드 박스 + attached 출력). **In/Out 거터는 생략** — (a) 개념 예시는 세션 실행 순서가 없어 In[n] 번호 시맨틱 불성립·빈 프롬프트는 "실행 대기" 오독 여지, (b) 좁은 개념 페인에서 60px 거터가 가독폭 잠식. explanation_md는 시트 밖 흰 종이(개념 산문이므로). LockBadge·EditableMarkdown·DictHintBadge 경로 보존. visual·formula·text 블록 무변경.

**검증**: `npx tsc --noEmit`·`node scripts/roundtrip-check.mjs` PASS(회귀 0). Playwright — cv s/1(top·페인 스크롤 sticky·호버 블루·문제 풀기 모드), s/2(prelude 시트 안), s/4(에러 Out 거터+err 프레임), 레슨 페이지 문제 풀기, math.optimization s/1(mock :3100 별도 distDir `.next-mock` → 검증 후 서버 종료·디렉터리 삭제; 데스크 radius 3px·separator 0=단일 컬럼 회귀 0). 콘솔 에러 0(선재 viz iframe 하이드레이션 경고 1건 기지). :3000 api dev 서버 무변경 유지.

## 2026-07-20 — 주피터 워크스페이스 사용자 피드백 4건 재보완

**변경 파일**: `notebook/NotebookDesk.tsx`(header 슬롯 제거), `notebook/PracticePane.tsx`(헤더 시트 안 이동), `concept/CodeIllustration.tsx`(빈 거터+해설 재결합), `lesson/ResizableSplit.tsx`(9px 도트 그립 핸들), `lesson/LessonView.tsx`·`lesson/SectionView.tsx`(주석 정리만).

1. **모드 헤더 시트 안 이동**: NotebookDesk header 슬롯 폐지 → PracticePane이 h2("코드로 이해하기"/"실습 · 문제 풀기")를 시트 첫 요소로 렌더. **sticky 안 함** — 시트 안 sticky 흰 바는 스크롤 시 회색 데스크 위 "흰 띠"로 재발하는 구조라, 노트북 문서 제목처럼 함께 스크롤. 데스크 상단 회색 채움은 NotebookDesk 패딩 유지(스크롤 스크린샷으로 흰 띠 0 확인).
2. **개념 code 블록 해설 재결합**: explanation_md를 시트 안 코드+출력 아래 hairline 구분선 뒤로 복귀(코드-해설 한 묶음, 사용자 결정). EditableMarkdown·LockBadge 경로 보존.
3. **개념 code 블록 빈 거터**: `In [ ]:`/`Out[ ]:`(번호 공란) 거터 신설 — 색·폰트 우측 StudyView와 동일(--color-jup-in/out, mono 11.5px 우정렬). 거터 폭 60→**50px** 소폭 축소(공란 프롬프트는 7자 고정 ≈48px + 개념 페인이 좁음 — 한 줄 렌더 실측 확인). 출력은 CellOutput jupyter variant(우측과 동일 문법).
4. **리사이즈 핸들 레퍼런스 스펙**: 12px bg-desk 밴드+그래버 바 → **9px 스트립 + 중앙 2열×4행 3px 도트 그립(⋮⋮) 상시 표시**. 평시 스트립 투명(도트 muted), 호버·포커스·**드래그 중 --color-accent-surface(#DDEBF1)** 틴트(신규 hex 0). 드래그 범위 30~**68%**(MAX_RATIO 0.68 — 저장값 0.68 초과분은 로드 시 기본 50%로 폴백), col-resize·더블클릭 리셋·전역 커서/선택 방지·키보드·localStorage 불변.

**검증**: tsc·roundtrip PASS(회귀 0). Playwright — cv s/1(시트 내 헤더 DOM firstChild+bg-canvas, 도트 그립 확대 가시, 스크롤 상태 흰 띠 0, 드래그 중 computed bg rgb(221,235,241) 실측, 클램프 30/68·더블클릭 50·핸들 폭 9px 실측), s/2(prelude+헤더 시트 안 공존), 레슨 페이지 문제 풀기 회귀(h2·BlockCell·에러 트레이스백 정상), math.optimization s/1(mock :3100 `.next-mock` → 종료·삭제; separator 0=단일 컬럼 회귀 0, In[ ]/Out[ ] 각 1·색 실측 rgb(11,110,153)/rgb(217,115,13)·한 줄 렌더·해설 시트 안 결합). 참고: 거터 computed font-weight 500은 선재 `:where(.font-mono)` 전역 규칙(unlayered)이 유틸리티를 이기는 리포 공통 현상 — 좌우 동일 적용이라 통일성 충족. 콘솔 에러: cv s/1·math 0, s/2·레슨 각 1건(선재 viz srcDoc 하이드레이션 경고, 기지). :3000 api dev 서버 무변경.

## 2026-07-20 — 리사이즈 핸들 레퍼런스 이미지 스펙 재개선(밴드+∥ 그립+뷰포트 추종)

**변경 파일**: `lesson/ResizableSplit.tsx` 단일.

1. **스트립 밴드화**: 투명 스트립 → **bg-surface-muted(#F7F6F3) + 좌우 1px border-border-input(#D3D1CB)**. 색 근거: 스트립은 좌 흰 종이(#FFF)·우 회색 데스크(#EBECED) 둘 다와 구분돼야 함 — surface-muted가 그 사이 warm 중간 톤. 테두리는 hairline(#E9E9E7)이 데스크 #EBECED와 delta ~2로 우측 융합 → 기존 회색 border 토큰 중 양쪽과 뚜렷한 border-input 채택(신규 hex 0). 호버·포커스·드래그 틴트 accent-surface(#DDEBF1)는 유지(밴드 위에 덮임).
2. **그립 ∥**: 2열×4행 도트(⋮⋮) → **세로 줄 2개(각 2×28px, 간격 3px)**, 평시 muted(#9B9A97)·호버/드래그/포커스 secondary(#787774). 9px − border 2px = 내폭 7px에 2+3+2 정합.
3. **그립 뷰포트 추종**: absolute 스트립 중앙 고정(긴 페이지에서 스크롤 시 화면 이탈) → **`sticky top:calc(50vh - 14px)`** — 그립이 항상 뷰포트 세로 중앙을 따라오고 스트립 상·하단에서는 sticky 한계로 스트립 안에 머문다. 스트립 자체는 self-stretch 전체 높이 유지. 드래그 30~68% 클램프·더블클릭 50 리셋·col-resize·전역 커서/선택 방지·키보드·localStorage 전부 불변.

**검증**: tsc·roundtrip PASS. Playwright cv s/1 — computed 실측 bg rgb(247,246,243)·border 1px rgb(211,209,203)×2·폭 9px, 그립 span 2개(2×28px, position sticky top 436px), 스크롤 0/50%/최하단 3지점 그립 centerY=450px(뷰포트 중앙) 유지 스크린샷, 드래그 50→37·드래그 중 bg 블루 틴트·좌단 클램프 30·더블클릭 50·localStorage 0.5 회귀 확인. 레슨 페이지 3지점 동일 PASS. 콘솔 에러 0. :3000 dev 서버(8000 정본) 무변경.

## 2026-07-29 — 노트북 셀 typed output 렌더러(표·그림) + error 오탐 교정

정본: `_workspace/contracts/notebook-cell-outputs.md`(tech-lead). 이 슬라이스의 frontend 항목은 계약 §7.4.

**변경 파일**: `lib/types.ts`, `lib/verify.ts`, `lib/outputs.ts`(신규), `notebook/CellOutput.tsx`, `notebook/OutputPanel.tsx`, `notebook/BlockCell.tsx`, `notebook/StudyView.tsx`, `notebook/PracticePane.tsx`, `concept/CodeIllustration.tsx`.

1. **하위호환 seam 단일화** — `lib/verify.ts::resolveOutputs(variant, intentionalError)` 신규 export.
   `outputs`가 있으면 그대로, 없고 `static_output`이 비어있지 않으면 `[{type: classifyOutput(...), text}]`,
   둘 다 없으면 `[]`. **`outputs: []`(빈 배열)는 레거시 폴백으로 떨어진다**(계약 §3 의사코드 `length > 0`).
   렌더러(CellOutput/OutputPanel)는 문자열 `static_output`을 더 이상 직접 읽지 않는다 — 분기가 두 곳이 되면
   typed 도입 후 레거시 경로만 조용히 갈라지기 때문.
2. **`classifyOutput` 반환 축소 → `"stream" | "error"`**(계약 §6.3).
   - `chart` 분기 폐기: placeholder 문장(`[matplotlib figure] …`)에 "출력 (차트)" 라벨을 붙이는 것이
     유일한 효과였다. 이제 정직한 stream 평문으로 떨어지고 `image` 전환 대상으로 남는다(6변형).
   - 파이프 표 휴리스틱 폐기: 렌더가 어차피 `<pre>`라 라벨만 틀렸다(5변형, 시각 변화 0).
   - `error` 오탐 차단: **엔진(`engine/app/matcher.py::_ERROR_LINE`)과 문자 단위 동일**한 판정.
     `intentional_error` ∨ `"Traceback (most recent call last)"` 포함 ∨
     `/^\s*[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception|Warning):/m`.
     **콜론 뒤 후행 공백 없음**(메시지 없는 예외 `"ValueError:"`에서 엔진과 갈리므로) ·
     **대소문자 구분**(`toLowerCase()` 선처리 폐기가 오탐 차단의 핵심 — `max error:`가 매칭되지 않는 이유).
     실측: `_workspace/content` 1037변형에서 error 113 → 75(오탐 38 해소), `frontend/src/content` 1113변형에서
     123 → 75. 남는 12건 중 9건(3셀 × 3난이도)은 `intentional_error=false`지만 첫 줄이 진짜 예외 메시지인
     **정탐**(`programming/dev-env-and-git#nb-http-4` 등) — 붉은 프레임 유지가 의도.
3. **`CellOutput` 입력 교체**: `output: string` → `items: CellOutputItem[]` (+ `lessonId?`).
   `intentionalError` prop 제거(판정은 이미 resolveOutputs에서 끝났다). 원소를 순서대로 렌더하며
   블록 흐름 + `space-y`로 쌓는다 — flex column은 자식 `min-width:auto` 때문에 `<pre>`·표의 자체
   가로 스크롤이 부모를 밀어버린다.
   - 프레임 착색은 **전 원소가 error일 때만** — 혼합(stdout 뒤 트레이스백)은 중립 프레임에 두고
     트레이스백 텍스트만 붉게(주피터와 동일). `jupyter` variant는 원소 단위로 갈라 error만 err 프레임.
   - 라벨: 단일 타입이면 그 타입 라벨(`출력 (표)`/`출력 (그림)` 추가), 섞이면 `출력`.
4. **표 렌더**: 진짜 `<table>`. 흰 종이(`bg-canvas`) + hairline 테두리 + `rounded-slot`(3px) —
   평문 stdout(회색 터미널 밴드)과 문서형 출력(DataFrame)의 직무를 분리한다. thead는 cream + 1px ink
   underline, 행 구분은 hairline. **열 전체가 숫자일 때만** `tabular-nums` 우측 정렬(자리수가 눈으로 맞는다).
   index 열은 muted + 우측 hairline. `dtypes`/`caption`은 표 아래 11.5px muted 한 줄, `truncated`는
   마지막 행에 `… 전체 N rows`. 래퍼는 `w-fit max-w-full overflow-x-auto` — **가로 넘침은 표 자신 안에서만**
   (420px 뷰포트 실측: wrapper scrollWidth 449 > clientWidth 340인데 page scrollWidth == innerWidth 420).
   `null` → `—`, `true/false` → `True/False`(출력 주체가 파이썬).
5. **이미지 렌더**: `<img width height loading="lazy" decoding="async">` + 흰 매트 + hairline 프레임.
   width/height 속성으로 레이아웃 박스를 예약해 CLS 0. **다크 테마에서도 반전하지 않는다**(계약 §5.2 —
   `facecolor="white"`로 구워진 자산이고 "학습자의 주피터가 만들 그림"이 약속). `caption`은 `<figcaption>`.
   경로는 `lib/outputs.ts::outputAssetUrl(lessonId, src)` — base는 문서 필드가 아니라 `lessonId`에서 파생
   (`ml.problem-design` → `/content/ml/problem-design/outputs`, `vizAssetBaseUrl`와 동일 규약).
   해석 불가(레슨 id 부재·`..`·절대경로)면 깨진 `<img>` 대신 `alt` 텍스트로 폴백.
6. **`OutputPanel` 공개 게이트**: "출력 있음" 판정을 `items.length > 0`으로 교체하고,
   **공개 전에는 `items`를 자식에 넘기지 않는다** — `<img>`가 DOM에 나가면 정답 그림이 미리 로드된다(D7).
   기밀 경계는 아니다(`full_solution`은 이미 클라이언트에 있다).
7. **prop 배선**: `PracticePane → StudyView(lessonId)`, `ProblemView → BlockCell(notebookId)` →
   `OutputPanel(lessonId)`. `notebookId`는 이미 `"{track}.{slug}"` 레슨 키다.
   `CodeIllustration`은 개념 스키마(`static_output` 문자열만)를 그대로 두고 resolveOutputs 레거시 분기를 탄다.

**검증**: `npm run build` PASS(lint+tsc 포함). 임시 재현 페이지 `/preview/outputs-demo`로 stream/table/image
+ 레거시 문자열 + 빈 출력 + 공개 게이트를 나란히 렌더해 스크린샷 확인 후 **페이지·임시 자산 삭제**.
오탐 교정 전/후 좌우 비교 스크린샷(붉은 err 프레임 → 중립 stdout 프레임) 확보, 정탐 2건은 err 유지 확인.
공개 게이트 섹션 `<img>` 개수 0 실측. `/lessons/cv.image-classifier-cnn` 실렌더 회귀 확인
(`[matplotlib figure]` placeholder가 라벨 없는 평문 stream으로 정직하게 렌더).

**미착수(내 범위 밖 — 리더 확인 필요)**: 계약 §7.5 `scripts/sync-viz-assets.py`의 `outputs/` 복사 분기.
현재 `outputs/`를 가진 레슨이 0개라 즉시 영향은 없지만, 콘텐츠 저자가 첫 이미지를 커밋하는 순간
`frontend/public/`에 복사되지 않아 404가 된다.

**콘텐츠 저작 제약(저자 통지 필요)**:
- `image.src`는 `{lesson}/outputs/` 기준 상대 경로(`cell-sample-plot/pytorch-1.webp`), `.webp|.png`만.
  `..`·절대경로·`^[A-Za-z0-9][A-Za-z0-9._/-]*$` 위반은 렌더러가 그림 대신 alt로 폴백한다.
- `alt` **필수**(빈 문자열 금지 — 래스터의 유일한 텍스트 대체물). 기존 `[matplotlib figure] …` 서술문을 승계.
- `width`/`height`는 **실제 파일 픽셀과 일치**해야 한다(레이아웃 박스 예약값이라 틀리면 CLS가 생긴다).
- `table.rows`의 각 행 길이 == `columns.length`, `index` 길이 == `rows` 길이, `dtypes` 길이 == `columns` 길이.
  셀 값은 JSON 원시형만. `null`은 `—`로, `true/false`는 `True/False`로 렌더된다.
- 선택 필드는 값이 없으면 **키 자체를 생략**한다(`null` 금지).
- `outputs`는 있으면 길이 1 이상. 출력 없는 셀은 `outputs`를 두지 않고 `static_output: ""`로 남긴다.

## 2026-08-02 — Tech News MVP v2 UI/UX 정합 개선

`app/news/page.tsx`, `app/news/loading.tsx`, `app/news/error.tsx`, `components/news/NewsGrid.tsx`, `components/news/WeekNavigator.tsx`를 플랫폼 정본 `design.md`의 Paper & Ink 문법으로 재설계했습니다.

- 상단은 `AI 관련 TECH 뉴스` 제목과 한 줄 설명만 남겨 간결하게 정리했습니다.
- 최신 뉴스 위에 `7월 1주`~`7월 5주` 앵커 내비게이션을 추가했습니다. 모든 주차를 그대로 렌더하며 현재 읽는 주차만 표시하므로 카테고리 필터 계약과 충돌하지 않습니다.
- 주차별 기간/건수 헤더, 2열→모바일 1열 헤어라인 카드, 중립 3px 태그, 번호형 3줄 TLDR, 텍스트형 원문 링크로 시각 위계와 스캔 속도를 개선했습니다.
- 카드 그림자와 반복 채움 CTA를 제거하고, 카드 8px·hairline 1px·shadow none·링크 app-accent라는 플랫폼 토큰 역할을 유지했습니다.
- API/공개 계약은 불변입니다: 5주·50건, 주차 내 rank ASC, tags→title→tldr→source/date→original_url, 필터 없음, 외부 링크 보안 속성 유지.
- 검증: `npm run check` PASS, `npm run build` PASS, production `/news` 및 `/news` API HTTP 200. 브라우저 DOM 주차 링크 5개·섹션 5개·50카드·150 TLDR·50 원문 링크·필터 0·가로 overflow 0. `7월 1주`/`7월 5주` 이동 시 hash·현재 위치·128px scroll offset을 확인했습니다.

## F-PAPER-001 — Paper 경향 학습자 화면 (2026-08-02)

- 신규 `/papers` 동적 라우트와 `loading.tsx`·`error.tsx`. 기본 조회는 최신 published 주간 이슈다.
- 주간은 정확히 5편을 뉴스형 반응형 1/2/3열 카드로, 월간·연간은 `period_rank ASC` 순위 목록으로 렌더한다.
  TL;DR 3~5개, 한국어 날짜, 원문·라이선스 링크, 주간 선정 이유 또는 인용·학회·영향력·편집 점수와 순위 이유를 표시한다.
- 기간·연도·월·주차·페이지는 URL query가 상태 원천이다. 최신 연도는 아직 발행 가능한 최신 월/주차까지만 노출하고,
  월간·연간은 20개 단위 페이지 이동 시 `ranking_version`을 보존한다.
- `lib/types.ts`는 `paper-trends.v1` snake_case 계약을 미러링하고, `lib/api.ts`는 모든 필드·HTTPS 원문·TL;DR 길이·기간별
  nullability·정렬/페이지 불변식을 런타임 검증한다. API wire는 단일 response, mock은
  `paper-trends-fixture.v1.responses[]` 컨테이너이며 동일 검증기를 통과한다.
- GlobalNav·SideRail·SubNav에 `Paper 경향` 진입점을 추가했다. 외부 링크는 모두 새 창+`noopener noreferrer`, 페이지 조작은
  44px 이상 타깃·`aria-pressed`·focus ring을 제공한다. 자체 요약/원문 비복제/이용조건 확인 안내를 화면 하단에 둔다.
- 검증: `tsc --noEmit` PASS, `npm run build` PASS(`/papers` dynamic route), 주간·월간·연간·`/news` HTTP 200.
  브라우저 검수에서 1024px=3열, 768px=2열, 300px=1열, 전 구간 horizontal overflow 0, control 최소 높이 44px,
  외부 링크 정책 100%, 콘솔 오류 0을 확인했다.

### 2026-08-02 후속 — 한글 제목·구체적 4단 TLDR·주차 캘린더

- `title_ko`를 원제와 함께 표시하며 목록·열람 패널 모두 한글 제목을 먼저 둡니다.
- TLDR을 `[문제와 배경, 핵심 접근, 실험과 결과, 의미와 활용]`의 정확히 4단으로 렌더합니다.
  불릿 한 문장 나열 대신 라벨이 붙은 연결 문단으로 읽게 했습니다.
- learner UI에서 주간/기간 숫자 순번, `n위`, 인용·출판처·영향력·편집·종합 점수 배지를 제거했습니다.
  내부 rank/basis는 선정 재현성과 버전 호환을 위해 wire에 유지하고 텍스트 `선정 맥락`만 노출합니다.
- 주간 연도/주차 select를 월간 달력으로 교체했습니다. 월 이동, 월~일 날짜, 주 단위 행 선택,
  선택 주 강조, 2026-W01 이전·최신 이슈 이후 비활성화를 제공합니다.
- `월간 순위/연간 순위`는 `월간 모아보기/연간 모아보기`로 바꿔 편향 없는 기간 탐색 의미를 드러냅니다.
- 검증: Next.js 15.5.19 production build PASS, fixture 75응답 compile/check PASS, localhost week/month 200,
  한글·원제 동시 노출과 4단 TLDR·캘린더 문구 확인, 공개 순위·점수 문구 0건.

## 2026-08-02 — Tech 뉴스 × Paper 경향 UI 통합

- 대상 브랜치: `codex/paper-trends-design-v2`.
- `/news`를 Paper 경향의 `기간 선택 → 왼쪽 목록 → 오른쪽 sticky 열람 패널` 구조로 통일했습니다.
- 상단은 `AI 관련 TECH 뉴스`와 한 줄 설명만 유지하고, `7월 1주`~`7월 5주` 선택 타일을 Paper 주차 컨트롤과 같은 68px·3px·hairline 문법으로 구성했습니다.
- 초기 통합은 왼쪽 rank 1~10 뉴스 행과 오른쪽 중립 태그·출처/날짜·3줄 TL;DR·읽기 안내·공식 원문 CTA로 구성했습니다. 카테고리 필터·난이도·연관 레슨은 news.v2 공개 계약에서 제외했습니다. 아래 후속에서 TL;DR·스크롤 UX를 갱신했습니다.
- 홈 뉴스 3건도 news.v2의 `tags/tldr/source_name/source_published_at`으로 전환해 동일 데이터 계약을 사용합니다.
- 로딩·오류·빈 상태와 출처/권리 안내를 같은 Paper & Ink 표면·헤어라인·타입 위계로 맞췄습니다.
- 검증: `npx tsc --noEmit --incremental false` PASS, `npm run build` PASS, localhost:3011 `/news`·`/papers` HTTP 200. 브라우저에서 5주 선택, 주차별 10행, 행 선택 시 3개 TL;DR과 안전한 원문 링크, 기본/390px 가로 overflow 0을 확인했습니다.

### 2026-08-02 후속 — 독립 목록 스크롤·3~5개 핵심 포인트

- 데스크톱 왼쪽 뉴스 목록에 viewport 기준 최대 높이와 독립 `overflow-y:auto`를 적용했습니다. 목록 자체에 region label과 `tabIndex=0`을 부여해 키보드 포커스 후 스크롤할 수 있고, 상단의 `뉴스 10건 / 목록 안에서 스크롤` 안내는 목록 안에 sticky로 유지됩니다. 모바일은 기존 페이지 스크롤을 사용합니다.
- 오른쪽 패널의 `읽기 안내` 상자를 제거하고 TL;DR 제목 옆에 현재 `핵심 포인트 n개`를 표시합니다.
- `NewsTldr`와 API 경계 검증을 정확히 3개에서 3~5개로 확장했습니다. 최신 7월 5주 10건은 공식 출처의 기존 사실 범위 안에서 4개 포인트로 보강했고, 과거 40건의 3개 요약도 호환됩니다.
- 검증: fixture 50건/5주, TL;DR 3개 40건+4개 10건, 각 문장 120자 이하. TypeScript와 production build PASS. localhost:3011 `/news`·`/papers` HTTP 200. 브라우저 1280×720에서 목록 `clientHeight=590`, `scrollHeight=1353`, `overflow-y=auto`, 문서 가로 overflow 0, 최신 4개/과거 3개 전환과 `읽기 안내` 0건을 확인했습니다.
