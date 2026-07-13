/* eslint-disable @next/next/no-img-element */
/**
 * 홈 (Paper & Ink v3 — Claude Design 시안 Home.dc.html 전면 갱신본 충실 이식, 2026-07-13).
 * 진단 중심 재편: 히어로(회전 하이라이트 칩 + 진단 CTA) → 5:5(진단 결과 미리보기 / 로드맵 미니맵)
 * → 학습 페이지 소개(mac 창 개념/실습 목업 — Easy/Master 토글 미렌더: 이중 깊이 폐지)
 * → 문제상황→해결 3카드 → 뉴스(실데이터 getNews 상위 3건, 빈 배열 시 비노출) → 마스코트 CTA 밴드.
 * 컨테이너는 전역 통일(1200px, 2026-07-12 결정). 마케팅 CTA=코랄, 인앱=앱블루.
 */
import Link from "next/link";
import type { NewsCategory, NewsItem } from "@/lib/types";

function SecEyebrow({ children }: { children: React.ReactNode }) {
  return (
    <span className="mb-2.5 block text-center text-[12px] font-semibold uppercase tracking-[1px] text-muted">
      {children}
    </span>
  );
}

/* ═══════════ 히어로 ═══════════ */
function Hero() {
  return (
    <div className="mx-auto max-w-[1200px] px-6 pb-12 pt-[52px] text-center sm:pt-[76px]">
      <h1 className="m-0 mb-[22px] text-[36px] font-bold leading-[1.14] tracking-[-0.8px] text-ink sm:text-[54px] sm:tracking-[-1.2px]">
        AI 엔지니어가 되고 싶은데,
        <br />
        지금{" "}
        <span className="mt-[0.1em] inline-block -rotate-1 rounded-[6px] bg-chip-blue px-[0.35em] py-[0.05em] text-on-dark">
          뭘 모르는지
        </span>{" "}
        알고 있나요?
      </h1>
      <p className="mx-auto mb-7 mt-0 max-w-[600px] text-[17px] leading-[1.6] text-ink">
        SsenbAI는 수학·모델·코드·실무 사례를 연결해 부족한 개념을 진단하고,
        <br className="hidden sm:block" />
        AI 엔지니어로 성장할 로드맵을 제시합니다.
      </p>
      <div className="flex flex-wrap justify-center gap-3">
        <Link
          href="/diagnosis"
          className="inline-flex items-center justify-center rounded-[4px] bg-coral px-6 py-3.5 text-[16px] font-medium leading-none text-on-dark transition-colors hover:bg-coral-active"
        >
          무료 실력 진단하기
        </Link>
        <Link
          href="/curriculum"
          className="inline-flex items-center justify-center rounded-[4px] border border-border-input bg-canvas px-[23px] py-[13px] text-[16px] font-medium leading-none text-ink transition-colors hover:border-ink"
        >
          AI 엔지니어 로드맵 보기
        </Link>
      </div>
      <p className="mb-0 mt-4 text-[13px] text-muted">8문항 · 약 5분 · 가입 없이 바로 시작</p>
    </div>
  );
}

/* ═══════════ 5:5 — 좌: 진단 결과 미리보기 ═══════════ */
const AREA_ROWS: { label: string; pct: number; weak: boolean }[] = [
  { label: "수학-모델 연결", pct: 55, weak: false },
  { label: "코드 읽기", pct: 60, weak: false },
  { label: "프롬프트 판단", pct: 40, weak: false },
  { label: "데이터·평가 판단", pct: 35, weak: true },
  { label: "실무 파이프라인", pct: 30, weak: true },
  { label: "AI 코드 검증", pct: 28, weak: true },
];

const GAP_CHIPS: { label: string; cls: string }[] = [
  { label: "data leakage", cls: "bg-tag-red-bg text-tag-red-text" },
  { label: "softmax dim", cls: "bg-tag-orange-bg text-tag-orange-text" },
  { label: "불균형 지표", cls: "bg-tag-yellow-bg text-tag-yellow-text" },
  { label: "model.eval()", cls: "bg-tag-red-bg text-tag-red-text" },
  { label: "드리프트 모니터링", cls: "bg-tag-green-bg text-tag-green-text" },
];

const QA_ROWS: { ok: boolean; q: string; note: string }[] = [
  { ok: false, q: "Q3 · GPT 전처리 코드의 위험 찾기", note: "leakage 놓침" },
  { ok: false, q: "Q7 · 평가 점수가 매번 달라지는 원인", note: "model.eval()" },
  { ok: true, q: "Q1 · 행렬 X @ W의 출력 shape 계산", note: "통과" },
];

function DiagnosisCard() {
  return (
    <div className="flex flex-col rounded-[8px] border border-hairline bg-canvas px-[26px] py-[30px]">
      <div className="flex">
        <span className="inline-block rounded-[3px] bg-tag-blue-bg px-2 py-[3px] text-[12px] font-medium leading-[1.2] text-tag-blue-text">
          어디서 시작할지 막막하다면?
        </span>
      </div>
      <h2 className="my-3.5 text-[22px] font-bold tracking-[-0.15px] text-ink">
        내 실력, 무료로 진단하고 빈틈 찾기
      </h2>

      {/* 결과 목업 (시안 수치·문안 그대로 정적 렌더) */}
      <div className="rounded-[6px] border border-hairline px-4 py-3.5">
        <div className="flex items-baseline gap-2.5">
          <span className="text-[30px] font-bold leading-none tracking-[-0.65px] text-ink">
            42%
          </span>
          <span className="text-[12.5px] font-semibold text-ink">AI 엔지니어 준비도</span>
          <span className="ml-auto inline-block rounded-[3px] bg-tag-yellow-bg px-[7px] py-0.5 text-[11px] font-medium leading-[1.2] text-tag-yellow-text">
            기초 연결 단계
          </span>
        </div>
        <span className="mb-3 mt-[9px] block h-[5px] overflow-hidden rounded-[2px] bg-tag-gray-bg">
          <span className="block h-full w-[42%] bg-chip-green" />
        </span>

        {/* 6영역 미니 바 */}
        <div className="flex flex-col gap-[7px] border-t border-hairline pt-[11px]">
          {AREA_ROWS.map((r) => (
            <div key={r.label} className="flex items-center gap-2.5">
              <span className="w-[106px] shrink-0 text-[12px] text-ink">{r.label}</span>
              <span className="h-1 flex-1 overflow-hidden rounded-[2px] bg-tag-gray-bg">
                <span
                  className={`block h-full ${r.weak ? "bg-coral" : "bg-chip-green"}`}
                  style={{ width: `${r.pct}%` }}
                />
              </span>
              <span
                className={`w-[50px] shrink-0 text-right text-[11px] font-semibold ${
                  r.weak ? "text-err" : "text-secondary"
                }`}
              >
                {r.pct}%{r.weak ? " 취약" : ""}
              </span>
            </div>
          ))}
        </div>

        {/* 빈틈 칩 */}
        <div className="mt-[11px] flex flex-wrap gap-1 border-t border-hairline pt-[11px]">
          {GAP_CHIPS.map((c) => (
            <span
              key={c.label}
              className={`inline-block rounded-[3px] px-1.5 py-0.5 text-[11px] font-medium leading-[1.2] ${c.cls}`}
            >
              {c.label}
            </span>
          ))}
        </div>

        {/* 오답/정답 행 */}
        <div className="mt-[11px] flex flex-col gap-[7px] border-t border-hairline pt-[11px]">
          {QA_ROWS.map((r) => (
            <div key={r.q} className="flex items-center gap-2">
              <span
                className={`inline-flex h-4 w-4 shrink-0 items-center justify-center rounded-[3px] text-[10px] font-bold ${
                  r.ok
                    ? "bg-tag-green-bg text-tag-green-text"
                    : "bg-tag-red-bg text-tag-red-text"
                }`}
              >
                {r.ok ? "✓" : "✗"}
              </span>
              <span className="min-w-0 flex-1 overflow-hidden text-ellipsis whitespace-nowrap text-[12px] text-ink">
                {r.q}
              </span>
              <span className="shrink-0 text-[10.5px] text-muted">{r.note}</span>
            </div>
          ))}
        </div>

        {/* 추천 시작점 */}
        <div className="mt-[11px] flex items-center gap-2.5 rounded-[4px] border border-hairline bg-surface-muted px-3 py-[9px]">
          <span className="min-w-0 flex-1 text-[11.5px] leading-[1.45] text-ink">
            <strong>추천 시작점</strong> — 수학 챕터 2 · 행렬곱과 전치
          </span>
          <span className="shrink-0 rounded-[3px] bg-coral px-[9px] py-1.5 text-[10.5px] font-medium leading-none text-on-dark">
            학습 시작
          </span>
        </div>
        <p className="mb-0 mt-2.5 text-[11px] leading-[1.5] text-muted">
          결과를 저장하면 챕터를 마칠 때마다 준비도가 갱신됩니다.
        </p>
      </div>

      <div className="mt-auto pt-6">
        <Link
          href="/diagnosis"
          className="block rounded-[4px] bg-coral py-[13px] text-center text-[15px] font-medium leading-none text-on-dark transition-colors hover:bg-coral-active"
        >
          실력 진단해보기 →
        </Link>
      </div>
    </div>
  );
}

/* ═══════════ 5:5 — 우: 로드맵 미니맵 ═══════════ */
type MiniSubject = { no: number; name: string; dot?: "green" | "blue" };
type MiniStage = {
  title: string;
  sub?: string;
  trend?: boolean;
  badge: "필수" | "선택";
  subjects: MiniSubject[];
};

const MINI_STAGES: MiniStage[] = [
  {
    title: "기초",
    sub: "FOUNDATION",
    badge: "필수",
    subjects: [
      { no: 1, name: "프로그래밍·데이터" },
      { no: 2, name: "수학 for 인공지능", dot: "green" },
    ],
  },
  {
    title: "코어",
    sub: "CORE",
    badge: "필수",
    subjects: [
      { no: 3, name: "머신러닝", dot: "blue" },
      { no: 4, name: "딥러닝" },
    ],
  },
  {
    title: "LLM·에이전트 코어",
    trend: true,
    badge: "필수",
    subjects: [{ no: 5, name: "LLM·에이전트 엔지니어링" }],
  },
  {
    title: "전공 브랜치",
    sub: "BRANCH",
    badge: "선택",
    subjects: [
      { no: 6, name: "비전·멀티모달" },
      { no: 7, name: "생성형 모델링" },
      { no: 8, name: "강화학습" },
      { no: 9, name: "추천·GNN" },
    ],
  },
  {
    title: "수렴",
    sub: "PRODUCTION",
    badge: "필수",
    subjects: [{ no: 10, name: "배포·운영 (MLOps / LLMOps)" }],
  },
];

function SubjectPill({ s }: { s: MiniSubject }) {
  return (
    <div className="flex items-center justify-center gap-[7px] rounded-[4px] border border-hairline px-2 py-[7px]">
      <span className="inline-flex h-[17px] w-[17px] shrink-0 items-center justify-center rounded-[3px] bg-tag-gray-bg text-[10px] font-bold text-tag-gray-text">
        {s.no}
      </span>
      <span className="min-w-0 overflow-hidden text-ellipsis whitespace-nowrap text-[12px] font-bold text-ink">
        {s.name}
      </span>
      {s.dot && (
        <span
          className={`h-1.5 w-1.5 shrink-0 rounded-full ${
            s.dot === "green" ? "bg-tag-green-text" : "bg-primary"
          }`}
        />
      )}
    </div>
  );
}

function RoadmapCard() {
  return (
    <div className="flex flex-col rounded-[8px] border border-hairline bg-canvas px-[26px] py-[30px]">
      <div className="flex">
        <span className="inline-block rounded-[3px] bg-tag-purple-bg px-2 py-[3px] text-[12px] font-medium leading-[1.2] text-tag-purple-text">
          전체 그림이 궁금하다면?
        </span>
      </div>
      <h2 className="my-3.5 text-[22px] font-bold tracking-[-0.15px] text-ink">
        기초부터 운영까지, AI 엔지니어 로드맵
      </h2>
      <div>
        {MINI_STAGES.map((st, i) => (
          <div key={st.title}>
            {i > 0 && (
              <div className="py-1 text-center text-[12px] leading-none text-faint">↓</div>
            )}
            <div className="overflow-hidden rounded-[6px] border border-hairline">
              <div className="flex items-center gap-1.5 border-b border-hairline bg-surface-muted px-[9px] py-[5px]">
                <span className="text-[12px] font-bold text-ink">{st.title}</span>
                {st.sub && (
                  <span className="text-[9.5px] font-semibold tracking-[0.6px] text-faint">
                    {st.sub}
                  </span>
                )}
                {st.trend && (
                  <span className="inline-block rounded-[3px] bg-tag-red-bg px-[7px] py-0.5 text-[10.5px] font-medium leading-[1.2] text-tag-red-text">
                    trend
                  </span>
                )}
                <span
                  className={`ml-auto inline-block rounded-[3px] px-[7px] py-0.5 text-[10.5px] font-medium leading-[1.2] ${
                    st.badge === "필수"
                      ? "bg-tag-blue-bg text-tag-blue-text"
                      : "bg-tag-gray-bg text-tag-gray-text"
                  }`}
                >
                  {st.badge}
                </span>
              </div>
              <div
                className={`gap-[5px] p-1.5 ${
                  st.subjects.length > 1 ? "grid grid-cols-2" : "grid grid-cols-1"
                }`}
              >
                {st.subjects.map((s) => (
                  <SubjectPill key={s.no} s={s} />
                ))}
              </div>
            </div>
          </div>
        ))}
        <p className="mb-0 mt-2.5 text-[11.5px] text-muted">
          <span className="mr-1 inline-block h-1.5 w-1.5 rounded-full bg-tag-green-text" />
          학습 가능 — 수학 · 챕터 2 공부 중
          <span className="ml-2.5 mr-1 inline-block h-1.5 w-1.5 rounded-full bg-primary" />
          미리보기 — 머신러닝 5.3·5.4
        </p>
      </div>
      <div className="mt-auto pt-6">
        <Link
          href="/curriculum"
          className="block rounded-[4px] border border-border-input bg-canvas py-3 text-center text-[15px] font-medium leading-none text-ink transition-colors hover:border-ink"
        >
          AI 엔지니어 로드맵 보기 →
        </Link>
      </div>
    </div>
  );
}

function TwoCards() {
  return (
    <div className="mx-auto grid max-w-[1200px] grid-cols-1 items-stretch gap-4 px-6 pb-24 lg:grid-cols-2">
      <DiagnosisCard />
      <RoadmapCard />
    </div>
  );
}

/* ═══════════ 학습 페이지 소개 (mac 창 목업) ═══════════ */
function WinDots() {
  return (
    <>
      <span className="h-2.5 w-2.5 rounded-full bg-coral" />
      <span className="h-2.5 w-2.5 rounded-full bg-[#F2C94C]" />
      <span className="h-2.5 w-2.5 rounded-full bg-[#27AE60]" />
    </>
  );
}

function LearningIntro() {
  return (
    <div className="mx-auto max-w-[1200px] px-6 pb-24">
      <SecEyebrow>Learning</SecEyebrow>
      <h2 className="m-0 mb-3 text-center text-[28px] font-bold leading-[1.15] tracking-[-0.5px] text-ink sm:text-[36px]">
        개념을 이해하고, 코드로 확인하고, 문제로 점검합니다.
      </h2>
      <p className="mx-auto mb-8 mt-0 max-w-[660px] text-center text-[16px] leading-[1.55] text-ink">
        왜 필요한지 이해한 뒤 코드에서 어떻게 쓰이는지 확인하고, 바로 이어지는 문제로 스스로
        설명하고 판단할 수 있는지 점검합니다. 수학은 AI에서의 역할부터, 모델은 원리·코드·활용
        맥락까지 연결합니다.
      </p>

      <div className="overflow-hidden rounded-[8px] bg-canvas shadow-raised">
        <div className="flex items-center gap-1.5 border-b border-hairline px-3.5 py-2.5">
          <WinDots />
          <span className="ml-2 truncate text-[12px] font-medium text-muted">
            SsenbAI — 머신러닝 · 챕터 5.3 XGBoost의 정규화 — 과적합 제어
          </span>
        </div>
        <div className="flex flex-col md:flex-row">
          {/* 좌: 개념 (44%) — 시안의 Easy/Master 토글은 렌더하지 않음(이중 깊이 폐지) */}
          <div className="shrink-0 border-b border-hairline px-[26px] pb-[26px] pt-[22px] md:w-[44%] md:border-b-0 md:border-r">
            <div className="flex items-center gap-2">
              <span className="text-[12px] font-bold text-ink">개념</span>
            </div>
            <h3 className="mb-2 mt-4 text-[17px] font-bold tracking-[-0.1px] text-ink">
              2. 목적함수에 벌점을 더한다
            </h3>
            <p className="m-0 mb-3.5 text-[13.5px] leading-[1.65] text-ink">
              {
                "XGBoost는 '얼마나 틀렸나(손실)'에 '나무가 얼마나 복잡한가(벌점)'를 더해 최소화합니다. 잎을 하나 늘릴 때마다 벌점 γ를 내야 하므로, 이득이 벌점보다 클 때만 가지를 칩니다."
              }
            </p>
            <div className="mb-3.5 rounded-[4px] border border-hairline bg-surface-muted px-3.5 py-3 text-center">
              <div className="font-serif text-[14.5px] tracking-[0.2px] text-ink">
                Obj = Σ l(yᵢ, ŷᵢ) + γT + ½λ‖w‖²
              </div>
              <p className="mb-0 mt-1.5 text-[11.5px] text-secondary">
                쉽게 말하면 — 틀린 만큼 + 복잡한 만큼, 둘 다 벌점
              </p>
            </div>
            <div className="flex items-baseline gap-2.5 border-b border-hairline px-0.5 py-[7px]">
              <span className="shrink-0 rounded-[3px] border border-hairline bg-surface-muted px-1.5 py-px font-mono text-[11px] text-ink">
                gamma
              </span>
              <span className="text-[12px] leading-[1.5] text-secondary">
                분기 최소 이득 — 이보다 작으면 가지를 안 침
              </span>
            </div>
            <div className="flex items-baseline gap-2.5 px-0.5 py-[7px]">
              <span className="shrink-0 rounded-[3px] border border-hairline bg-surface-muted px-1.5 py-px font-mono text-[11px] text-ink">
                reg_lambda
              </span>
              <span className="text-[12px] leading-[1.5] text-secondary">
                리프 출력값의 L2 — 예측을 보수적으로
              </span>
            </div>
          </div>

          {/* 우: 실습 · 코드 학습 */}
          <div className="min-w-0 flex-1 px-[26px] pb-[26px] pt-[22px]">
            <div className="flex items-center gap-2">
              <span className="text-[12px] font-bold text-ink">실습 · 코드 학습</span>
              <div className="ml-auto flex gap-1">
                <span className="inline-block rounded-[3px] border border-hairline bg-surface-muted px-[9px] py-[5px] text-[10.5px] font-medium leading-none text-muted">
                  sklearn
                </span>
                <span className="inline-block rounded-[3px] border border-primary bg-primary px-[9px] py-[5px] text-[10.5px] font-bold leading-none text-on-dark">
                  XGBoost
                </span>
                <span className="inline-block rounded-[3px] border border-hairline bg-surface-muted px-[9px] py-[5px] text-[10.5px] font-medium leading-none text-muted">
                  LightGBM
                </span>
              </div>
            </div>
            <p className="mb-1.5 mt-4 text-[12.5px] text-secondary">
              <span className="font-mono text-[11px] text-tag-blue-text">In [2]</span> · 규제를
              끈 모델 vs 켠 모델 — train/valid AUC 격차
            </p>
            <div className="overflow-hidden rounded-[4px] border border-hairline">
              <pre className="m-0 overflow-x-auto bg-surface-muted px-3.5 py-3 font-mono text-[12px] leading-[1.7] text-ink">
                {`tight = xgb.XGBClassifier(
    max_depth=4, gamma=1.0,
    reg_lambda=5.0, subsample=0.8)
print('규제 ON :', auc_gap(tight))`}
              </pre>
              <div className="border-t border-hairline">
                <p className="m-0 px-3.5 pt-[7px] text-[10px] font-semibold uppercase tracking-[1px] text-muted">
                  출력
                </p>
                <pre className="m-0 px-3.5 pb-[11px] pt-[3px] font-mono text-[12px] leading-[1.65] text-ink">
                  {`규제 OFF : (1.000, 0.871, gap 0.129)
규제 ON  : (0.941, 0.902, gap 0.039)`}
                </pre>
              </div>
            </div>
            <div className="mt-4 flex items-center gap-2.5 border-t border-hairline pt-3.5">
              <span className="rounded-[3px] bg-primary px-3.5 py-[9px] text-[12.5px] font-medium leading-none text-on-dark">
                문제 풀기
              </span>
              <span className="text-[12px] text-muted">
                빈칸 채우기 1문항 — 이 목차의 핵심 파라미터
              </span>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-6 flex justify-center gap-3">
        <Link
          href="/preview/ml"
          className="inline-flex items-center justify-center rounded-[8px] bg-ink-solid px-5 py-3 text-[15px] font-medium leading-none text-on-dark transition-colors hover:bg-ink"
        >
          커리큘럼 확인하기
        </Link>
      </div>
    </div>
  );
}

/* ═══════════ 문제상황 → 해결 3카드 ═══════════ */
const PROBLEM_CARDS: {
  problemTitle: React.ReactNode;
  problemDesc: string;
  fixTitle: string;
  fixDesc: string;
}[] = [
  {
    problemTitle: (
      <>
        “강의는 다 들었는데,
        <br />
        설명은 못 하겠어요”
      </>
    ),
    problemDesc:
      "완강이 남기는 건 익숙함이지 실력이 아닙니다. 스스로 설명하고 판단할 수 있어야 면접에서도, 실무에서도 내 것입니다.",
    fixTitle: "완강이 아니라, 설명 가능성을 기준으로 학습합니다",
    fixDesc:
      "개념을 읽은 직후 “왜 그런가”를 묻습니다. 답이 막히면 관련 수학·모델·코드 설명으로 되돌아가, 들은 내용을 설명 가능한 지식으로 바꿉니다.",
  },
  {
    problemTitle: (
      <>
        “GPT가 짜준 코드,
        <br />
        돌아가긴 하는데요”
      </>
    ),
    problemDesc:
      "돌아가는 코드와 맞는 코드는 다릅니다. data leakage, 평가 지표, 모드 전환 — 오류는 조용히 지나갑니다. 그걸 잡는 눈이 실력입니다.",
    fixTitle: "AI가 낸 결과를 보고, 다음 질문을 정하는 힘을 기릅니다",
    fixDesc:
      "모델이 돌아간 뒤가 진짜 시작입니다. 성능 차이, 오류 패턴, 데이터 문제를 읽고 “무엇을 확인할지”와 “AI에게 무엇을 다시 시킬지”를 상황형 문제로 연습합니다.",
  },
  {
    problemTitle: (
      <>
        “뭐부터 해야 할지 몰라
        <br />
        기초만 반복해요”
      </>
    ),
    problemDesc:
      "부족한 건 의지가 아니라 시작점입니다. 내가 모르는 것부터 배우면 같은 자리를 맴돌지 않습니다.",
    fixTitle: "처음부터 다시가 아니라, 비어 있는 곳부터 시작합니다",
    fixDesc:
      "나에게 맞는 진단으로 수학·머신러닝·딥러닝·LLM 중 어디가 막혀 있는지 찾고, 지금 이어서 볼 챕터를 좁혀줍니다.",
  },
];

function Problems() {
  return (
    <div className="mx-auto max-w-[1200px] px-6 pb-24">
      <SecEyebrow>Problem</SecEyebrow>
      <h2 className="m-0 mb-3 text-center text-[28px] font-bold leading-[1.15] tracking-[-0.5px] text-ink sm:text-[36px]">
        혹시, 이런 상태 아닌가요?
      </h2>
      <p className="mx-auto mb-9 mt-0 max-w-[560px] text-center text-[16px] leading-[1.55] text-ink">
        SsenbAI는 AI 엔지니어를 준비하는 사람들이 실제로 막히는 세 지점에서 출발했습니다.
      </p>
      <div className="grid grid-cols-1 items-stretch gap-5 md:grid-cols-3">
        {PROBLEM_CARDS.map((c, i) => (
          <div
            key={i}
            className="flex flex-col overflow-hidden rounded-[8px] border border-hairline bg-canvas"
          >
            {/* 상단 흰 구역 — 높이 통일 */}
            <div className="px-6 pb-[22px] pt-6 md:h-[210px]">
              <div className="mb-3.5 flex items-center gap-2">
                <span className="inline-block rounded-[3px] bg-tag-red-bg px-2 py-0.5 text-[11px] font-semibold leading-[1.2] tracking-[0.5px] text-tag-red-text">
                  문제 상황
                </span>
              </div>
              <h3 className="m-0 mb-2.5 text-[18px] font-bold leading-[1.45] tracking-[-0.2px] text-ink">
                {c.problemTitle}
              </h3>
              <p className="m-0 text-[14px] leading-[1.65] text-secondary">{c.problemDesc}</p>
            </div>
            {/* 하단 크림 구역 */}
            <div className="mt-auto flex-1 border-t border-[#CDE5DF] bg-surface-muted px-6 py-5">
              <span className="mb-2.5 inline-block rounded-[3px] bg-tag-green-bg px-[9px] py-[3px] text-[11px] font-semibold leading-[1.2] tracking-[0.5px] text-tag-green-text">
                SsenbAI의 해결
              </span>
              <h4 className="m-0 mb-2 text-[15.5px] font-bold leading-[1.45] tracking-[-0.1px] text-ink">
                {c.fixTitle}
              </h4>
              <p className="m-0 text-[13.5px] leading-[1.65] text-secondary">{c.fixDesc}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ═══════════ 뉴스 (실데이터 상위 3건) ═══════════ */
const NEWS_CATS: Record<NewsCategory, { label: string; cls: string }> = {
  research: { label: "연구", cls: "bg-tag-purple-bg text-tag-purple-text" },
  industry: { label: "산업", cls: "bg-tag-blue-bg text-tag-blue-text" },
  oss: { label: "오픈소스", cls: "bg-tag-green-bg text-tag-green-text" },
  policy: { label: "정책", cls: "bg-tag-gray-bg text-tag-gray-text" },
};
const NEWS_LEVELS: Record<string, string> = {
  입문: "bg-tag-green-bg text-tag-green-text",
  중급: "bg-tag-yellow-bg text-tag-yellow-text",
  심화: "bg-tag-red-bg text-tag-red-text",
};

function NewsSection({ items }: { items: NewsItem[] }) {
  if (items.length === 0) return null;
  return (
    <div className="mx-auto max-w-[1200px] px-6 pb-24">
      <div className="mb-9 text-center">
        <SecEyebrow>News</SecEyebrow>
        <h2 className="m-0 mb-3.5 text-[28px] font-bold leading-[1.15] tracking-[-0.5px] text-ink sm:text-[36px]">
          빠르게 변하는 AI소식도 SsenbAI가 알려줍니다.
        </h2>
        <Link
          href="/news"
          className="border-b border-ink pb-px text-[14px] font-medium text-ink transition-colors hover:border-coral hover:text-coral"
        >
          전체 보기 →
        </Link>
      </div>
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        {items.map((n) => {
          const cat = NEWS_CATS[n.category] ?? NEWS_CATS.policy;
          const levelCls = NEWS_LEVELS[n.level] ?? "bg-tag-gray-bg text-tag-gray-text";
          return (
            <Link
              key={n.id}
              href="/news"
              className="block rounded-[8px] border border-hairline bg-canvas p-6 text-ink transition-shadow hover:shadow-card"
            >
              <div className="mb-3.5 flex gap-1.5">
                <span
                  className={`inline-block rounded-[3px] px-1.5 py-0.5 text-[12px] font-medium leading-[1.2] ${cat.cls}`}
                >
                  {cat.label}
                </span>
                <span
                  className={`inline-block rounded-[3px] px-1.5 py-0.5 text-[12px] font-medium leading-[1.2] ${levelCls}`}
                >
                  {n.level}
                </span>
              </div>
              <h3 className="m-0 mb-2 text-[17px] font-semibold leading-[1.4] text-ink">
                {n.title}
              </h3>
              <p className="m-0 mb-3.5 text-[14px] leading-[1.5] text-secondary">{n.summary}</p>
              <p className="m-0 text-[13px] text-muted">
                {n.source} · {n.date}
              </p>
            </Link>
          );
        })}
      </div>
    </div>
  );
}

/* ═══════════ CTA 밴드 ═══════════ */
function CtaBand() {
  return (
    <div className="mx-auto max-w-[1200px] px-6 pb-24 pt-[72px] text-center">
      <img
        src="/assets/mascot-web.png"
        alt="노트북으로 공부하는 SsenbAI 학습자 캐릭터"
        className="mx-auto mb-4 block w-[212px]"
      />
      <h2 className="m-0 mb-7 text-[32px] font-bold leading-[1.08] tracking-[-0.875px] text-ink sm:text-[44px]">
        오늘은{" "}
        <span className="inline-block rotate-[1.2deg] rounded-[6px] bg-chip-orange px-[0.35em] py-[0.05em] text-on-dark">
          뭘 모르는지
        </span>
        만 알아도 충분합니다
      </h2>
      <Link
        href="/diagnosis"
        className="inline-flex items-center justify-center rounded-[8px] bg-ink-solid px-[22px] py-[13px] text-[15px] font-medium leading-none text-on-dark transition-colors hover:bg-ink"
      >
        무료 실력 진단하기
      </Link>
    </div>
  );
}

export function HomeV2({ news }: { news: NewsItem[] }) {
  return (
    <div className="overflow-x-hidden bg-canvas">
      <Hero />
      <TwoCards />
      <LearningIntro />
      <Problems />
      <NewsSection items={news} />
      <CtaBand />
    </div>
  );
}
