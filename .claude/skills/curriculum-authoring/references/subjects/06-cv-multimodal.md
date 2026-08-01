# Subject Guide ⑥: CV·Multimodal (subject.v1)

Read before authoring. Common specs: SKILL.md §5 + `docs/content-schema.md`.

## Goal & reader
Practical image deep learning (augmentation, transfer learning, evaluation) + basic image-text multimodal sense (embedding alignment).

## Stack profile
- Practice: `pytorch` · `torchvision` (CLIP family reuses `transformers`).
- Principle cells: **none owned** — convolution principles are ④ DL's (multi-view; **duplication banned**).
- Tabs banned. Execution fully STATIC.

## Cells
Augmentation pipeline assembly (`transforms.Compose` order: resize → crop → flip → normalize — the order IS the problem) · transfer learning (load pretrained → freeze → head swap → fine-tune loop) · evaluation (per-class metrics, confusion-matrix reading) · **multimodal**: image/text embedding extraction → similarity matrix → nearest-match assembly (CLIP).

## Outputs
- **`image` type in earnest**: augmentation before/after (both committed as .webp/.png with reproduction source), prediction visualizations.
- Predictions + confidence = table · similarity matrix = table · training logs = stream (realistic-range gate).

## Distractor veins (medium)
Label-destroying augmentation (vertical flip on digits/letters) · normalize with test statistics (must be train) · resize/crop order errors · full fine-tune without freezing (on small data).

## Assessment points
`data_eval_judgment`: is this augmentation right for this data; metric choice under class imbalance. `ai_code_verification`: GPT code with wrong normalize stats, augmentation applied to val/test. `pipeline_judgment`: transfer vs scratch under scarce data.

## Production Lens
**ONNX/TensorRT inference applied** to the transfer-learned model — split with ④ (④ = conversion principles, ⑥ = application). Before/after comparison table.

## Graph links
Convolution/receptive fields → ④ (multi-view). Embedding similarity → math (dot product). CLIP alignment ↔ ⑤.

## Rejection causes
Duplicated convolution theory · image outputs without reproduction source · label-destroying augmentation in an answer block (critical) · unrealistic metrics.

## Timing
Post-v1 specialization branch. Diagnostic-tag coverage constraint applies (no tags before publication).
