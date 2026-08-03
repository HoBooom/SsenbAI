#!/usr/bin/env python3
"""시각자료 프레임 맞춤(viz-fit) 후처리 — 자체 스크롤·잘림 제거.

배경
----
`VisualizationFrame`은 sandbox iframe의 실제 body 높이를 받아 iframe을 자동
조절하되 `index.json`의 `sandbox.max_height_px`를 상한으로 둔다. 자산의 자연
높이가 이 상한을 넘으면
  - 1~8장(자산에 overflow 가드 없음) → iframe 안에서 **세로 스크롤**
  - 9~11장(`html,body{overflow:hidden}`) → 넘친 부분이 **잘림**
으로 나타난다. 두 결과 모두 학습자에게 불량이다.

원인의 대부분은 자산 자체가 아니라 **확대**다. 자산 SVG는 `width:100%`라
772px 본문 칼럼에서 viewBox 원본 크기의 1.8~3배로 늘어난다(예: viewBox 높이
344 → 702px 렌더). 그래서 대책은 "줄이기"가 아니라 원본 배율 근처로 되돌리는
`max-height` 상한이며, 이 표가 그 값의 정본이다.

모바일(≤480px)은 이미 폭이 좁아 확대가 일어나지 않고 별도 좁은 레이아웃을
쓰는 자산도 있으므로, 규칙은 `@media(min-width:481px)`로만 건다.

멱등이다. 이미 적용된 자산은 건너뛰고, 값이 바뀌면 갈아끼운다. 자산 HTML을
빌더(`visualizations/src/*.py`)로 재생성한 뒤에는 이 스크립트를 다시 돌린다.

실행:
    python3 scripts/apply-viz-fit.py           # 적용
    python3 scripts/apply-viz-fit.py --check   # 미적용분이 있으면 비정상 종료
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATH = ROOT / "_workspace" / "content" / "math"

MARK = "/* viz-fit"

# 자산 id → 데스크톱에서 허용할 .stage svg 최대 높이(px).
# 값 산정: (자산 자연 높이 − SVG 렌더 높이) = 고정 오버헤드이므로
#   max-height = max_height_px − 오버헤드 − 여유 10px
# 를 상한으로 하고, 그보다 작으면 viewBox 원본 높이의 1.0~1.35배로 맞춘다.
SVG_MAX_HEIGHT = {
    # 1장
    "data-as-sets": 490,
    # 4장
    "sgd-noise-tradeoff-states": 395,
    "gd-parabola-position-states": 395,
    "grad-clip-vector-states": 360,
    # 7장
    "low-rank-reconstruction-states": 440,
    # 8장
    "token-attention-weight-states": 370,
    "qkv-matrix-pipeline-states": 370,
    "attention-matrix-steps": 350,
    "positional-encoding-frequency-states": 270,
    "multi-head-pattern-states": 330,
    "multi-head-roles-states": 330,
    "head-split-concat-states": 380,
    "head-loop-vs-parallel-states": 340,
    "mask-purpose-compare-states": 300,
    "causal-mask-numeric-states": 360,
    "teacher-forcing-autoregressive-states": 320,
    "residual-stability-states": 330,
    # 9장
    "data-manifold-states": 360,
    "latent-to-data-mapping-states": 360,
    "vae-reparam-states": 360,
    "diffusion-forward-noising-states": 360,
    "diffusion-reverse-denoise-states": 360,
    "score-field-states": 360,
    "score-noise-levels-states": 360,
    "sde-ode-paths-states": 360,
    "next-token-temperature-states": 360,
    # 11장
    "overfitting-curves-states": 310,
    "train-val-epoch-states": 400,
    "bias-variance-dartboard-states": 400,
    "bias-variance-ushape-states": 400,
    "loss-pattern-diagnosis-states": 400,
    "rag-eval-pipeline": 400,
}

# SVG가 아니라 DOM으로 그린 10장 도식 3건. 폰트는 건드리지 않고 여백만 죈다
# (글자를 줄이면 [B, T, d] 같은 shape 배지가 먼저 읽히지 않게 된다).
DOM_DENSITY = {
    "critic-bellman-target-flow",
    "actor-critic-architecture",
    "rlhf-vs-dpo-update-paths",
}
DOM_RULE = (
    "@media(min-width:481px){.stage{padding:8px}.lane{margin:5px 0;padding:6px}"
    ".branch{padding:6px}.branches{margin-top:7px;gap:8px}.flow{margin:3px 0}"
    ".node{padding:6px 7px}.join{margin:3px 0}.merge{margin:4px 0}}"
)

BLOCK_RE = re.compile(r"/\* viz-fit.*?\*/@media\(min-width:481px\)\{.*?\}\}", re.S)


def rule_for(asset_id: str) -> str | None:
    if asset_id in SVG_MAX_HEIGHT:
        return (
            "/* viz-fit: 본문 칼럼에서 원본 배율 근처로 되돌려 프레임 안에 들인다 */"
            f"@media(min-width:481px){{.stage svg{{max-height:{SVG_MAX_HEIGHT[asset_id]}px;"
            "margin-inline:auto}}"
        )
    if asset_id in DOM_DENSITY:
        return "/* viz-fit: 도식 여백을 죄어 프레임 안에 들인다 */" + DOM_RULE
    return None


def main() -> int:
    check = "--check" in sys.argv
    changed: list[str] = []
    missing: list[str] = []

    for asset_id in sorted(set(SVG_MAX_HEIGHT) | DOM_DENSITY):
        hits = list(MATH.glob(f"*/visualizations/{asset_id}.html"))
        if not hits:
            missing.append(asset_id)
            continue
        path = hits[0]
        text = path.read_text()
        want = rule_for(asset_id)
        assert want is not None

        stripped = BLOCK_RE.sub("", text)
        if MARK in stripped:  # 표에 없는 잔여 블록 — 사람이 확인해야 한다
            missing.append(f"{asset_id} (stale viz-fit block)")
            continue

        at = stripped.rindex("</style>")
        updated = stripped[:at] + want + stripped[at:]
        if updated == text:
            continue
        changed.append(asset_id)
        if not check:
            path.write_text(updated)

    if missing:
        print("확인 필요:", ", ".join(missing))
    if check:
        if changed or missing:
            print(f"viz-fit 미적용 {len(changed)}건: {', '.join(changed)}")
            return 1
        print("viz-fit OK — 모든 자산에 규칙이 적용돼 있습니다.")
        return 0

    print(f"viz-fit 적용 {len(changed)}건" + (f": {', '.join(changed)}" if changed else " (변경 없음)"))
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
