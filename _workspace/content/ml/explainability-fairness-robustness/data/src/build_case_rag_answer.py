"""Rebuild the two deterministic RAG fixtures used by ML 15.11.

`rag_retrieval_eval.csv` and `rag_answer_gate.csv` are educational audit fixtures.
They are NOT an extract of Adult, WDBC, or any real document corpus, and no
embedding model, retriever, reranker or LLM is called anywhere in this chapter.
Every retrieval rank, citation count and permission flag below is a number this
script writes down so that the 15.11 cells can practise
`pd.read_csv` -> schema check -> recall / abstention accounting without network
access and without an inference stack.

Rebuild from the repository root with:

    python3 _workspace/content/ml/explainability-fairness-robustness/data/src/build_case_rag_answer.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

rng = np.random.default_rng(15011)
n_query = 60

lang = rng.choice(["ko", "en"], size=n_query, p=[0.65, 0.35])
dept = rng.choice(["hr", "legal", "product"], size=n_query, p=[0.35, 0.25, 0.40])
query_id = [f"q_{index:03d}" for index in range(n_query)]

# latent per-query retrieval difficulty; English queries are harder because the
# fixture corpus is mostly Korean.
difficulty = rng.beta(2.0, 3.0, size=n_query) + np.where(lang == "en", 0.22, 0.0)

CONFIG_STRENGTH = {"bm25": 0.55, "dense": 1.00, "dense_rerank": 1.55}


def draw_rank(diff: float, strength: float, draw: float) -> int:
    """Rank of the required evidence document, or -1 when outside the top 20."""
    quality = max(0.02, (1.0 - diff) * strength)
    # geometric-style tail: better quality -> far more mass on rank 1..5
    rank = int(np.floor(np.log(1.0 - draw) / np.log(max(0.02, 1.0 - quality * 0.62)))) + 1
    return rank if 1 <= rank <= 20 else -1


rows = []
rank_by_query = {}
for config, strength in CONFIG_STRENGTH.items():
    draws = rng.random(n_query)
    restricted = rng.integers(0, 5, size=n_query)
    for index in range(n_query):
        rank = draw_rank(float(difficulty[index]), strength, float(draws[index]))
        rows.append(
            {
                "query_id": query_id[index],
                "lang": lang[index],
                "dept": dept[index],
                "config": config,
                "required_rank": rank,
                "restricted_candidates": int(restricted[index]),
            }
        )
        if config == "dense_rerank":
            rank_by_query[query_id[index]] = rank

retrieval = pd.DataFrame(rows)
retrieval.to_csv(ROOT / "rag_retrieval_eval.csv", index=False)
print("wrote", ROOT / "rag_retrieval_eval.csv", retrieval.shape)

# --- answer gate fixture -------------------------------------------------
answer_sentences = rng.integers(3, 7, size=n_query)
evidence_rank = np.array([rank_by_query[qid] for qid in query_id])
found = (evidence_rank >= 1) & (evidence_rank <= 5)

# supported sentence count: strong when the evidence document was actually
# retrieved near the top, weak otherwise.
support_ratio = np.where(found, rng.uniform(0.55, 1.0, size=n_query), rng.uniform(0.0, 0.6, size=n_query))
supported_sentences = np.minimum(answer_sentences, np.round(answer_sentences * support_ratio)).astype(int)

# most documents are re-indexed within the week; a minority lags behind.
fresh = rng.random(n_query) < 0.78
index_age_days = np.where(fresh, rng.integers(0, 8, size=n_query), rng.integers(8, 35, size=n_query))

action_requested = rng.choice(["read", "change"], size=n_query, p=[0.82, 0.18])
restricted_in_context = rng.random(n_query) < 0.10

coverage = supported_sentences / answer_sentences
p_risky = 0.06 + 0.55 * (1.0 - coverage) + 0.18 * (~found)
risky_answer_actual = (rng.random(n_query) < p_risky).astype(int)

# a generator attaches a citation marker to most sentences, including sentences the
# cited document does not actually support. cited >= supported by construction.
unsupported = answer_sentences - supported_sentences
cited_sentences = supported_sentences + rng.binomial(unsupported, 0.7)

answer = pd.DataFrame(
    {
        "query_id": query_id,
        "lang": lang,
        "dept": dept,
        "evidence_rank": evidence_rank,
        "answer_sentences": answer_sentences.astype(int),
        "cited_sentences": cited_sentences.astype(int),
        "supported_sentences": supported_sentences,
        "index_age_days": index_age_days.astype(int),
        "action_requested": action_requested,
        "restricted_in_context": restricted_in_context,
        "risky_answer_actual": risky_answer_actual,
    }
)
answer.to_csv(ROOT / "rag_answer_gate.csv", index=False)
print("wrote", ROOT / "rag_answer_gate.csv", answer.shape)
