"""V5 (4.1) shape-schema-contract. Three cases: normal matmul, one column missing,
columns swapped. shape check vs schema check. 3 states."""
from _lrviz import new_fig, blank, save1280, out_dir_for, box, txt, title, INK, PRIMARY, ORANGE, PRIMARY_FILL, ORANGE_FILL, GREEN, MUTED

OUT = out_dir_for("shape-schema-contract")
EXPECTED = ["cement", "water", "age"]

CASES = {
    "normal": (["cement", "water", "age"], "(n, 3)", True, True),
    "missing-col": (["cement", "water"], "(n, 2)", False, False),
    "swapped-cols": (["age", "cement", "water"], "(n, 3)", True, False),
}


def render(sid):
    cols, shape, shape_ok, schema_ok = CASES[sid]
    fig, ax = new_fig(); blank(ax)
    title(ax, "shape check vs schema check")
    txt(ax, 64, 61, f"expected columns: [{', '.join(EXPECTED)}]", fs=17, color=MUTED)
    # input tiles
    n = len(cols)
    tw = 26
    total = n * tw + (n - 1) * 3
    x0 = 64 - total / 2
    for i, c in enumerate(cols):
        x = x0 + i * (tw + 3)
        match = (i < len(EXPECTED) and c == EXPECTED[i])
        box(ax, x, 42, tw, 9, face=PRIMARY_FILL if match else ORANGE_FILL,
            edge=PRIMARY if match else ORANGE, lw=2.4)
        txt(ax, x + tw / 2, 46.5, c, fs=16, color=INK, weight="bold")
        txt(ax, x + tw / 2, 39, f"pos {i}", fs=13, color=MUTED)
    # checks
    def badge(y, label, ok):
        box(ax, 24, y, 80, 8, face="#ffffff", edge=GREEN if ok else ORANGE, lw=2.6)
        mark = "PASS" if ok else "FAIL"
        txt(ax, 34, y + 4, mark, fs=18, color=GREEN if ok else ORANGE, weight="bold")
        txt(ax, 66, y + 4, label, fs=15, color=INK)
    badge(26, f"shape check   {shape} matches (n, 3)?", shape_ok)
    badge(15, "schema check   column names and order match?", schema_ok)
    if sid == "swapped-cols":
        txt(ax, 64, 7, "swapped columns pass shape (n,3) but FAIL schema", fs=15, color=ORANGE, weight="bold")
    save1280(fig, OUT, sid)


for sid in CASES:
    render(sid)
