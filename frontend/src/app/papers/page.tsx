import type { Metadata } from "next";
import { PaperTrends } from "@/components/papers/PaperTrends";
import { getPapers } from "@/lib/api";
import type { PaperPeriod, PaperTrendQuery } from "@/lib/types";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Paper 경향 — SsenbAI",
  description: "매주 고른 AI 논문 5편과 월간·연간 주요 논문을 구체적인 한국어 TL;DR로 확인하세요.",
};

type RawSearchParams = Record<string, string | string[] | undefined>;

function one(value: string | string[] | undefined, name: string): string | undefined {
  if (Array.isArray(value)) throw new Error(`INVALID_PAPER_PERIOD: ${name}은 하나만 지정할 수 있습니다.`);
  return value;
}

function optionalInteger(value: string | undefined, name: string): number | undefined {
  if (value === undefined) return undefined;
  if (!/^\d+$/.test(value)) {
    throw new Error(`INVALID_PAPER_PERIOD: ${name}은 정수여야 합니다.`);
  }
  return Number(value);
}

function paperQuery(searchParams: RawSearchParams): PaperTrendQuery {
  const periodRaw = one(searchParams.period, "period");
  if (periodRaw !== undefined && periodRaw !== "week" && periodRaw !== "month" && periodRaw !== "year") {
    throw new Error("INVALID_PAPER_PERIOD: period는 week, month, year 중 하나여야 합니다.");
  }
  return {
    period: periodRaw as PaperPeriod | undefined,
    year: optionalInteger(one(searchParams.year, "year"), "year"),
    month: optionalInteger(one(searchParams.month, "month"), "month"),
    week: optionalInteger(one(searchParams.week, "week"), "week"),
    page: optionalInteger(one(searchParams.page, "page"), "page"),
    ranking_version: optionalInteger(
      one(searchParams.ranking_version, "ranking_version"),
      "ranking_version"
    ),
  };
}

export default async function PapersPage({
  searchParams,
}: {
  searchParams: Promise<RawSearchParams>;
}) {
  const query = paperQuery(await searchParams);
  const data = await getPapers(query);
  const latestWeek =
    data.period === "week" && query.year === undefined && query.week === undefined
      ? data
      : await getPapers({ period: "week" });
  return <PaperTrends data={data} latestWeek={latestWeek} />;
}
