"use client";

import type {
  CellOutputItem,
  ImageOutput,
  OutputType,
  TableCellValue,
  TableOutput,
} from "@/lib/types";
import { outputAssetUrl } from "@/lib/outputs";

const OUT_LABEL: Record<OutputType, string> = {
  stream: "출력 (stdout)",
  table: "출력 (표)",
  image: "출력 (그림)",
  error: "출력 (에러 트레이스백)",
};

type OutputVariant = "attached" | "standalone" | "jupyter";

/**
 * 셀 출력 공용 렌더러 — 개념 code 블록·코드 학습 모드·문제 풀기 모드가 전부 이 컴포넌트를 쓴다.
 *
 * 입력은 **정규화된 `CellOutputItem[]`**이다(2026-07-29, typed output 계약 §7.4).
 * 문자열 `static_output` ↔ typed `outputs[]`의 하위호환 분기는 이 컴포넌트가 아니라
 * `lib/verify.ts::resolveOutputs` **한 곳**에만 있다 — 여기서 다시 분기하지 말 것.
 *
 * 시각 언어(Paper & Ink):
 *  - attached(기본): 코드 셀 프레임(rounded-md border-muted)의 하단 섹션으로 붙는다 —
 *    주피터처럼 "이 코드의 실행 결과"가 한 실행 단위로 읽히도록 border-t 구분선만 긋는다.
 *  - standalone: 문제 풀기 모드처럼 팔레트·버튼이 코드와 출력 사이에 있어 프레임으로
 *    묶을 수 없을 때 — 같은 잉크 테두리·표면·라벨을 단독 프레임으로 쓴다.
 *  - jupyter(코드 학습 모드): 좌측 Out[n] 프롬프트 거터가 이미 출력임을 말하므로 텍스트
 *    라벨은 중복 — stream/table/image는 시트 위 맨 출력(주피터의 흰 문서 관례), error만
 *    상태 점+라벨을 유지한 err 프레임(주피터도 트레이스백만 착색 배경).
 *  - 표면(attached/standalone): code-inline(#EBECED) — 흰 본문·크림 코드와 구분되는
 *    터미널 밴드. 에러는 err-surface/err-border 유지.
 *  - 라벨: 12px/600 + 상태 점(성공=success·에러=danger — 상태 점만 원형 허용).
 *  - 표·그림은 터미널 밴드가 아니라 **흰 종이 + 헤어라인**에 올린다 — 평문 stdout과
 *    문서형 출력(DataFrame·figure)의 직무가 다르고, 주피터도 그렇게 보인다.
 */
export function CellOutput({
  items,
  lessonId,
  variant = "attached",
}: {
  /** `resolveOutputs(variant, cell.intentional_error)`의 결과 */
  items: CellOutputItem[];
  /** 이미지 상대 경로 해석 base("{track}.{slug}"). 없으면 그림은 alt 텍스트로 폴백. */
  lessonId?: string;
  variant?: OutputVariant;
}) {
  // 출력이 없는 셀(데이터 생성 등 — static_output: "")은 아무것도 그리지 않는다.
  // 빈 프레임에 라벨만 남으면 "출력이 있었는데 비었다"로 오해된다(2026-07-20).
  if (items.length === 0) return null;

  // 전부 에러일 때만 프레임을 에러로 착색한다 — 혼합 출력(stdout 뒤 트레이스백)은
  // 중립 프레임에 두고 트레이스백 텍스트만 붉게(주피터와 동일).
  const allError = items.every((it) => it.type === "error");

  // 블록 흐름 + 자식 마진(space-y)으로 쌓는다 — flex column은 자식의 min-width:auto 때문에
  // <pre>/표의 자체 가로 스크롤이 부모를 밀어버린다(본문 가로 스크롤 금지).
  const body = (
    <div className="space-y-2.5">
      {items.map((item, i) => (
        <OutputItem key={i} item={item} lessonId={lessonId} />
      ))}
    </div>
  );

  // jupyter + 비에러: Out[n] 거터 옆의 맨 출력 — 프레임·라벨 없음.
  // 에러 원소가 섞여 있으면 그 원소만 err 프레임을 쓴다(원소 단위 렌더).
  if (variant === "jupyter" && !allError) {
    return (
      <div className="space-y-2.5 py-0.5">
        {items.map((item, i) =>
          item.type === "error" ? (
            <Frame key={i} shellVariant="standalone" isError label={OUT_LABEL.error}>
              <OutputItem item={item} lessonId={lessonId} />
            </Frame>
          ) : (
            <OutputItem key={i} item={item} lessonId={lessonId} />
          )
        )}
      </div>
    );
  }

  return (
    <Frame shellVariant={variant} isError={allError} label={frameLabel(items)}>
      {body}
    </Frame>
  );
}

/** 원소가 하나면 그 타입 라벨, 여러 개면 동일 타입일 때만 타입 라벨(섞이면 "출력"). */
function frameLabel(items: CellOutputItem[]): string {
  const first = items[0].type;
  return items.every((it) => it.type === first) ? OUT_LABEL[first] : "출력";
}

function Frame({
  shellVariant,
  isError,
  label,
  children,
}: {
  shellVariant: OutputVariant;
  isError: boolean;
  label: string;
  children: React.ReactNode;
}) {
  // 곡률은 셀 프레임과 동일한 rounded-slot(3px) 수준 — attached는 프레임(3px)
  // 안쪽에 붙으므로 border 1px를 뺀 2px(2026-07-20 곡률 축소).
  const shell =
    shellVariant === "attached"
      ? `rounded-b-[2px] border-t ${isError ? "border-err-border bg-err-surface" : "border-muted bg-code-inline"}`
      : `rounded-slot border ${isError ? "border-err-border bg-err-surface" : "border-muted bg-code-inline"}`;

  return (
    <div className={`${shell} px-3.5 py-3`}>
      <p
        className={`m-0 mb-2 flex items-center gap-1.5 text-[12px] font-semibold leading-none ${
          isError ? "text-err" : "text-secondary"
        }`}
      >
        <span
          aria-hidden
          className={`inline-block h-[7px] w-[7px] shrink-0 rounded-full ${
            isError ? "bg-err" : "bg-success"
          }`}
        />
        {label}
      </p>
      {children}
    </div>
  );
}

function OutputItem({
  item,
  lessonId,
}: {
  item: CellOutputItem;
  lessonId?: string;
}) {
  switch (item.type) {
    case "table":
      return <TableView item={item} />;
    case "image":
      return <ImageView item={item} lessonId={lessonId} />;
    case "error":
      return <Pre text={item.text} isError />;
    default:
      return <Pre text={item.text} />;
  }
}

function Pre({ text, isError = false }: { text: string; isError?: boolean }) {
  return (
    <pre
      className={`ssb-scroll m-0 overflow-x-auto whitespace-pre-wrap font-mono text-[12.5px] leading-relaxed ${
        isError ? "text-err" : "text-ink"
      }`}
    >
      {text}
    </pre>
  );
}

/* ------------------------------------------------------------------ table */

/** null은 pandas의 결측처럼 옅은 대시로 — 저자가 "NaN"을 원하면 문자열로 저작한다. */
function fmtCell(v: TableCellValue): string {
  if (v === null) return "—";
  if (typeof v === "boolean") return v ? "True" : "False"; // 출력 주체가 파이썬
  return String(v);
}

/**
 * 진짜 `<table>` — pandas DataFrame repr의 직무를 그대로 옮긴다.
 *
 * - 흰 종이 + 헤어라인 테두리(터미널 밴드 위가 아니라 문서로 읽히게).
 * - 숫자 열은 `tabular-nums` 우측 정렬(열 전체가 숫자일 때만 — 자리수가 눈으로 맞는다).
 * - 인덱스 열은 muted + 오른쪽 헤어라인으로 데이터와 분리.
 * - **가로 스크롤은 표 자신의 래퍼 안에서만** 일어난다 — 페이지 본문이 밀리면 안 된다.
 */
function TableView({ item }: { item: TableOutput }) {
  // 방어: 구조가 깨진 원소는 프레임을 비우지 않고 평문으로 떨어뜨린다.
  if (!Array.isArray(item.columns) || item.columns.length === 0) {
    const raw = (item as unknown as { text?: string }).text;
    return raw ? <Pre text={raw} /> : null;
  }
  const rows = Array.isArray(item.rows) ? item.rows : [];
  const hasIndex = Array.isArray(item.index) && item.index.length === rows.length;

  // 열 정렬: 그 열의 비어있지 않은 값이 전부 숫자면 우측 정렬.
  const numericCol = item.columns.map((_, c) => {
    const vals = rows.map((r) => r[c]).filter((v) => v !== null && v !== undefined);
    return vals.length > 0 && vals.every((v) => typeof v === "number");
  });

  const cellBase = "whitespace-nowrap px-3 py-1.5 align-top";

  return (
    <div>
      {/* w-fit: 표는 내용 폭까지만 — 좁은 표가 밴드 전체를 흰색으로 덮지 않는다.
          가로 넘침은 이 래퍼 안에서만 스크롤한다(페이지 본문은 밀리지 않는다). */}
      <div className="ssb-scroll w-fit max-w-full overflow-x-auto rounded-slot border border-hairline bg-canvas">
        <table className="border-collapse font-mono text-[12px] leading-normal">
          <thead>
            <tr className="border-b border-ink bg-surface-muted">
              {hasIndex && (
                <th
                  scope="col"
                  className={`${cellBase} border-r border-hairline text-left font-semibold text-muted`}
                >
                  <span className="sr-only">index</span>
                </th>
              )}
              {item.columns.map((col, c) => (
                <th
                  key={c}
                  scope="col"
                  className={`${cellBase} font-semibold text-ink ${
                    numericCol[c] ? "text-right" : "text-left"
                  }`}
                >
                  {col}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, r) => (
              <tr key={r} className="border-t border-hairline first:border-t-0">
                {hasIndex && (
                  <th
                    scope="row"
                    className={`${cellBase} border-r border-hairline text-left font-normal text-muted`}
                  >
                    {item.index![r]}
                  </th>
                )}
                {item.columns.map((_, c) => (
                  <td
                    key={c}
                    className={`${cellBase} text-ink ${
                      numericCol[c] ? "text-right tabular-nums" : "text-left"
                    }`}
                  >
                    {fmtCell(row[c] ?? null)}
                  </td>
                ))}
              </tr>
            ))}
            {item.truncated && (
              <tr className="border-t border-hairline">
                <td
                  colSpan={item.columns.length + (hasIndex ? 1 : 0)}
                  className={`${cellBase} text-left text-muted`}
                >
                  … 전체 {item.truncated.rows_total.toLocaleString()} rows
                  {item.truncated.cols_total
                    ? ` × ${item.truncated.cols_total.toLocaleString()} columns`
                    : ""}
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
      {(item.dtypes || item.caption) && (
        <p className="m-0 mt-1.5 text-[11.5px] leading-snug text-muted">
          {item.caption}
          {item.caption && item.dtypes ? " · " : ""}
          {item.dtypes
            ? `dtype: ${item.columns
                .map((col, c) => `${col} ${item.dtypes![c] ?? "?"}`)
                .join(", ")}`
            : ""}
        </p>
      )}
    </div>
  );
}

/* ------------------------------------------------------------------ image */

/**
 * 저작 시점에 확정된 정적 그림. **다크 테마에서도 반전하지 않는다**(계약 §5.2) —
 * `facecolor="white"`로 구워진 자산이고, "학습자가 자기 주피터에서 볼 그림"이 약속이다.
 * 테마에 반응하는 것은 프레임(흰 매트 + 헤어라인)뿐이다.
 * `width`/`height` 속성으로 레이아웃 박스를 예약해 CLS를 0으로 만든다.
 */
function ImageView({
  item,
  lessonId,
}: {
  item: ImageOutput;
  lessonId?: string;
}) {
  const url = outputAssetUrl(lessonId, item.src);
  // 경로를 해석할 수 없으면(레슨 식별자 부재·안전 규칙 위반) 깨진 <img> 대신 대체 텍스트.
  if (!url) {
    return <p className="m-0 text-[12px] leading-relaxed text-muted">{item.alt}</p>;
  }
  return (
    <figure className="m-0">
      <span className="inline-block max-w-full rounded-slot border border-hairline bg-canvas p-2">
        {/* eslint-disable-next-line @next/next/no-img-element -- 저작 산출물 정적 자산(public/), 최적화 파이프라인 대상 아님 */}
        <img
          src={url}
          alt={item.alt}
          width={item.width}
          height={item.height}
          loading="lazy"
          decoding="async"
          className="block h-auto max-w-full"
        />
      </span>
      {item.caption && (
        <figcaption className="m-0 mt-1.5 text-[11.5px] leading-snug text-muted">
          {item.caption}
        </figcaption>
      )}
    </figure>
  );
}
