# Item Authoring Standard (assessment.v1) — diagnostics, skill checks, lesson quizzes

Diagnosis is SsenbAI's differentiator — items answer "what am I missing to become an AI engineer." Schema canon: `docs/content-schema.md` §10; gate assertions 17–19 check form; item validity (discrimination, distractor plausibility) is human review.

## 1. What items measure

**AI-engineer thinking, not recall**: does the learner know the role math plays inside a model, can they read and verify code, can they spot data/evaluation traps, can they choose the right next request to an AI? "Pick the definition" recall items are rejected.

`usage` ×2: `diagnostic` (lesson-independent bank, `_workspace/content/assessments/`; MVP Beta target 20–30 items) · `lesson_quiz` (section-end judgment item, lesson `assessment.json`, `bound_section` required; author ≥1 per quiz-able section). One item may serve both.

## 2. Six item types

| item_type | Measures | Authoring point |
|---|---|---|
| `math_model_link` | math concept ↔ model role | ask why the property matters where (e.g. why softmax needs log-sum-exp); computation drills ✗ |
| `code_reading` | reading what code does | `stimulus.code` → predict output/shape/behavior; small + deterministic |
| `data_eval_judgment` | spotting data/eval traps | leakage, imbalance, wrong metric, bad split → identify/choose |
| `ai_code_verification` | verifying AI-written code | plausible-but-flawed stimulus (`intentional_error: true`) → find the risk. **Most era-defining type — weight it heavily** |
| `next_prompt_choice` | AI-collaboration judgment | scenario (e.g. train 98%/val 61%) → best next prompt; bad options = diagnosis-free "더 좋게 해줘" |
| `pipeline_judgment` | production judgment | deploy/serve/retrain/monitor design calls; link Production Lens cases |

## 3. Distractor design — the core of discrimination

- Wrong options must be **plausible mistakes**: common misconceptions, GPT-reliant habits, code that looks right. Obviously-wrong options have no discriminating power (rejection).
- **Every wrong option needs `explanation_md` ("왜 아닌지")** — verification training is the point, so explanations are the item's body. The overall `explanation_md` covers why the answer is right in principle.
- Answer must not telegraph via length/specificity. `single_choice` = exactly 1 correct; `multi_choice` = 1+, stem says "모두 고르세요"; `block_placement` reuses notebook.v1 variant fields.

## 4. Common rules (inherited)

Prose in Korean ~습니다체; math fragments `$...$`-wrapped (raw TeX rejected). `stimulus.code`: AST-parseable, small, deterministic (no random/file I/O/network); deliberately flawed code marked `intentional_error: true`. `difficulty` easy(recall-apply)→medium(applied judgment)→hard(compound diagnosis) — same vocabulary as cell graduation but a separate axis. Scoring is deterministic (choice/slot matching, zero LLM).

## 5. concept_tags — recommendation accuracy depends on these

Every item: `concept_tags[]` ≥1, form `{track}.{concept-slug}` (e.g. `ml.overfitting`). **Tags must exist in the curriculum** — diagnosis-to-chapter recommendations and weakness review queues follow them; a wrong tag = a wrong recommendation. The canonical dictionary grows from curriculum.json `key_concepts` (register there first for new tags). `binds_lesson` may pin the recommended starting chapter.

## 6. Diagnostic bank composition (MVP Beta 20–30 items)

All 6 types present (≥2 each recommended); `ai_code_verification`·`next_prompt_choice` weighted up. Tag distribution must support per-area readiness (math / ML basics / code / data·eval / production). 1–2 min per item, ≤30 min total (protects the 50%+ completion hypothesis). Record bank design intent in `_workspace/content/assessments/notes.md`.

## 7. Rejection criteria (shared with content-reviewer)

Recall-only items · non-plausible distractors · missing wrong-option explanations · answer-telegraphing option sets · tags absent from curriculum · mixed prose register / raw TeX · non-deterministic stimulus code · stem/answer_format mismatch (multi_choice without "모두 고르세요").
