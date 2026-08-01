---
name: content-pipeline
description: "SsenbAI learning-content CI/CD standard — lifecycle state machine (draft→in_review→approved→published), [MVP] quality gates (schema + block-consistency validation → human review → publish), content_version management, hybrid storage (CMS UI + git content-as-code), review queue & RBAC. Golden generation / auto-verification / cache invalidation are [future — AI compiler]. MUST use for content state-machine, publishing, review-queue, content CI/CD, or content_version work. Shared by backend·frontend·content teams."
---

# Content Pipeline — Learning-Content CI/CD Standard

[MVP] code cells are block-placement fill-ins with authored `static_output`; verification is deterministic slot matching, so no LLM/golden/cache. Content "build+test+deploy" = **validate (schema + block consistency) → human review → version bump (content_version++) + redeploy**.

> Core principle: **automated gates are the content test suite.** Content with broken schema/block consistency never reaches the human queue; humans focus on educational judgment, machines guarantee consistency.
> [Future — AI compiler]: golden generation, mathematical auto-verification, and cache invalidation join the pipeline only at that gated phase.

## 1. Lifecycle state machine

```
draft ──submit──▶ in_review ──approve──▶ approved ──publish──▶ published
  ▲                   │                                            │
  └──changes_requested┘          new version (content_version++) ◀─┘
```

| State | Meaning | Visibility |
|---|---|---|
| `draft` | authoring | author only |
| `in_review` | gates passed, queued | author·reviewer |
| `approved` | human-approved, awaiting publish | author·reviewer·publisher |
| `published` | learner-visible | everyone |

All transitions live in an explicit transition map (QA verifies no rogue/dead transitions).

## 2. Quality gates (CI/CD)

```
1. Author       CMS UI (DB draft) or git PR (markdown + notebook JSON)
2. Validate(CI) schema · AST parse · block consistency (full_solution↔block_split) ·
                distractors medium-only · static_output+reveal_on_complete · 2-axis difficulty ·
                variant policy (practice 3 / scratch 2) · typed outputs[] format/assets ·
                graduation-readiness · implementation-array & stack-enum checks ·
                concept-body completeness (flow or legacy body_md; new depth.easy/master rejected) ·
                flow/legacy exclusivity · viz sandbox + no external network · mathcheck exit 0 ·
                model-lesson applied.json consistency · assessment assertions 17–19
3. Human review review queue (review_tasks). NFR: 100% human approval. content-reviewer pre-review
4. Publish(CD)  status→published · content_version++ · redeploy · staging→prod
5. Observe      build status · review backlog · retention (D1/D7, difficulty progression depth)
```

Stage 2 triggers on merge/submit; failures bounce to the author with specifics, never onto the queue. Full assertion detail: **`references/quality-gates.md`**. [Future — AI compiler] inserts Golden-Gen + Auto-Verify between stage 2 and human review, reusing the `ai-compiler-engine` engine (no duplicate implementations).

## 3. Hybrid storage (CMS UI + git)

Two entry points converge on one pipeline: CMS UI (DB draft → serialized to the content-as-code repo on submit → pipeline) and git PR (GitHub Actions runs the same gates). `content_version` derives from git SHA or DB sequence so both stay consistent; git serialization provides audit/diff/rollback. Workflow template: `assets/content-ci.yml`.

## 4. Data model

Consistent with `system-architecture`: `courses`/`lessons`/`cells` carry `status`, `content_version`, `created_by`, `updated_at`; cell variants hold the block-placement fields. `content_versions` (history/rollback/audit): content_id, type, version, git_sha, author, summary, committed_at, snapshot_ref. `review_tasks` (queue): content_id, version, status(pending/approved/rejected/changes_requested), reviewer, auto_check_result(jsonb), notes. [Future] `golden_outputs` keyed 1:1 with the cache key — MVP unused.

## 5. Versioning ([future] cache invalidation)

- [MVP] publish → `content_version++` → redeploy. Rollback = re-promote a prior version from `content_versions`.
- [Future — AI compiler] publish orphans old goldens; new goldens warm the cache at publish (first learner still hits 0 LLM calls); old goldens kept for rollback then GC'd — never hard-deleted.

## 6. CRUD rules

Create/update always starts at `draft` and walks the pipeline. Learner-facing reads expose only `status='published'` at the current `content_version` (unpublished visible only to author/reviewer/publisher roles). Delete = soft delete (`deleted_at`) + history; prefer a deprecation flag for published content (learner progress depends on it).

## 7. RBAC (internal)

`author` (write/submit) / `reviewer` (approve/reject) / `publisher` (publish). Optional self-review block. Instructor authoring is Phase-3 follow-up with strengthened gates.

## 8. Observability

[MVP] build status, review backlog (`review_tasks` pending), retention (D1/D7, difficulty depth) on the admin dashboard; runtime LLM cost is 0. [Future] adds golden coverage + per-execution LLM cost (`llm_usage_logs`).

## Interface cautions (QA targets)

- Every `status` update exists in the transition map; no missing intermediate→final transitions.
- [MVP] read/verify paths filter `published` + current `content_version` exactly (no unpublished leaks); block-verification responses honor `reveal_on_complete`.
- [Future] engine cache-key components ↔ `golden_outputs` columns 1:1 (mismatch = permanent cache miss).
