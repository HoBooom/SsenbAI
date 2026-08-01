"""6.5 V5 · importance-review-checklist — high importance is not auto-approval.
Five gates (availability, legality, proxy, stability, actionability) across example features;
one critical fail holds the promotion. 열 헤더·판정 칸은 좁으므로 짧은 한국어만 · 열 이름은 원문.
"""
from _dtviz import diagram, save, box, label, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED

GATES = [L("가용성", "availability"), L("적법성", "legality"), L("대리변수", "proxy"),
         L("안정성", "stability"), L("실행가능성", "actionability")]
# pass(True)/fail(False) per feature x gate  (educational example)
FEATS = {
    "balance": [True, True, True, True, True],
    "job":     [True, True, False, True, False],
    "noise_id": [True, False, True, False, True],
}


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, L("치명적 항목 하나만 걸려도 승격이 보류됩니다 (평균 내지 않음)",
                        "One critical fail holds the promotion (no averaging)"), fs=16, bold=True)
    x0 = 4.4
    dx = 2.25
    for g, gate in enumerate(GATES):
        label(ax, x0 + g * dx, 7.4, gate, fs=12, color=MUTED, ha="center")
    for r, (feat, marks) in enumerate(FEATS.items()):
        y = 6.4 - r * 1.5
        label(ax, 2.4, y, feat, fs=15, bold=True, color=INK, ha="left")
        for g, ok in enumerate(marks):
            cx = x0 + g * dx
            box(ax, cx - 0.7, y - 0.55, 1.4, 1.1,
                face=(PRIMARY_FILL if ok else ORANGE),
                edge=(PRIMARY if ok else ORANGE), lw=2.0)
            if not ok:
                ax.patches[-1].set_alpha(0.35)
            label(ax, cx, y, (L("통과", "PASS") if ok else L("거부", "VETO")), fs=12,
                  bold=True, color=(PRIMARY if ok else ORANGE))
    label(ax, 8, 0.7, L("job(대리변수·실행가능성)과 noise_id(적법성·안정성)는 보류됩니다.",
                        "job (proxy, actionability) and noise_id (legality, stability) are held."),
          fs=13, color=MUTED)
    save(fig, "importance-review-checklist", "checklist")


if __name__ == "__main__":
    render()
