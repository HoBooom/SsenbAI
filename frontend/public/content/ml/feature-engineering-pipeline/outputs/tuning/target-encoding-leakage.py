# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · pandas 3.0.3 (tools/viz/.venv)
"""4.4 `-tuning` 재현 재현 — nb-target-encoding-leakage-tuning의 표를 그대로 찍습니다.

ml-10-03-crossfit과 같은 6행·같은 KFold(3, shuffle=True, random_state=42)에서
smoothing 상수 m만 바꿉니다. naive 열은 m이 닿지 않는 열이라 함께 찍어 대조합니다.
실행: tools/viz/.venv/bin/python outputs/tuning/target-encoding-leakage.py
"""
import pandas as pd
from sklearn.model_selection import KFold

df = pd.DataFrame({"cat": ["A", "A", "A", "B", "B", "C"], "y": [1, 1, 0, 0, 1, 1]})
global_mean = df["y"].mean()
naive = df["cat"].map(df.groupby("cat")["y"].mean())
print(f"global mean {global_mean:.3f}")
print("naive 열(어떤 m에도 반응하지 않는 열):", naive.round(3).tolist())

for m in (0, 2, 50):
    oof = pd.Series(index=df.index, dtype=float)
    for train_idx, valid_idx in KFold(3, shuffle=True, random_state=42).split(df):
        stats = df.iloc[train_idx].groupby("cat")["y"].agg(["sum", "count"])
        encoded = (stats["sum"] + m * global_mean) / (stats["count"] + m)
        oof.iloc[valid_idx] = df.iloc[valid_idx]["cat"].map(encoded).fillna(global_mean)
    out = df.assign(naive=naive.round(3), oof=oof.round(3))
    out["copied_y"] = (out["naive"] == out["y"]).map({True: "yes", False: ""})
    a_rows = oof[df["cat"] == "A"].round(3).tolist()
    print(f"\n=== m = {m} ===")
    print(out.to_string(index=False))
    print(f"| m={m} | 범주 A 세 행 {a_rows} | oof 폭 {float(oof.max() - oof.min()):.3f} "
          f"| copied_y yes {int((out['copied_y'] == 'yes').sum())}건 |")
