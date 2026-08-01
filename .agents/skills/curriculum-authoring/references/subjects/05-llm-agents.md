# Subject Guide ⑤: LLM·Agents (subject.v1)

Read before authoring. Common specs: SKILL.md §5 + `docs/content-schema.md`.

## Goal & reader
Engineering that *uses* LLMs — prompt/context design, RAG, agent composition, and **the power to verify outputs**. Practice targets "using models and building systems," not training. Persona B's (GPT-reliant self-learner) key growth zone.

## Stack profile
- Practice: `transformers` (open-model loading, tokenizers) + `openai_compat_api` (chat.completions shape — industry-standard interface, no vendor lock-in).
- Principle cells: **none owned** — attention is ④ DL's (multi-view: LLM body ↔ DL attention section). In-subject principle content = reading tokenization results, temperature/top-p effect comparisons (static example outputs).
- Tabs banned. Execution fully STATIC (API calls / GPU inference were never runnable — static outputs are most natural here).

## Cells
**RAG pipelines are the best fit for block placement** — the ordering IS the problem.
Representative: RAG assembly (chunk → embed → index → retrieve → assemble context → generate) · prompt composition (system + context + user question order/roles) · agent tool-call loop (declare tools → decide to call → inject result → re-call/stop) · tokenizer use (encode → inspect → decode).

## Outputs — `is_illustrative` in force
- **Model responses / retrieval results = `is_illustrative: true` required** → renderer badges "예시 출력 — 실행마다 달라질 수 있어요". Unbadged LLM output = rejection.
- Tokenization results / embedding similarities are deterministic → no badge. **Letting learners SEE the deterministic-vs-illustrative split is itself verification training.**

## Distractor veins (medium)
Whole document stuffed without chunking · retrieval results placed before system instructions (instruction dilution) · blind re-calls without verifying tool results · unbounded conversation-history accumulation.

## Assessment points
`next_prompt_choice`: **home turf** — bad options are diagnosis-free "더 좋게 해줘" requests. `pipeline_judgment`: RAG vs fine-tuning, chunking strategy, re-indexing on embedding-model swap. `ai_code_verification`: spotting prompt-injection-vulnerable context assembly.

## Production Lens
**LLM RAG serving pipeline** — vLLM, caching, token cost structure (concepts). General ops practice → ⑩.

## Graph links
Attention → ④ (multi-view). Embeddings/similarity → math (dot product, cosine). Multimodal embeddings ↔ ⑥.

## Rejection causes
Missing `is_illustrative` (critical — breeds misconceptions) · vendor-specific SDK syntax beyond the openai-compatible shape · duplicated attention theory (reference ④) · hardcoded trendy model names (separate as Trend-grade content).

## Timing
Official Launch v1 (2026.11–12) core. Diagnostic tags must not point here until v1 publication (coverage constraint).
