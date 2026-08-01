import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle

VID = "three-knobs-pipeline"

# pipeline nodes left->right
NODES = [L("데이터", "data"), L("fit", "fit"), L("확률", "probability"), L("행동", "action")]
NODE_X = [1.9, 5.0, 8.1, 11.2]
NODE_Y = 4.6

# knobs: (label, node index it sits at)
KNOBS = {
    "resampling": {"node": 0, "title": L("resampling", "resampling"),
                   "sub": L("데이터 단계", "at data"),
                   "changes": [L("학습 데이터 구성", "training data composition"),
                               L("클래스별 표본 수", "sample counts per class")]},
    "weight":     {"node": 1, "title": L("class weight", "class weight"),
                   "sub": L("fit 단계", "at fit"),
                   "changes": [L("목적 손실 질량", "objective loss mass"),
                               L("다시 fit해야 함", "requires a refit"),
                               L("계수가 바뀜", "coefficients change")]},
    "threshold":  {"node": 3, "title": L("threshold", "threshold"),
                   "sub": L("행동 단계", "at action"),
                   "changes": [L("행동만 바뀜", "action only"),
                               L("계수는 그대로", "coefficients unchanged"),
                               L("다시 fit할 필요 없음", "no refit needed")]},
}

def render(state):
    k = KNOBS[state]
    active_node = k["node"]

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8); ax.set_ylim(0, 7.2)

    ax.text(6.4, 6.85, L("세 방법은 pipeline의 서로 다른 단계에서 작동합니다",
                         "Three methods act at different pipeline stages"),
            ha="center", va="center", fontsize=22, color=INK, fontweight="bold")

    # arrows between nodes
    for i in range(len(NODES) - 1):
        ax.add_patch(FancyArrowPatch((NODE_X[i] + 1.05, NODE_Y),
                                     (NODE_X[i+1] - 1.05, NODE_Y),
                                     arrowstyle="-|>", mutation_scale=20,
                                     lw=2.0, color=MUTED, zorder=2))

    # nodes
    nw, nh = 2.1, 1.1
    for i, name in enumerate(NODES):
        x, y = NODE_X[i], NODE_Y
        ax.add_patch(Rectangle((x - nw/2, y - nh/2), nw, nh, facecolor=CANVAS,
                               edgecolor=INK, linewidth=2.0, zorder=3, joinstyle="miter"))
        ax.text(x, y, name, ha="center", va="center", fontsize=17,
                color=INK, fontweight="bold", zorder=4)

    # knobs (one per relevant node): resampling@0, weight@1, threshold@3
    KNOB_AT = {0: ("resampling", L("resampling", "resampling")),
               1: ("weight", L("class weight", "class weight")),
               3: ("threshold", L("threshold", "threshold"))}
    KNOB_Y = 3.05
    for node_i, (kid, ktitle) in KNOB_AT.items():
        x = NODE_X[node_i]
        is_active = (kid == state)
        col = PRIMARY if is_active else FAINT
        tcol = PRIMARY if is_active else FAINT
        # connector from node to knob
        ax.plot([x, x], [NODE_Y - nh/2, KNOB_Y + 0.55], color=col,
                lw=2.2 if is_active else 1.6, ls="--", zorder=2)
        # knob dial
        ax.add_patch(Circle((x, KNOB_Y), 0.5, facecolor=CANVAS, edgecolor=col,
                            linewidth=3.0 if is_active else 2.0, zorder=4))
        # dial pointer
        ax.plot([x, x + 0.28], [KNOB_Y, KNOB_Y + 0.34], color=col,
                lw=3.0 if is_active else 2.0, zorder=5, solid_capstyle="round")
        ax.text(x, KNOB_Y - 0.95, ktitle, ha="center", va="center",
                fontsize=17, color=tcol, fontweight="bold")

    # active knob detail panel
    ax.text(1.0, 1.55, L("활성 방법:  %s  (%s)", "Active method:  %s  (%s)") % (k["title"], k["sub"]),
            ha="left", va="center", fontsize=18, color=PRIMARY, fontweight="bold")
    ax.text(1.0, 1.1, L("바뀌는 것:", "changes:"), ha="left", va="center", fontsize=16, color=MUTED)
    line = L("   —   ", "   -   ").join(k["changes"])
    ax.text(2.5, 1.1, line, ha="left", va="center", fontsize=16, color=INK)

    ax.text(6.4, 0.4,
            L("resampling은 데이터를, 가중치는 fit을, threshold는 행동만 건드립니다.",
              "Resampling touches data, weight touches the fit, threshold touches only the action."),
            ha="center", va="center", fontsize=16, color=INK)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)

for s in ["resampling", "weight", "threshold"]:
    render(s)
