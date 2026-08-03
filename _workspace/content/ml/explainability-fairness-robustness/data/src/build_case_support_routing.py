"""Rebuild `support_chain_cases.csv`, the deterministic fixture used by ML 15.9.

Educational audit fixture only. These rows are NOT an extract of Adult, WDBC or any
real customer-support corpus; they exist so that the 15.9 cells can practise
`pd.read_csv` -> schema check -> time-of-availability contract -> failure attribution
without network access.

The file deliberately differs from `routing_cases.csv` (used by 15.7): it carries a
customer grouping key, intake-time features, and the outcome columns that only exist
after a conversation is closed.

Rebuild from the repository root with:

    python3 _workspace/content/ml/explainability-fairness-robustness/data/src/build_case_support_routing.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

rng = np.random.default_rng(15009)
n = 260
n_customers = 168

customer_id = np.array(
    [f"cust_{index:03d}" for index in rng.integers(0, n_customers, size=n)]
)
channel = rng.choice(["web", "app", "email", "chat"], size=n, p=[0.34, 0.30, 0.21, 0.15])
hour = rng.integers(0, 24, size=n)
subject_len = rng.integers(8, 61, size=n)
body_len = rng.integers(40, 901, size=n)
prior_tickets = rng.integers(0, 9, size=n)

ml_risk = np.round(rng.beta(2.1, 3.0, size=n), 3)
retrieval_hits = rng.choice([0, 1, 2, 3, 4], size=n, p=[0.11, 0.17, 0.27, 0.27, 0.18])

# 실제로 상담원이 처리해야 했던 문의인지는 상담이 끝난 뒤에야 확정됩니다.
p_needed = 1.0 / (1.0 + np.exp(-5.4 * (ml_risk - 0.58)))
needed_agent = (rng.random(n) < p_needed).astype(int)

# 상담원이 나간 답변을 고쳐야 했는지, 고객이 다시 문의했는지도 종료 뒤 관측입니다.
p_correction = np.clip(0.16 + 0.34 * (retrieval_hits <= 1) + 0.20 * needed_agent, 0.0, 0.95)
agent_correction = (rng.random(n) < p_correction).astype(int)

p_reopen = np.clip(0.07 + 0.30 * needed_agent + 0.15 * agent_correction, 0.0, 0.95)
reopened = (rng.random(n) < p_reopen).astype(int)

resolution_code = np.where(
    needed_agent == 1,
    rng.choice(["refund", "policy", "account"], size=n, p=[0.42, 0.33, 0.25]),
    rng.choice(["info", "howto", "status"], size=n, p=[0.45, 0.33, 0.22]),
)
escalated_reason = np.where(
    needed_agent == 1,
    rng.choice(["risk", "policy", "customer_request"], size=n, p=[0.5, 0.3, 0.2]),
    "none",
)

frame = pd.DataFrame(
    {
        # 15.7의 `routing_cases.csv`도 `case_id`/`case_###`를 쓰므로, 같은 이름이 두 절에서
        # 다른 문의를 가리키지 않도록 열 이름과 값을 모두 분리합니다(`ticket_id` / `sc_###`).
        "ticket_id": [f"sc_{index:03d}" for index in range(n)],
        "customer_id": customer_id,
        "channel": channel,
        "hour": hour,
        "subject_len": subject_len,
        "body_len": body_len,
        "prior_tickets": prior_tickets,
        "ml_risk": ml_risk,
        "retrieval_hits": retrieval_hits,
        "agent_correction": agent_correction,
        "reopened": reopened,
        "needed_agent": needed_agent,
        "resolution_code": resolution_code,
        "escalated_reason": escalated_reason,
    }
)
frame.to_csv(ROOT / "support_chain_cases.csv", index=False)
print("wrote", ROOT / "support_chain_cases.csv", frame.shape)
