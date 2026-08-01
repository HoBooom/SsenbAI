#!/usr/bin/env python3
"""time-dst-clock — DST 전환에서 UTC 키 vs 로컬 시각.

난점: 시간 피처의 키를 로컬 시각으로 잡으면 DST 전환에서 깨진다. fall-back 은
     같은 로컬 시각이 두 번(모호), spring-forward 는 한 시간이 사라진다(결측).
     UTC 는 단조 증가해 안전한 키다.
표현: 왼쪽 표는 이벤트 로그(UTC 키, offset, local — UTC 단조). 오른쪽 표는
     로컬 시각을 키로 썼을 때의 충돌: fall-back 은 중복 로컬(ORANGE 두 행),
     spring-forward 는 결측 로컬(dashed gap).
출처: DST / timezone key correctness (feature-engineering-pipeline 레슨).
자산 텍스트는 한국어 기본(tools/viz/DESIGN.md §3-1) — 영어 원문은 L(ko, en)에 보존.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tableframe as tb  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "tools" / "viz"))
from fonts import L  # noqa: E402

VIZ_ID = "time-dst-clock"
OUT = Path(__file__).resolve().parent.parent / "frames" / VIZ_ID

ORA = (tb.ORANGE_FILL, tb.ORANGE, tb.ORANGE, "bold")

# fall-back (autumn): local 02:00 -> 01:00, offset -04:00 (EDT) -> -05:00 (EST)
FB_LEFT = [  # utc, offset, local
    ["04:00", "-04:00", "00:00"],
    ["05:00", "-04:00", "01:00"],
    ["06:00", "-05:00", "01:00"],
    ["07:00", "-05:00", "02:00"],
    ["08:00", "-05:00", "03:00"],
]
FB_RIGHT = [  # local, utc  (keyed by local hour)
    ["00:00", "04:00"],
    ["01:00", "05:00"],
    ["01:00", "06:00"],
    ["02:00", "07:00"],
    ["03:00", "08:00"],
]

# spring-forward (spring): local 02:00 -> 03:00, offset -05:00 (EST) -> -04:00 (EDT)
SF_LEFT = [
    ["05:00", "-05:00", "00:00"],
    ["06:00", "-05:00", "01:00"],
    ["07:00", "-04:00", "03:00"],
    ["08:00", "-04:00", "04:00"],
    ["09:00", "-04:00", "05:00"],
]
SF_RIGHT = [
    ["00:00", "05:00"],
    ["01:00", "06:00"],
    ["02:00", "----"],   # missing hour
    ["03:00", "07:00"],
    ["04:00", "08:00"],
]


def render(state):
    fig, ax = tb.canvas()

    if state == "fall-back":
        tb.title(ax, L("DST 가을 전환(fall-back): UTC는 단조 증가, 로컬 시각은 반복됩니다",
                       "DST fall-back: UTC stays monotonic, local hour REPEATS"))
        left, right = FB_LEFT, FB_RIGHT
        lstyle = {(1, 2): ORA, (2, 2): ORA}          # duplicated local 01:00
        rstyle = {(1, 0): ORA, (2, 0): ORA}
        rlabel = L("로컬 시각을 키로 (모호)", "keyed by local hour (ambiguous)")
        msg = L("로컬 01:00이 두 UTC 시각에 대응 -> 모호한 키(주황)",
                "local 01:00 maps to two UTC instants -> ambiguous key (orange)")
    else:
        tb.title(ax, L("DST 봄 전환(spring-forward): UTC는 단조 증가, 로컬 시각은 건너뜁니다",
                       "DST spring-forward: UTC stays monotonic, local hour SKIPS"))
        left, right = SF_LEFT, SF_RIGHT
        lstyle = {}
        rstyle = {(2, 0): ORA, (2, 1): ORA}          # missing local 02:00
        rlabel = L("로컬 시각을 키로 (결측)", "keyed by local hour (missing)")
        msg = L("로컬 02:00은 존재하지 않습니다 -> 결측 키(점선 구간)",
                "local 02:00 never occurs -> missing key (dashed gap)")

    tb.table(ax, 8, 78, ["utc", "offset", "local"], left, [17, 18, 17],
             row_h=8.0, fs=13.5, cell_style=lstyle,
             label=L("이벤트 로그 (UTC 키, 안전)", "event log (UTC key, safe)"),
             label_color=tb.PRIMARY)
    # UTC column emphasis (monotonic, safe key)
    ax.add_patch(Rectangle((8, 78 - 8.0 * (len(left) + 1)), 17, 8.0 * (len(left) + 1),
                           facecolor="none", edgecolor=tb.PRIMARY, linewidth=2.6,
                           zorder=4, joinstyle="miter"))

    bbox = tb.table(ax, 62, 78, ["local", "utc"], right, [17, 17],
                    row_h=8.0, fs=13.5, cell_style=rstyle, label=rlabel,
                    label_color=tb.ORANGE)

    if state == "spring-forward":
        # dashed gap marker over the missing 02:00 row (row index 2)
        y_top = 78
        row_h = 8.0
        cy = y_top - row_h * (2 + 2) + row_h / 2  # center of missing row's utc cell
        ax.plot([62 + 17, 62 + 34], [cy, cy], color=tb.ORANGE, lw=3.0,
                linestyle=(0, (4, 3)), zorder=6)
        tb.note(ax, 62 + 17 + 8.5, cy + 2.5, L("누락", "gap"), size=11,
                color=tb.ORANGE, ha="center")

    tb.note(ax, 50, 12.0, L("UTC는 단조 증가하고 유일합니다 -> 조인 키로 사용하십시오",
                            "UTC is monotonic and unique -> use it as the join key"),
            size=13.5, color=tb.PRIMARY, ha="center")
    tb.note(ax, 50, 6.8, msg, size=12.5, color=tb.ORANGE, ha="center")
    tb.save(fig, OUT, state)


if __name__ == "__main__":
    for s in ["fall-back", "spring-forward"]:
        render(s)
