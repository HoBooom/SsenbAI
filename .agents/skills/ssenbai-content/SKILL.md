---
name: ssenbai-content
description: "Codex orchestrator for SsenbAI learning-content authoring & operations. For 레슨·코스·문항 작성, 콘텐츠 업데이트, 난이도 보완, 커리큘럼 확장, 검수 반려분 수정 — coordinates author → independent reviewer to produce human-review-ready content. MVP uses block-placement cells + static_output; golden/AI-compiler work is post-P-Gate. Implementing the CMS/APIs in code is ssenbai-dev."
---

# SsenbAI Content Orchestrator — Codex

Process: **scope check → author → structure/block validation → independent educational review → human-review-ready**.

> Implementing the content-management system in code is `ssenbai-dev`. This skill authors/edits actual content data.

## Required context

Always read `curriculum-authoring`, `content-pipeline`, `docs/content-schema.md`. Per task also read:

- math: `curriculum-authoring/references/math-track.md` · programming/data: `references/programming-data-track.md` · ML: `references/ml-track.md`
- items/diagnostics/quizzes: `references/assessment-authoring.md`
- per-subject practice: the matching `references/subjects/*.md`
- editing existing content: the whole target lesson + prior review notes

## Current MVP contract

- Concept body = single `body` per section; new authoring uses `body.flow`.
- Practice = block-placement cells on `implementations[]`.
- practice = easy/medium/hard variants; scratch may have 2 per policy.
- Every variant has `full_solution`, `slots`, `block_split`, `static_output`, `reveal_on_complete`.
- `distractors` medium-only, count matched to answer blocks.
- Runtime is STATIC — no LLM/GPU/golden generation.
- Final approval & publication belong to human reviewer/publisher roles.

## Codex role operation

| Role | Order | Responsibility |
|---|---|---|
| `curriculum-author` | 1 | author/edit only the requested scope; self-check consistency |
| `content-reviewer` | 2 | independently read the result; review structure + educational quality |
| `ai-compiler-engineer` | post-P-Gate only | golden generation, determinism correction |

Run `curriculum-author` first; start `content-reviewer` as a new task once results exist. Give the reviewer only the content, schema, and criteria — never the intended answers or expected verdict. The reviewer is read-centric: returns specific rejections, doesn't fix defects itself.

Parallelize multiple authors only when lesson-file ownership is fully disjoint within slot limits. Shared curriculum/index files get exactly one writer.

## Procedure

### 1. Scope
- Distinguish new authoring vs partial fix. Partial fixes touch only the named sections/cells/variants.
- Resolve ambiguity from existing files/curriculum when possible; ask the user only for choices that change learning goals.

### 2. Author
- Follow curriculum + subject guides for concepts, visuals, code, items.
- Math follows intuition → definition → depth → `### 코드로 확인하기`; no forced code in narrative sections.
- Visuals per difficulty point, 0–N; keep sources with artifacts.
- `static_output` = seed-fixed measured values, or clearly illustrative output.

### 3. Automated/structural validation
- Check schema required fields, `full_solution`↔`block_split` reconstruction, slot/block ids, distractor policy, reveal timing.
- If a save/seed roundtrip exists, confirm deep-diff 0.
- Never forward failing content to educational review.

### 4. Independent pre-review
- Read concept↔practice together: misconception risk, explanation depth, ~습니다체, graduation-readiness, distractor discrimination, static_output realism.
- Math extra: flow rhythm, visual accuracy, subheading structure, code necessity.
- Verdicts pass/conditional/reject with `file·section·cell + problem + direction`.
- Rejections go back to the author as a followup task; re-verify by the same criteria. Cap loops at ~2–3.

### 5. Human-review preparation
- Record automated-gate results separately from agent pre-review.
- Name the educational judgments humans must make.
- Never set `approved`/`published` before human approval.

## Forbidden

- Golden generation / AI-compiler / LLM verification before P-Gate
- New easy/master depth splits
- Wholesale rewrites of approved content
- Presenting agent pre-review as human review
- Claude's `TeamCreate`·`TaskCreate`·`TaskGet`·`TeamDelete` syntax — 사용 금지 (Codex roles run as sequential/followup tasks)
