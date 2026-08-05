#!/usr/bin/env node

import { readFile, writeFile, mkdir } from "node:fs/promises";
import path from "node:path";
import process from "node:process";

const SOURCE_PAGE = "https://www.data.go.kr/data/15107737/standard.do";
const HEADER_URL = "https://www.data.go.kr/download/columList.json?pk=15107737&ext=JSON";
const DATA_URL = "https://www.data.go.kr/download/standard.json";
const OUTPUT_PATH = path.resolve("frontend/public/data/universities.kr.json");
const PAGE_SIZE = 50_000;
const COLUMNS = [
  "YR",
  "SCHL_NM",
  "SCHL_SE_NM",
  "DEG_CRSE_CRS_NM",
  "SCSBJT_STTS_NM",
  "SCSBJT_NM",
  "MDFCN_YMD",
  "CRTR_YMD",
];
const UNDERGRADUATE_DEGREES = new Set(["학사", "전문학사", "학석사통합"]);

function usage() {
  console.log("Usage: node scripts/sync-university-catalog.mjs [--sync | --check]");
}

function clean(value) {
  return typeof value === "string" ? value.trim().replace(/\s+/g, " ") : "";
}

function compareKorean(a, b) {
  return a.localeCompare(b, "ko");
}

function validateCatalog(catalog) {
  if (!catalog || !Array.isArray(catalog.universities)) {
    throw new Error("universities 배열이 없습니다.");
  }
  if (catalog.meta?.source_url !== SOURCE_PAGE) {
    throw new Error("공식 데이터 출처가 일치하지 않습니다.");
  }
  if (catalog.universities.length < 350) {
    throw new Error(`대학 수가 비정상적으로 적습니다: ${catalog.universities.length}`);
  }

  let majorCount = 0;
  let previousUniversity = "";
  for (const university of catalog.universities) {
    if (!university.name || !Array.isArray(university.majors) || university.majors.length === 0) {
      throw new Error("대학명 또는 학과 목록이 비어 있습니다.");
    }
    if (previousUniversity && compareKorean(previousUniversity, university.name) >= 0) {
      throw new Error(`대학 정렬 또는 중복 오류: ${university.name}`);
    }
    previousUniversity = university.name;

    const uniqueMajors = new Set(university.majors);
    if (uniqueMajors.size !== university.majors.length) {
      throw new Error(`학과 중복 오류: ${university.name}`);
    }
    const sortedMajors = [...university.majors].sort(compareKorean);
    if (sortedMajors.some((major, index) => major !== university.majors[index])) {
      throw new Error(`학과 정렬 오류: ${university.name}`);
    }
    majorCount += university.majors.length;
  }

  if (majorCount < 14_000) {
    throw new Error(`대학-학과 연결 수가 비정상적으로 적습니다: ${majorCount}`);
  }
  if (catalog.meta.university_count !== catalog.universities.length) {
    throw new Error("meta.university_count가 실제 대학 수와 다릅니다.");
  }
  if (catalog.meta.major_count !== majorCount) {
    throw new Error("meta.major_count가 실제 대학-학과 연결 수와 다릅니다.");
  }

  return { universityCount: catalog.universities.length, majorCount };
}

async function fetchJson(url) {
  const response = await fetch(url, {
    headers: { "user-agent": "SsenbAI university catalog sync" },
  });
  if (!response.ok) {
    throw new Error(`${response.status} ${response.statusText}: ${url}`);
  }
  return response.json();
}

async function fetchRows(header) {
  const rows = [];
  for (let page = 1; ; page += 1) {
    const params = new URLSearchParams({
      publicDataPk: "15107737",
      totalCount: String(header.totalCount ?? PAGE_SIZE),
      svcTableNm: header.tableVO?.svcTableNm ?? "tn_pubr_public_univ_major_svc",
      perPage: String(PAGE_SIZE),
      page: String(page),
    });
    for (const column of COLUMNS) params.append("colNmList", column);

    const pageRows = await fetchJson(`${DATA_URL}?${params}`);
    if (!Array.isArray(pageRows)) throw new Error(`페이지 ${page} 응답이 배열이 아닙니다.`);
    rows.push(...pageRows);
    console.log(`[university-catalog] page ${page}: ${pageRows.length.toLocaleString("ko-KR")} rows`);
    if (pageRows.length < PAGE_SIZE) break;
  }
  return rows;
}

function buildCatalog(rows) {
  const byUniversity = new Map();
  let year = "";
  let dataAsOf = "";

  for (const row of rows) {
    const degree = clean(row.DEG_CRSE_CRS_NM);
    const status = clean(row.SCSBJT_STTS_NM);
    const university = clean(row.SCHL_NM);
    const schoolType = clean(row.SCHL_SE_NM);
    const major = clean(row.SCSBJT_NM);
    if (!UNDERGRADUATE_DEGREES.has(degree) || status === "폐과") continue;
    if (schoolType.includes("대학원") || university.includes("대학원")) continue;
    if (!university || !major || major === "기타(소속학과없음)") continue;

    if (!byUniversity.has(university)) byUniversity.set(university, new Set());
    byUniversity.get(university).add(major);
    year = [year, clean(row.YR)].sort().at(-1) ?? year;
    dataAsOf = [dataAsOf, clean(row.CRTR_YMD)].sort().at(-1) ?? dataAsOf;
  }

  const universities = [...byUniversity.entries()]
    .map(([name, majors]) => ({ name, majors: [...majors].sort(compareKorean) }))
    .sort((a, b) => compareKorean(a.name, b.name));
  const majorCount = universities.reduce((sum, university) => sum + university.majors.length, 0);

  return {
    meta: {
      source_name: "전국대학별학과정보표준데이터",
      source_url: SOURCE_PAGE,
      provider: "교육부·한국대학교육협의회",
      year,
      data_as_of: dataAsOf,
      generated_at: new Date().toISOString(),
      filter: "학사·전문학사·학석사통합 과정 중 폐과·대학원 제외",
      university_count: universities.length,
      major_count: majorCount,
    },
    universities,
  };
}

async function sync() {
  console.log("[university-catalog] 공식 데이터 조회 중...");
  const header = await fetchJson(HEADER_URL);
  const rows = await fetchRows(header);
  const catalog = buildCatalog(rows);
  const counts = validateCatalog(catalog);
  await mkdir(path.dirname(OUTPUT_PATH), { recursive: true });
  await writeFile(OUTPUT_PATH, `${JSON.stringify(catalog)}\n`, "utf8");
  console.log(
    `[university-catalog] synced: ${counts.universityCount.toLocaleString("ko-KR")} universities, ${counts.majorCount.toLocaleString("ko-KR")} university-major links`,
  );
}

async function check() {
  const catalog = JSON.parse(await readFile(OUTPUT_PATH, "utf8"));
  const counts = validateCatalog(catalog);
  console.log(
    `[university-catalog] check PASS: ${counts.universityCount.toLocaleString("ko-KR")} universities, ${counts.majorCount.toLocaleString("ko-KR")} university-major links (${catalog.meta.data_as_of})`,
  );
}

const command = process.argv[2] ?? "--sync";
if (command === "--sync") await sync();
else if (command === "--check") await check();
else {
  usage();
  process.exitCode = 1;
}
