# 실제 stress 수치와 승인·금지 경계를 같은 evidence packet에서 판정합니다.
# review가 required인 상태는 미승인이므로 다른 gate가 통과해도 release를 막습니다.
import hashlib
import json

risks = {
    "baseline_auc": 0.783,
    "noise_auc": 0.724,
    "corrupted_auc": 0.648,
    "max_stress_drop": 0.150,
    "small_slice_n": 18,
    "minimum_slice_n": 30,
    "adult_rights_use_allowed": False,
    "wdbc_diagnosis_use_allowed": False,
    "fairness_review_status": "required",
}
observed_stress_drop = round(
    risks["baseline_auc"]
    - min(risks["noise_auc"], risks["corrupted_auc"]),
    3,
)

def evaluate(review_status, slice_n):
    return {
        "stress_drop": observed_stress_drop <= risks["max_stress_drop"],
        "slice_support": slice_n >= risks["minimum_slice_n"],
        "use_boundaries": (
            not risks["adult_rights_use_allowed"]
            and not risks["wdbc_diagnosis_use_allowed"]
        ),
        "fairness_review": review_status == "approved",
    }

checks = evaluate(risks["fairness_review_status"], risks["small_slice_n"])
review_counterfactual = {
    status: all(evaluate(status, risks["minimum_slice_n"]).values())
    for status in ("required", "approved")
}
canonical = json.dumps(
    {
        "risks": risks,
        "observed_stress_drop": observed_stress_drop,
        "checks": checks,
        "review_counterfactual": review_counterfactual,
    },
    sort_keys=True, separators=(",", ":"),
)
print(
    "observed stress drop:", f"{observed_stress_drop:.3f}",
    "<=", f"{risks['max_stress_drop']:.3f}",
)
print("checks:", checks)
print("release:", all(checks.values()))
print("failed:", [name for name, passed in checks.items() if not passed])
print("review counterfactual:", review_counterfactual)
print("use boundaries:", {
    "adult_rights_allowed": risks["adult_rights_use_allowed"],
    "wdbc_diagnosis_allowed": risks["wdbc_diagnosis_use_allowed"],
})
print("card sha256:", hashlib.sha256(canonical.encode()).hexdigest())
