import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")
from PIL import Image
from matplotlib.patches import Rectangle

VID = "rare-positive-grid"

# state -> (n_positives, all-negative accuracy)
STATES = {
    "rate-02": {"n": 2,  "acc": 0.98, "rate": "2%"},
    "rate-10": {"n": 10, "acc": 0.90, "rate": "10%"},
    "rate-50": {"n": 50, "acc": 0.50, "rate": "50%"},
}

def positive_indices(n):
    # deterministic even spread over 0..99 (reading order index)
    return sorted({round(i * 100 / n) % 100 for i in range(n)}) if n < 100 else list(range(100))

def render(state):
    d = STATES[state]
    n = d["n"]
    rare = n <= 10                      # flag rare positives with ORANGE; else PRIMARY
    pos_face = ORANGE_FILL if rare else PRIMARY_FILL
    pos_edge = ORANGE if rare else PRIMARY
    pos = set(positive_indices(n))
    # positive count may drop below n only if collisions; fix by filling first free cells
    while len(pos) < n:
        for k in range(100):
            if k not in pos:
                pos.add(k); break
    pos = set(sorted(pos)[:n])

    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    ax.axis("off"); ax.set_aspect("equal")

    # grid geometry: 10x10 cells of size 1, top-left origin (shifted right)
    cell = 1.0
    gx0, gy_top = 3.5, 10.0
    for idx in range(100):
        r = idx // 10          # row 0 at top
        c = idx % 10
        x = gx0 + c * cell
        y = gy_top - (r + 1) * cell
        if idx in pos:
            ax.add_patch(Rectangle((x, y), cell, cell, facecolor=pos_face,
                                   edgecolor=pos_edge, linewidth=2.2, zorder=3, joinstyle="miter"))
        else:
            ax.add_patch(Rectangle((x, y), cell, cell, facecolor=CANVAS,
                                   edgecolor=INK, linewidth=1.6, zorder=2, joinstyle="miter"))

    ax.set_xlim(-3.4, 19.4)
    ax.set_ylim(-1.6, 11.4)

    # title (centered over the grid)
    ax.text(gx0 + 5.0, 10.85, L("사례 100건  —  양성 비율 %s", "100 cases  --  base positive rate %s") % d["rate"],
            ha="center", va="center", fontsize=22, color=INK, fontweight="bold")

    # legend (left column)
    lx = -3.1
    ax.add_patch(Rectangle((lx, 8.9), 0.7, 0.7, facecolor=pos_face,
                           edgecolor=pos_edge, linewidth=2.2, joinstyle="miter"))
    ax.text(lx + 1.0, 9.25, L("양성 (%d)", "positive (%d)") % n, ha="left", va="center",
            fontsize=17, color=INK)
    ax.add_patch(Rectangle((lx, 7.8), 0.7, 0.7, facecolor=CANVAS,
                           edgecolor=INK, linewidth=1.6, joinstyle="miter"))
    ax.text(lx + 1.0, 8.15, L("음성 (%d)", "negative (%d)") % (100 - n), ha="left", va="center",
            fontsize=17, color=INK)

    # metrics for the "always predict negative" model (stacked, label over number)
    # 한글이 영문보다 글자 높이가 커 두 줄이 붙었습니다 — 행간만 벌립니다(내용 불변).
    ax.text(lx, 6.40, L("모델: 항상", "Model: always"), ha="left", va="center",
            fontsize=16, color=MUTED, fontweight="bold")
    ax.text(lx, 5.72, L("음성으로 예측", "predict negative"), ha="left", va="center",
            fontsize=16, color=MUTED, fontweight="bold")
    ax.text(lx, 4.55, L("정확도", "accuracy"), ha="left", va="center", fontsize=16, color=INK)
    ax.text(lx, 3.75, "%.2f" % d["acc"], ha="left", va="center",
            fontsize=32, color=PRIMARY, fontweight="bold")
    ax.text(lx, 2.35, L("양성 재현율", "positive recall"), ha="left", va="center", fontsize=16, color=INK)
    ax.text(lx, 1.55, "0.00", ha="left", va="center",
            fontsize=32, color=ORANGE, fontweight="bold")

    ax.text(gx0 + 5.0, -1.05,
            L("정확도가 높다고 해서 모델이 양성을 하나라도 잡아낸다는 뜻은 아닙니다.",
              "High accuracy does not imply the model detects any positive."),
            ha="center", va="center", fontsize=16, color=INK)

    p = OUT / "frames" / VID / f"{state}.webp"
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    assert Image.open(p).size == (1280, 720)
    print(str(p), Image.open(p).size)

for s in ["rate-02", "rate-10", "rate-50"]:
    render(s)
