#!/usr/bin/env python3
"""9장 본문 code 블록과 동일한 예제 데이터 재생성 (seed 42).

분포·관계 시각자료(amount-distribution-states, age-amount-relation-states)가
본문 출력과 같은 숫자를 쓰도록 하기 위한 공용 소스. 본문 §1~§2 code 블록의
생성·주입·중복제거·센티널 처리를 그대로 재현한다.
"""
import numpy as np
import pandas as pd


def build():
    rng = np.random.default_rng(42)
    n = 200
    age = rng.integers(20, 61, n)
    orders = pd.DataFrame({
        "order_id": np.arange(1, n + 1),
        "user_id": rng.integers(1, 61, n),
        "order_ts": pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 90, n), unit="D"),
        "region": rng.choice(["seoul", "busan", "other"], n, p=[0.5, 0.3, 0.2]),
        "channel": rng.choice(["app", "web"], n),
        "age": age.astype(float),
        "amount": np.round(np.exp(2.6 + 0.02 * age + rng.normal(0, 0.5, n)), 2),
    })
    orders["is_refunded"] = (
        rng.random(n) < 1 / (1 + np.exp(-(orders["amount"] - 45) / 12))
    ).astype(int)

    orders.loc[[3, 17, 22, 41, 58, 77, 90, 101, 133, 150, 168, 181], "age"] = np.nan
    orders.loc[[8, 52], "age"] = 999.0
    orders.loc[[11, 60, 95, 140, 172], "region"] = None
    df = pd.concat([orders, orders.iloc[[5, 6, 90]]], ignore_index=True)

    clean = df.drop_duplicates().copy()
    clean.loc[clean["age"] > 100, "age"] = np.nan
    return clean


if __name__ == "__main__":
    d = build()
    print(d.shape, round(d["amount"].max(), 2), d["is_refunded"].mean())
