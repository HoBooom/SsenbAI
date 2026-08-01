# Subject Guide ④: Deep Learning (subject.v1)

Read before authoring. Common specs: SKILL.md §5 + `docs/content-schema.md`.

## Goal & reader
Neural-net principles (backprop, optimization) unified with PyTorch practice — an engineer who understands "how the math gets abstracted into the framework."

## Stack profile
- Practice: `pytorch`.
- Principle cells (owned): **backprop · training loop · activations/losses (numpy)** + **attention (④ owns — ⑤ LLM references it)**.
- Tabs: **home turf** — core-concept chapters (training loop, backprop, attention) pair numpy ↔ pytorch (true cell-level 1:1: two expressions of the same "one training step"). Application chapters (CNN, transfer learning) = single pytorch, sequential.
- Execution fully STATIC.

## Cells
Tab cells (core): training loop — numpy tab (`grad → w -= lr*grad`) / pytorch tab (`zero_grad() → backward() → step()` ordering); each tab must stand alone as a block problem.
Single cells (application): CNN architecture assembly (Conv→Pool→FC + shape consistency) · transfer learning (freeze → head swap → fine-tune) · DataLoader setup.
Variants: pytorch 3, numpy (principle) 2 (easy·medium).

## Outputs
Training logs = stream (loss monotone-decreasing tendency; realistic-range gate: CIFAR-10 ≈80% ceiling) · loss curves = chart · shapes = stream. Measured, seed-fixed.

## Distractor veins (medium)
Missing/misplaced `zero_grad()` · missing `model.eval()`/`torch.no_grad()` · softmax on the wrong dim · params not registered with the optimizer · `step` before `backward`.

## Assessment points
`code_reading`: shape tracing through layers, forward prediction. `data_eval_judgment`: loss-curve reading (overfit/divergence/lr too high), train-val gap. `ai_code_verification`: missing train/eval mode, loss-activation mismatch (softmax into BCE).

## Production Lens
**CNN transfer learning + ONNX conversion principles + TensorRT/C++ inference** — before/after latency·throughput table. ④ owns "conversion principles"; ⑥ CV owns "application." `cpp` is PL-only.

## Graph links
Backprop → math (chain rule). **Attention owned here** — ⑤ LLM and ⑥ ViT reference it (primary multi-view target). Convolution ← ⑥ references.

## Rejection causes
Tab pair with mismatched goals · numpy tab that's a token copy of pytorch (must be genuinely different code) · unrealistic metrics · shape-inconsistent full_solution (critical) · unnecessary tabs in application chapters.

## Timing
MVP Beta (2026.08): ⑭ PyTorch training loop · ⑮ CNN & ResNet. Attention chapter is v1 (LLM core prerequisite).
