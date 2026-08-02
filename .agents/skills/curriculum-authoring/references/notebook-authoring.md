# Notebook authoring — the practice area ("코드로 이해하기")

Load with `curriculum-authoring` whenever revising `notebook.json`. The practice area is where a learner who missed part of the concept still reaches working competence. Surrounding learner prose is Korean `~습니다체`; the prompt specimen alone uses the casual voice people actually use with AI.

## Decide whether practice belongs

Do not manufacture cells for concept-only decisions. Ask: *would a reader be unable to do this without practice?* If no, omit `binds_cells`. ML ch.1 is deliberately concept-only.

## One group = one train of thought

Where a section has practice, write one problem-solving sequence:

1. **상황** `-situation` — work request, dataset/shape/grain, missing facts, deadline or capacity.
2. **후보와 판단** `-approach` — at least two credible choices, each one's local cost, then the pick.
3. **구조** `-structure` — pipeline/folder/artifact/serving wiring for this system.
4. **프롬프트 + 하네스** `-prompt` — a real conversational prompt, immediately followed by the task-spec `.md` that governs generated code. Never add a retrospective 작업 기록.
5. **코드** — comments explain why; each code cell has a lead-in.
6. **결과** `outputs[]` — typed render output; `static_output` remains the fallback/golden.
7. **읽는 법** `-reading` — risky code lines, decisive output values, and judgment.
8. **하이퍼파라미터/파라미터 조정** `-tuning` — only when a value genuinely changes this section's output.
9. **실수** `-pitfalls` — recurring mistake, code form, symptom.

## Prompt + harness format (`-prompt`)

The prompt is not a contract document. Write 1–4 natural sentences that a practitioner would actually type: informal endings such as `~해줘`, `~로 만들어 줘`, `~이면 좋겠어`, or concise noun endings are intentional. It must name the current problem and the section's concept-critical move; avoid a disguised requirement list.

Use this exact visual marker; only `prompt >` receives color:

```markdown
### 프롬프트

<span data-color="primary">**prompt &gt;**</span> {casual real-world request}
```

Move the former contract/requirements/prohibitions into the harness directly below. The harness is a forward-looking task file a coding agent reads, not an experiment diary, decision record, CI gate, or prose about a document. Show the actual copyable `.md`:

````markdown
### 하네스 — {task name}

```markdown
# {task}.md
## 상황
## 계약
## 요구
## 금지
```
````

Preserve only truthful, task-relevant clauses. Delete all `작업 기록`, `실험 과정`, `후보에 있던 것`, `고른 것과 그 이유`, and retrospective date sections. End the cell with `**아래 셀** — …`.

## Reading format (`-reading`)

Use scannable narrative bullets, not an essay wall. Put executable lines in fenced code areas instead of coloring or quoting full lines inline:

````markdown
### 읽는 법 — {judgment}
**코드에서 먼저 볼 곳**
```python
{one or two exact lines from full_solution}
```
- **위험** — where a silent bug hides and why.
**출력에서 확인할 값**
```text
{exact measured output}
```
- **판정** — what those values prove, and what they do not prove.
````

Short identifiers may remain inline; complete code/output lines must use `python`/`text` fences. Use 2–5 descriptive bullets with sentence endings, not fragment-only checklists.

## Parameter-adjustment format (`-tuning`)

Open with why the first run is only a starting point. Show the exact parameter line in a `python` fence, then a measured three-setting comparison table, then close with descriptive bullets: **변화**, **대가**, **결정**. Use `하이퍼파라미터 조정` for estimator/search settings and `파라미터 조정` for authored constants/display settings.

- Include only values whose change affects this section's output and creates a real trade-off.
- Measure all three settings via deterministic `outputs/tuning/<section-id>.py`; never invent results.
- End on the setting placed in config and its task-grounded reason, not the maximum metric.
- Omit `-tuning` when nothing qualifies; do not pad.

## Fixed contracts

- The markdown immediately before every code cell ends with `**아래 셀** — …`.
- `-situation`: `## <N.M> 실습 — …`, `### 상황 — …`, a **데이터 상황** table, then literal **요청**.
- Two code cells require a `-bridge`; data swaps must be explicit.
- `-pitfalls`: `실수 | 코드에서의 모습 | 증상`; the middle column contains actual code form.
- Never rename existing cell ids. Preserve `block_split.blocks == slot answers`, unique contiguous answers, and document order.
- Code `static_output` byte-matches a real run. Every non-figure line is recoverable from `outputs[]`.
- Image output uses deterministic matplotlib files; `static_output` ends with `[matplotlib figure] …`.

## Checks before handoff

1. `binds_cells` set equals notebook ids; no duplicate or multiply-bound cells.
2. Every `-prompt` has one colored `prompt &gt;`, one harness, zero `작업 기록`; prompt voice is conversational and situation-specific.
3. Every `-reading` has `python` and `text` code areas plus descriptive judgments; every `-tuning` has an exact parameter fence and measured table.
4. Code-cell payload (`full_solution`, slots, block split, outputs) is byte-identical in markdown-only rounds.
5. Run validators, `python3 scripts/sync-viz-assets.py`, open the rendered page, and inspect narrow/wide layouts.
