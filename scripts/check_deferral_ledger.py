#!/usr/bin/env python3
"""유예-회수 장부 대조.

어느 절이 무엇을 미뤘고 어느 절이 회수한다고 했는지를 선언해 두고,
**회수한다는 절이 실제로 그 대상을 만드는지**를 그 절의 code cell에서 확인합니다.
`recovered_in` 이 None 이면 "이 장에서 회수되지 않는다"고 문면이 선언한 항목이며,
그 경우 대상 토큰이 어디에도 없어야 정합입니다.

사용: python3 scripts/check_deferral_ledger.py
"""
import json, sys

CH = {"2": "data-contract-eda", "3": "splits-baselines-leakage",
      "4": "feature-engineering-pipeline", "5": "evaluation-tuning-uncertainty"}

# (미룬 절, 미룬 것, 회수 절 or None, 회수 절 code cell에 있어야 하는 토큰)
LEDGER = [
    ("3.1 배타성 검사", "행 배타성 → 개체 배타성", ("3", "ml-03-02-group-split"), "group exclusivity OK"),
    ("3.3 시간검사 ③ available", "feature 가용 시점", ("3", "ml-03-05-feature-time-audit"), "available_at"),
    ("3.3 시간검사 ④ label", "라벨 확정 시각", None, "label_resolved_at"),
    ("4.2 변환 순서 대조", "실행 객체가 없음", ("4", "ml-10-05-pipeline"), "make_pipeline(SimpleImputer(strategy=\"median\"), StandardScaler())"),
    ("4.3 이름 목록 대조", "encoder가 곧 바뀜", ("4", "ml-10-05-pipeline"), "get_feature_names_out"),
    ("5.5 selected_on 게이트", "강제할 자리가 없음", ("5", "MD:nb-model-comparison-harness-prompt"), "selected_on"),
    ("5.5 정렬·동률 대조", "서빙 쪽 명단 장부 없음", None, "kind=\"stable\" 대조"),
]


def code_text(ch, cid):
    nb = json.load(open(f"_workspace/content/ml/{CH[ch]}/notebook.json"))
    if cid.startswith("MD:"):
        for c in nb["cells"]:
            if c["id"] == cid.split(":", 1)[1]:
                return c["source"]
        raise KeyError(cid)
    for c in nb["cells"]:
        if c["id"] == cid:
            return "\n".join(
                v.get("full_solution", "") + "\n" + v.get("static_output", "")
                for im in c["implementations"] for v in im["variants"].values())
    raise KeyError(cid)


def all_text():
    """네 챕터의 **code cell**만 모읍니다 — markdown의 언급은 '대상이 생겼다'가 아닙니다."""
    out = []
    for ch, slug in CH.items():
        nb = json.load(open(f"_workspace/content/ml/{slug}/notebook.json"))
        for c in nb["cells"]:
            if c["type"] != "code":
                continue
            for im in c["implementations"]:
                for v in im["variants"].values():
                    out.append(v.get("full_solution", ""))
                    out.append(v.get("static_output", ""))
    return "\n".join(out)


def main():
    bad = 0
    everything = all_text()
    print(f"{'미룬 절':<24}{'회수 절':<40}{'상태'}")
    for owner, what, rec, token in LEDGER:
        if rec is None:
            # 회수되지 않는다고 선언한 항목: 대상이 정말 어디에도 없어야 합니다.
            ok = token not in everything
            print(f"{owner:<24}{'— (이 장에서 회수 없음)':<40}{'OK' if ok else 'FAIL 대상이 실재함'}")
        else:
            ch, cid = rec
            ok = token in code_text(ch, cid)
            print(f"{owner:<24}{f'{ch}장 {cid}':<40}{'OK' if ok else f'FAIL {token} 없음'}")
        bad += 0 if ok else 1
    print(f"\ndeferral ledger: {'consistent' if bad == 0 else f'{bad} broken'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
