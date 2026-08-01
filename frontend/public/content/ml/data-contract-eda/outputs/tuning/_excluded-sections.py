# 검증 환경: python 3.13.3 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""2장에서 `-tuning` 셀을 만들지 않은 일곱 절의 실측 근거입니다.

각 절 `-reading` 말미의 한 문단이 인용하는 숫자를 여기서 찍습니다.
후보를 코드에서 고른 뒤 그 절 fixture로 직접 돌려 보고, 출력이 안 움직이거나
움직여도 고를 근거가 없으면 셀을 만들지 않았다는 기록입니다.
실행: tools/viz/.venv/bin/python outputs/tuning/_excluded-sections.py
"""
import hashlib

import pandas as pd

print("=== 2.1 entity-grain-schema — merge how / validate ===")
orders = pd.DataFrame({"InvoiceNo": ["1001", "1002", "1003"],
                       "CustomerID": ["C1", "C1", "C2"],
                       "revenue_gbp": [22.0, 21.0, 28.0]})
customers = pd.DataFrame({"CustomerID": ["C1", "C2"], "Country": ["UK", "FR"]})
for how in ("inner", "left", "right", "outer"):
    joined = orders.merge(customers, on="CustomerID", how=how, validate="many_to_one")
    print(f"  how={how:6} rows {len(joined)} revenue {joined['revenue_gbp'].sum()}")
try:
    orders.merge(customers, on="CustomerID", validate="one_to_one")
except Exception as failure:
    print("  validate='one_to_one' ->", type(failure).__name__)

print("\n=== 2.2 dtype-missing-duplicates — dtype / errors ===")
raw = pd.DataFrame({"passenger_count": ["1", "?", " 2 ", ""],
                    "fare_amount": ["12.50", "18.00", "bad", "9.75"]})
normalized = raw.replace(r"^\s*(\?|NA|N/A)?\s*$", pd.NA, regex=True)
original_missing = normalized.isna().sum()
for dtype in ("Int64", "Float64"):
    parsed = pd.DataFrame({
        "passenger_count": pd.to_numeric(normalized["passenger_count"], errors="coerce").astype(dtype),
        "fare_amount": pd.to_numeric(normalized["fare_amount"], errors="coerce")})
    report = pd.DataFrame({"original_missing": original_missing,
                           "parse_failed": parsed.isna().sum() - original_missing,
                           "valid": parsed.notna().sum()})
    print(f"  dtype={dtype}\n{report.to_string()}")
try:
    pd.to_numeric(normalized["fare_amount"], errors="raise")
except Exception as failure:
    print("  errors='raise' ->", type(failure).__name__)

print("\n=== 2.3 duplicates-schema-drift — drop_duplicates subset ===")
events = pd.DataFrame([
    {"event_id": "E1", "amount": 10, "status": "paid"},
    {"event_id": "E1", "amount": 10, "status": "paid"},
    {"event_id": "E2", "amount": 20, "status": "pending"},
    {"event_id": "E2", "amount": 20, "status": "paid"},
    {"event_id": "E3", "amount": 15, "status": "paid"}])
for subset in (None, ["event_id"]):
    deduplicated = events.drop_duplicates(subset=subset)
    variation = deduplicated.groupby("event_id").nunique(dropna=False)
    conflicting = sorted(variation.index[variation.max(axis=1) > 1].tolist())
    print(f"  subset={subset} rows_after {len(deduplicated)} conflicting {conflicting}")

print("\n=== 2.5 label-agreement-audit — 합의 기준 ===")
annotations = pd.DataFrame({
    "ann_a": ["spam", "ham", "ham", "spam", "ham", "spam"],
    "ann_b": ["spam", "ham", "ham", "ham", "ham", "spam"],
    "ann_c": ["spam", "spam", "ham", "spam", "ham", "ham"]})
distinct = annotations.nunique(axis=1)
top_votes = annotations.apply(lambda row: int(row.value_counts().iloc[0]), axis=1)
print("  행별 서로 다른 label 수", distinct.tolist())
print("  행별 최다 득표수", top_votes.tolist())
print("  만장일치 기준 보류", int((~distinct.eq(1)).sum()),
      "· 2/3 이상 기준 보류", int((top_votes < 2).sum()))

print("\n=== 2.6 sensitive-attributes-pii — zone 정책 ===")
registry = pd.DataFrame([{"column": c, "class": k} for c, k in [
    ("email", "direct_identifier"), ("zip_code", "quasi_identifier"),
    ("race", "protected_attribute"), ("sex", "protected_attribute"),
    ("education", "candidate_feature"), ("hours_per_week", "candidate_feature"),
    ("income_label", "target")]])
for policy in ("audit_only", "restricted", "candidate_review"):
    zone_of = {"direct_identifier": "restricted", "quasi_identifier": "restricted",
               "protected_attribute": policy, "candidate_feature": "candidate_review",
               "target": "target"}
    zone = registry["class"].map(zone_of)
    print(f"  protected_attribute -> {policy:16} "
          f"candidate_review {sorted(registry.loc[zone == 'candidate_review', 'column'])}")

print("\n=== 2.7 bias-and-group-metrics — 반올림 자릿수 ===")
audit = pd.DataFrame({"group": ["Group-A"] * 4 + ["Group-B"] * 4,
                      "actual": [1, 0, 1, 0, 1, 1, 0, 0],
                      "selected": [1, 1, 0, 0, 1, 0, 0, 0]})
for digits in (2, 4):
    line = []
    for name, group_rows in audit.groupby("group", sort=True):
        positives = group_rows[group_rows["actual"] == 1]
        line.append(f"{name} selection_rate {round(group_rows['selected'].mean(), digits)} "
                    f"tpr {round(positives['selected'].mean(), digits)}")
    print(f"  round={digits}: " + " | ".join(line))

print("\n=== 2.8 snapshot-lineage-versioning — hash 알고리즘 / 인코딩 ===")
text = "InvoiceNo,Quantity,UnitPrice\n1001,2,5.00\n1002,3,7.00\n"
payload = text.encode("utf-8")
for algorithm in ("sha256", "sha1", "md5"):
    digest = hashlib.new(algorithm, payload).hexdigest()
    print(f"  {algorithm:6} 자릿수 {len(digest)} bytes {len(payload)} 앞 8자 {digest[:8]}")
print("  encoding='utf-16'로 바꾸면 bytes", len(text.encode("utf-16")))
