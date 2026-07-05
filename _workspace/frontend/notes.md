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
- `/curriculum` — tracks × levels × lessons, prerequisite lock badges.
- `/lessons/cv.image-classifier-cnn` — THE core screen (concept left, block notebook right). Other lesson ids render a "준비 중" state (only this lesson has authored content).

## Tech
- Next.js 15 (App Router) + TypeScript, React 19.
- Tailwind v4; design.md tokens encoded as CSS variables in `src/app/globals.css` (`@theme`). Single blue `#0066cc`, 17px body, 8px grid, SF Pro/Inter stack, radii (lg 18px cards, pill CTAs), one product-shadow token.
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
3. **Prerequisite locking uses `MOCK_COMPLETED`** (a hardcoded progress set in `api.ts`) since there's no auth/progress. Tuned so `cv.image-classifier-cnn` is unlocked and some L4 lessons stay locked to demonstrate gating. Real impl: `GET /me/progress`.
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
   sidebar (math/ml/nlp/cv) + chapter rows with progress dots + legend + prerequisite locks;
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
