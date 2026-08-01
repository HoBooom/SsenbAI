# Subject Guide ⑩: Deploy·Ops (subject.v1)

Read before authoring. Common specs: SKILL.md §5 + `docs/content-schema.md`. **Different practice-form mix from every other subject.**

## Goal & reader
Turning models into services — serving, containerization, optimization, monitoring. The convergence point of every other subject's Production Lens. Especially attractive to persona C (career-switching developers).

## Stack profile
- Practice: `dockerfile` · `yaml` · `cli` · `python` (FastAPI) · `onnx` (+`cpp` advanced).
- Principle cells: **none** — "why this architecture" belongs to concept prose + architecture diagrams (reusing applied.json nodes/edges).
- Tabs banned. Execution fully STATIC.

## Cells — the form mix is the point
Code cells + **config-file block placement** + architecture diagrams + **the highest judgment-item share of any subject**.

- FastAPI inference endpoint assembly: model load (at app start) → request schema → preprocess → infer → respond.
- **Dockerfile layer-order assembly**: base → deps COPY+install → source COPY → run — cache-efficiency ordering IS the problem (works as deterministic text matching).
- YAML config assembly (service definition, resource limits) · CLI ordering (build → tag → push → deploy) · ONNX export → inference session.

## Outputs
CLI output = stream · response JSON = stream · **before/after latency·throughput comparison = table** (measured; record the measurement environment in notes) · architecture = applied.json graph (mermaid derived).

## Distractor veins (medium)
Frequently-changing source COPY near the top of the Dockerfile (cache busting) · model load inside the request handler (cold start) · deploys without health checks · containers without resource limits.

## Assessment points — `pipeline_judgment` home turf
Bottleneck diagnosis (preprocess/model/network, given measurements) · rollback strategy choice · monitoring-metric choice (latency vs accuracy drift) · **batch vs realtime inference** (links ⑨'s PL) · `ai_code_verification`: concurrency/memory issues in GPT serving code.

## Production Lens
**This subject effectively IS the PL — no separate PL section** (avoid duplication). Other subjects' PLs (③ XGBoost pipeline, ④⑥ ONNX/TensorRT, ⑤ RAG serving, ⑨ batch inference) converge here; use multi-view in reverse (reference each PL case while studying ⑩).

## Graph links
ONNX → ④ · RAG serving → ⑤ · batch inference → ⑨ · C++ inference only in ④'s PL and here.

## Rejection causes
Cold-start pattern in an answer (critical) · cloud-vendor-specific narration (stay neutral) · performance tables without measurement environment · chapters with assembly cells but no judgment items (mandatory here).

## Timing
Post-v1. Diagnostic-tag coverage constraint applies.
