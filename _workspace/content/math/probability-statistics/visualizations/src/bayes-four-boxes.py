#!/usr/bin/env python3
"""bayes-four-boxes — Bayes 정리 네 항(prior/likelihood/evidence/posterior) 역할 정적 프레임.

스팸 예시 수치로 각 항을 채운 네 박스: (likelihood 0.75 x prior 0.40) / evidence 0.36
-> posterior 0.833. 학습 포인트: 공식을 분자/분모 암기로 외우지 않고 각 항의 역할
(믿음 -> 증거 설명력 -> 크기 맞춤 -> 갱신된 믿음)으로 읽기. 단일 상태 — tight 저장.

실행: tools/viz/.venv/bin/python bayes-four-boxes.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from vizstyle import (CANVAS, INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT, plt)  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "frames" / "bayes-four-boxes"
OUT.mkdir(parents=True, exist_ok=True)

f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
f.patch.set_facecolor(CANVAS)
ax.set_facecolor(CANVAS)
ax.axis("off")
ax.set_aspect("equal")

BH = 1.9


def box(x, y, w, name, value, role, accent=False):
    edge = PRIMARY if accent else INK
    face = PRIMARY_FILL if accent else "#ffffff"
    tcol = PRIMARY if accent else INK
    ax.add_patch(Rectangle((x, y), w, BH, facecolor=face, edgecolor=edge,
                           linewidth=3.0 if accent else 2.4, zorder=2,
                           joinstyle="miter"))
    ax.text(x + w / 2, y + BH - 0.5, name, ha="center", va="center",
            fontsize=16, color=tcol, fontweight="bold", zorder=3)
    ax.text(x + w / 2, y + 0.6, value, ha="center", va="center",
            fontsize=14, color=tcol, fontweight="bold", zorder=3)
    ax.text(x + w / 2, y - 0.34, role, ha="center", va="center",
            fontsize=12, color=MUTED, zorder=3)


ax.text(7.9, 7.6, "Bayes:  update belief with evidence",
        ha="center", va="center", fontsize=22, color=PRIMARY, fontweight="bold")
ax.text(7.9, 7.0, "spam example:  P(spam | word)",
        ha="center", va="center", fontsize=14, color=MUTED)

# 분자: likelihood x prior
box(0.3, 3.7, 4.2, "likelihood", "P(word | spam) = 0.75",
    "how well the cause\nexplains the evidence")
ax.text(4.85, 4.65, r"$\times$", ha="center", va="center", fontsize=26,
        color=INK, fontweight="bold")
box(5.2, 3.7, 4.2, "prior", "P(spam) = 0.40",
    "belief before\nseeing the evidence")

# 분수선 + 분모
ax.plot([0.3, 9.4], [2.35, 2.35], color=INK, linewidth=2.8, zorder=2)
box(2.75, 0.05, 4.2, "evidence", "P(word) = 0.36",
    "how common the evidence is overall")

# -> posterior
ax.add_patch(FancyArrowPatch((9.7, 2.35), (10.7, 2.35), arrowstyle="-|>",
                             mutation_scale=26, linewidth=3.0, color=INK, zorder=4))
box(10.9, 1.4, 4.8, "posterior", "P(spam | word) = 0.833",
    "updated belief after the evidence", accent=True)
ax.text(13.3, 3.7, "= 0.75 x 0.40 / 0.36",
        ha="center", va="center", fontsize=13, color=MUTED)

ax.set_xlim(-0.1, 16.0)
ax.set_ylim(-0.9, 8.1)
f.savefig(OUT / "main.webp", format="webp", bbox_inches="tight",
          facecolor=CANVAS, dpi=100)
plt.close(f)
print("saved main.webp")
