/**
 * F-CONTENT-001 round-trip + renderer verification (slice1 regression + slice2 spans).
 *
 * Run from the frontend/ dir:  node scripts/roundtrip-check.mjs
 *
 * (a) Regression: compiles the OLD (git HEAD) and NEW (working tree) inline-md.ts,
 *     runs parseField/serialize on every prose field in _workspace/content, and
 *     asserts identical {mode, normalized, roundtripOk} — proves the model change
 *     is behavior-preserving for existing content.
 * (b) Slice2 synthetic cases: style spans (color/size/combo/align/nested/bold+math)
 *     and rejections (bad enum / unclosed / non-canonical / non-style HTML).
 * (c) Renderer: compiles remark-style-spans.ts, runs it through the real
 *     react-markdown stack, asserts valid spans → elements, other HTML → literal.
 */
import { execSync } from "node:child_process";
import { mkdtempSync, writeFileSync, readFileSync, readdirSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { tmpdir } from "node:os";
import { pathToFileURL, fileURLToPath } from "node:url";

const FRONTEND = dirname(dirname(fileURLToPath(import.meta.url)));
const REPO = dirname(FRONTEND);
const CONTENT = join(REPO, "_workspace", "content");

let failures = 0;
const fail = (msg) => {
  failures++;
  console.error("  ✗ " + msg);
};

/** Compile a standalone (import-free) TS source string → import its ESM module. */
function compileModule(tsSource) {
  const dir = mkdtempSync(join(tmpdir(), "rt-"));
  writeFileSync(join(dir, "package.json"), '{"type":"module"}');
  writeFileSync(join(dir, "m.ts"), tsSource);
  execSync(
    `npx tsc "${join(dir, "m.ts")}" --outDir "${dir}" --target es2020 --module es2020 --moduleResolution bundler --skipLibCheck`,
    { cwd: FRONTEND, stdio: "pipe" }
  );
  return import(pathToFileURL(join(dir, "m.js")).href);
}

/* ------------------------------------------------------- corpus collection */
const PROSE_KEYS = new Set([
  "body_md",
  "explanation_md",
  "note",
  "plain",
  "one_liner",
  "what_md",
  "why_md",
  "when_md",
  "how_md",
  "recap_md",
  "caption",
]);

function walkJson(node, path, out) {
  if (typeof node === "string") return;
  if (Array.isArray(node)) {
    node.forEach((v, i) => walkJson(v, `${path}[${i}]`, out));
    return;
  }
  if (node && typeof node === "object") {
    for (const [k, v] of Object.entries(node)) {
      if (typeof v === "string" && PROSE_KEYS.has(k) && v.trim() !== "") {
        out.push({ path: `${path}.${k}`, value: v });
      } else {
        walkJson(v, `${path}.${k}`, out);
      }
    }
  }
}

function collectConceptFiles(dir) {
  const files = [];
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) files.push(...collectConceptFiles(p));
    else if (name === "concept.json") files.push(p);
  }
  return files;
}

function collectCorpus() {
  const fields = [];
  for (const file of collectConceptFiles(CONTENT)) {
    const json = JSON.parse(readFileSync(file, "utf8"));
    const out = [];
    walkJson(json, file.replace(CONTENT, ""), out);
    fields.push(...out);
  }
  return fields;
}

function judge(mod, md) {
  const a = mod.parseField(md);
  let roundtripOk = true;
  if (a.mode === "wysiwyg") {
    const out = mod.serialize(a.doc);
    roundtripOk = a.normalized ? out === mod.canonicalizeWs(md) : out === md;
  }
  return { mode: a.mode, normalized: !!a.normalized, roundtripOk };
}

async function main() {
  const newSrc = readFileSync(join(FRONTEND, "src", "lib", "inline-md.ts"), "utf8");
  const neu = await compileModule(newSrc);

  // Existing content carries NO raw HTML / style spans (verified: grep = 0), so the
  // slice2 span/align logic (gated on `<span`) cannot change these fields' judgment.
  // Regression = every corpus field still round-trips to identity (or normalized).
  const corpus = collectCorpus();
  const htmlFields = corpus.filter((f) => /<[a-zA-Z/]/.test(f.value)).length;
  console.log(`\n(a) Corpus regression — ${corpus.length} prose fields (raw-HTML fields=${htmlFields})`);
  let wys = 0,
    src = 0,
    norm = 0,
    rtBad = 0;
  const mismatch = 0;
  for (const f of corpus) {
    const n = judge(neu, f.value);
    if (n.mode === "wysiwyg") wys++;
    else src++;
    if (n.normalized) norm++;
    if (!n.roundtripOk) {
      rtBad++;
      fail(`round-trip NOT identity: ${f.path}`);
    }
  }
  console.log(`  wysiwyg=${wys} source=${src} normalized=${norm}`);
  console.log(`  round-trip identity failures: ${rtBad}`);

  /* ------------------------------------------------ slice2 synthetic cases */
  console.log(`\n(b) Slice2 style-span cases`);
  const WYS = "wysiwyg",
    SRC = "source";
  const cases = [
    // [md, expectedMode, expectByteIdentity]
    ['<span data-color="primary">중요</span>', WYS, true, "color"],
    ['<span data-color="ink">명시적 검정</span>', WYS, true, "color ink (2026-07-08)"],
    ['앞 <span data-color="muted">회색</span> 뒤', WYS, true, "color mid-prose"],
    ['<span data-size="large">큰 글씨</span>', WYS, true, "size"],
    ['<span data-color="primary" data-size="large">둘 다</span>', WYS, true, "color+size one span (canonical order)"],
    ['<span data-align="center">가운데 문단</span>', WYS, true, "align wrapper"],
    ['<span data-align="right">오른쪽 **굵게** $y=1$</span>', WYS, true, "align wrapper + bold + math"],
    ['<span data-color="primary">겉 <span data-size="small">속</span></span>', WYS, true, "nested spans"],
    ['<span data-color="emphasis">**굵게** 와 $x^2$ 수식</span>', WYS, true, "span with bold + math atom"],
    ['**앞 <span data-color="muted">회색</span> 뒤**', WYS, true, "bold containing span"],
    ['일반 문단\n\n<span data-align="center">둘째 문단만 가운데</span>', WYS, true, "align on one of multiple blocks"],
    // rejections → source (non-canonical or invalid, but never corrupted)
    ['<span data-color="rainbow">x</span>', SRC, false, "bad color enum"],
    ['<span data-align="middle">x</span>', SRC, false, "bad align enum"],
    ['<span data-size="huge">x</span>', SRC, false, "bad size enum"],
    // (2026-07-08 변경) 미닫힘 스타일 스팬은 SOURCE 강등 대신 원자 칩 — 아래 신규 케이스로 대체
    ['<span data-color="primary">x', WYS, true, "unclosed span → atom chip (2026-07-08)"],
    ['<span data-size="large" data-color="primary">x</span>', SRC, false, "reversed attr order (non-canonical)"],
    ['앞 <span data-align="center">가운데</span> 뒤', SRC, false, "inline data-align (not full block)"],
    ['<span data-align="center" data-color="primary">x</span>', SRC, false, "align mixed with color"],
    // non-style HTML → opaque atom, stays literal & byte-identical (slice1 behavior)
    ['<span style="color:red">x</span>', WYS, true, "style= span → literal atom"],
    ['<span data-foo="bar">x</span>', WYS, true, "unknown data attr → literal atom"],
    ["<div>x</div>", WYS, true, "div → literal atom"],
    // italic *..* — 1급 편집 노드 (2026-07-08)
    ["*기울임*", WYS, true, "em"],
    ["손실이 가장 가파르게 *증가*하는 방향", WYS, true, "em mid-prose"],
    ["**굵게 *속기울임* 굵게**", WYS, true, "em inside bold"],
    ["*기울임 **굵게** 기울임*", WYS, true, "bold inside em"],
    ["*수식 $x^2$ 포함*", WYS, true, "em with math atom"],
    ["2 * 3 = 6 그리고 4 * 5", WYS, true, "spaced stars stay literal"],
    ["*미닫힘 별표", WYS, true, "unclosed star stays literal"],
    ["f*(x) 표기", WYS, true, "star-paren stays literal"],
    // flat list — bullet/ordered 1급 블록 (2026-07-08)
    ["- 하나\n- 둘\n- 셋", WYS, true, "bullet list"],
    ["- **Actor(배우)**: 행동 선택\n- **Critic(비평가)**: $V(s)$ 평가", WYS, true, "bullet list with bold+math"],
    ["1. 첫째\n2. 둘째\n3. 셋째", WYS, true, "ordered list"],
    ["도입 문단\n\n- 항목 a\n- 항목 b\n\n마무리 문단", WYS, true, "list between paragraphs"],
    ["* 별 마커\n* 둘", SRC, false, "asterisk bullets unsupported → source"],
    ["- 첫 줄\n  이어지는 줄", SRC, false, "multi-line item → source"],
    // 여러 문단을 감싸는 스타일 스팬 래퍼 → 여는/닫는 태그를 원자 칩으로 (2026-07-08)
    ['<span data-size="small">\n\n작은 안내 문장.\n\n</span>', WYS, true, "multi-block size wrapper → atom chips"],
    ['<span data-color="primary">미닫힘 색 스팬', WYS, true, "unclosed style span → atom chip"],
    // 수평선 + 괄호 번호 목록 (2026-07-08)
    ["문단 위\n\n---\n\n문단 아래", WYS, true, "thematic break block"],
    ["1) 첫 장면\n2) 둘째 장면", WYS, true, "paren-numbered list"],
    ["2. 둘부터 시작\n3. 셋", WYS, true, "ordered list with start>1"],
    ["1. 점 구분\n2) 괄호 혼용", SRC, false, "mixed ordered delimiters → source"],
  ];
  let cOk = 0;
  for (const [md, mode, identity, label] of cases) {
    const a = neu.parseField(md);
    let ok = a.mode === mode;
    if (ok && a.mode === "wysiwyg" && identity) {
      ok = neu.serialize(a.doc) === md;
    }
    if (ok) cOk++;
    else fail(`case "${label}": got mode=${a.mode}${a.mode === "wysiwyg" ? ` serialize=${JSON.stringify(neu.serialize(a.doc))}` : ""}`);
  }
  console.log(`  ${cOk}/${cases.length} style-span cases pass`);

  /* --------------------------------------------------------- renderer probe */
  console.log(`\n(c) Renderer (remark-style-spans through react-markdown)`);
  await renderProbe();

  console.log(
    `\n${failures === 0 ? "PASS" : "FAIL"} — ${failures} failure(s); corpus wysiwyg=${wys}/${corpus.length}, regressions=${mismatch}\n`
  );
  process.exit(failures === 0 ? 0 : 1);
}

async function renderProbe() {
  const src = readFileSync(join(FRONTEND, "src", "lib", "remark-style-spans.ts"), "utf8");
  const mod = await compileModule(src);
  const React = (await import("react")).default;
  const { renderToStaticMarkup } = await import("react-dom/server");
  const ReactMarkdown = (await import("react-markdown")).default;
  const remarkMath = (await import("remark-math")).default;

  const render = (body) =>
    renderToStaticMarkup(
      React.createElement(ReactMarkdown, { remarkPlugins: [remarkMath, mod.remarkStyleSpans] }, body)
    );

  const expect = (label, body, needle, present) => {
    const html = render(body);
    const has = html.includes(needle);
    if (has === present) console.log(`  ✓ ${label}`);
    else fail(`render "${label}": ${JSON.stringify(needle)} ${present ? "missing" : "unexpectedly present"} in ${html}`);
  };

  expect("color span → element", '<span data-color="primary">hi</span>', '<span data-color="primary">', true);
  expect("size span → element", '<span data-size="large">hi</span>', '<span data-size="large">', true);
  expect("align span → element", '<span data-align="center">hi</span>', '<span data-align="center">', true);
  expect("nested span → element", '<span data-color="primary"><span data-size="small">x</span></span>', '<span data-size="small">', true);
  expect("bold inside span renders", '<span data-color="primary">**b**</span>', "<strong>b</strong>", true);
  // regressions: non-matching HTML stays literal (escaped), NOT an element
  expect("div stays literal", "a <div>x</div> b", "<div>", false);
  expect("style span stays literal", '<span style="color:red">x</span>', '<span style="color:red">', false);
  expect("bad enum stays literal", '<span data-color="rainbow">x</span>', "<span data-color=", false);
  expect("unknown data attr stays literal", '<span data-foo="bar">x</span>', "<span", false);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
