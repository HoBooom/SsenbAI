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
