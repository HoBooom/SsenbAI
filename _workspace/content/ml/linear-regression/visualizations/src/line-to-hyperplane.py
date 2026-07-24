"""V3 (4.1) line-to-hyperplane. Stair cards: 1 feature -> line, 2 features -> plane,
8 features -> hyperplane. Output shape is always one-per-row. 3 states."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, arrow, title, INK, PRIMARY, PRIMARY_FILL, MUTED, FAINT

OUT = out_dir_for("line-to-hyperplane")

# each state: number of input features shown
STATES = [
    ("s1-line", 1, "1 feature  ->  line", ["cement"]),
    ("s2-plane", 2, "2 features  ->  plane", ["cement", "water"]),
    ("s8-hyperplane", 8, "8 features  ->  hyperplane", ["cement", "slag", "fly_ash", "water", "superp.", "coarse", "fine", "age"]),
]


def render(sid, n, cap, names):
    fig, ax = new_fig(); blank(ax)
    title(ax, "y-hat = X w + b : same weighted sum, more inputs")
    # input feature column (left)
    x0, top, w, h, gap = 10, 58, 22, 5.2, 1.0
    shown = names[:n]
    for i, nm in enumerate(shown):
        y = top - i * (h + gap)
        box(ax, x0, y, w, h, face=PRIMARY_FILL, edge=PRIMARY)
        txt(ax, x0 + w / 2, y + h / 2, f"x{i+1}  {nm}", fs=15, color=INK)
    if n > 3 and len(shown) == n:
        pass
    txt(ax, x0 + w / 2, top + 4, f"inputs: p = {n}", fs=18, color=PRIMARY, weight="bold")
    # coef column
    cx = x0 + w + 10
    txt(ax, cx + 6, top + 4, "coef w", fs=18, color=INK, weight="bold")
    for i in range(n):
        y = top - i * (h + gap)
        txt(ax, cx + 6, y + h / 2, f"w{i+1}", fs=15, color=INK)
    # arrow to output
    arrow(ax, cx + 16, 34, cx + 30, 34, color=INK, lw=2.6)
    # output single value
    ox = cx + 32
    box(ax, ox, 31, 24, 7, face="#ffffff", edge=INK, lw=2.6)
    txt(ax, ox + 12, 34.5, "y-hat  (n,)", fs=17, color=PRIMARY, weight="bold")
    txt(ax, ox + 12, 24, "one value per row", fs=14, color=MUTED)
    txt(ax, 64, 10, cap, fs=22, color=INK, weight="bold")
    txt(ax, 64, 4.5, "output shape stays (n,) ; only input dimension p changes", fs=15, color=MUTED)
    save1280(fig, OUT, sid)


for sid, n, cap, names in STATES:
    render(sid, n, cap, names)
