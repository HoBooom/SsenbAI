#!/usr/bin/env python3
"""
dev-ledger 직군별/태그별 파생 뷰 생성기.

진실원천 = phase-*.json (기능 + 레이어 중첩, Option A).
이 스크립트는 그 소스에서 직군별(by-discipline/) · 횡단 태그별(by-tag/) 뷰를 생성한다.
파생 뷰는 직접 편집하지 말 것 — 소스 변경 후 `python3 gen-views.py`로 재생성한다.

결정론: 정렬 고정 + 타임스탬프 없음 → 재실행 시 바이트 동일.
"""
import json
import glob
import os
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
WARNING = "AUTO-GENERATED — gen-views.py로 재생성. 직접 편집 금지. 소스: phase-*.json"


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh, object_pairs_hook=OrderedDict)


def dump_json(path, obj):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def main():
    index = load_json(os.path.join(HERE, "index.json"))
    queues = index["disciplines"]["queues"]
    tags = index["disciplines"]["cross_cutting_tags"]

    # 소스 수집 (index 제외, 파일명 정렬 → 결정론)
    features = []
    for f in sorted(glob.glob(os.path.join(HERE, "phase-*.json"))):
        for feat in load_json(f).get("features", []):
            features.append(feat)

    total_layers = sum(len(f.get("layers", {})) for f in features)

    os.makedirs(os.path.join(HERE, "by-discipline"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "by-tag"), exist_ok=True)

    # ---- 직군별 뷰 ----
    emitted = 0
    for q in queues:
        items = []
        for feat in features:
            layer = feat.get("layers", {}).get(q)
            if layer is None:
                continue
            items.append(OrderedDict([
                ("feature_id", feat["id"]),
                ("title", feat.get("title", "")),
                ("priority", feat.get("priority")),
                ("phase", feat.get("phase")),
                ("feature_status", feat.get("status")),
                ("depends_on", feat.get("depends_on", [])),
                ("tags", feat.get("tags", [])),
                ("layer", OrderedDict([
                    ("status", layer.get("status")),
                    ("scope", layer.get("scope")),
                    ("verification", layer.get("verification", [])),
                    ("evidence", layer.get("evidence", [])),
                ])),
            ]))
        items.sort(key=lambda x: (x["priority"] is None, x["priority"]))

        summary = OrderedDict()
        for st in ("not_started", "in_progress", "blocked", "passing"):
            summary[st] = sum(1 for it in items if it["layer"]["status"] == st)
        summary["total"] = len(items)

        view = OrderedDict([
            ("_generated", True),
            ("_source", "phase-*.json"),
            ("_warning", WARNING),
            ("discipline", q),
            ("summary", summary),
            ("tasks", items),
        ])
        dump_json(os.path.join(HERE, "by-discipline", f"{q}.json"), view)
        emitted += len(items)
        print(f"  by-discipline/{q}.json: {len(items)} tasks")

    # ---- 횡단 태그 뷰 ----
    for tag in tags:
        feats = [f for f in features if tag in f.get("tags", [])]
        feats.sort(key=lambda f: (f.get("priority") is None, f.get("priority")))
        if not feats:
            continue
        items = [OrderedDict([
            ("feature_id", f["id"]),
            ("title", f.get("title", "")),
            ("priority", f.get("priority")),
            ("phase", f.get("phase")),
            ("feature_status", f.get("status")),
            ("layers", list(f.get("layers", {}).keys())),
            ("depends_on", f.get("depends_on", [])),
        ]) for f in feats]
        view = OrderedDict([
            ("_generated", True),
            ("_source", "phase-*.json"),
            ("_warning", WARNING),
            ("tag", tag),
            ("count", len(items)),
            ("features", items),
        ])
        dump_json(os.path.join(HERE, "by-tag", f"{tag}.json"), view)
        print(f"  by-tag/{tag}.json: {len(items)} features")

    # ---- 무손실 단언 ----
    assert emitted == total_layers, f"LOSS: emitted {emitted} != source layers {total_layers}"
    print(f"\nOK: {len(features)} features, {total_layers} layer-tasks → {emitted} emitted (무손실)")


if __name__ == "__main__":
    main()
