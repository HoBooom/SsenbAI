# Subject Guide ①: Programming·Data for AI (subject.v1)

Read before authoring this subject's lessons. Common specs: SKILL.md §5 + `docs/content-schema.md`. Concept-body standard: `programming-data-track.md`.

## Goal & reader
Tool foundations for AI — "hands that manipulate data in code." Roadmap stage 1; persona D's first practice contact; prerequisite for every later subject.

## Stack profile
- Practice: `python` → `numpy` → `pandas` → `sql` → `matplotlib` (staged within the subject).
- Principle cell (owned): **vectorization/broadcasting — the subject's ONLY principle cell.** View-vs-copy and indexing live inside practice cells.
- Tabs: **only the vectorization cell** (python loop ↔ numpy array — genuine cell-level 1:1; the comparison IS the goal). Anything else = rejection.
- Execution fully STATIC.

## Cells
Sequential default. Tools subject → thin principle/practice boundary — **don't manufacture principle cells**. Notebook-flow lesson types + continuity rules: `programming-data-track.md` §7.

Representative: pandas cleaning-chain assembly (missing → dtype → aggregate order) · SQL assembly (**schema presented as stimulus — schema-less SQL rejected**; JOIN+GROUP BY → result table output) · chart assembly → `image` output (rendered locally, committed) · vectorization tab cell (each tab an independent block problem). SQL dialect-neutral; charts matplotlib only.

## Outputs
table (pandas/SQL) · image (charts — committed .webp/.png + reproduction source) · stream. Reproducibility rules (seed/data fixed, command in notes).

## Distractor veins (medium)
`inplace=True` confusion · SettingWithCopy · LEFT/INNER JOIN swap · pointless pre-aggregation sort · shallow copy corrupting the original.

## Assessment points
`code_reading`: chain-result / JOIN-row-count / broadcast-shape prediction. `data_eval_judgment`: drop-vs-impute distorting distributions. `ai_code_verification`: GPT pandas code whose mutation silently doesn't apply.

## Production Lens
Optional single chapter (pipeline structure reading); fine to omit.

## Graph links
numpy tensor sense ↔ math (data representation); subject ⑨ references this subject's behavior-log handling.

## Rejection causes
Forced principle cells · schema-less SQL · unregistered stacks · sourceless image outputs · tab overuse.

## Timing
MVP Beta (2026.08): ⑧ NumPy·tensor sense, ⑨ pandas·cleaning. SQL/chart chapters are v1.
