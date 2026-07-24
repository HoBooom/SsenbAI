import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ch9common import *

VIZ = "ml-09-04-category-schema-line"

# Four contract cards along a learn -> serve line.
CARDX = [6, 36, 66, 96]      # left x of each card
CARDW = 26
CARDY = 30
CARDH = 27


def cross(ax, cx, cy, s=1.6, color=ORANGE, lw=3.0):
    hairline(ax, cx - s, cy - s, cx + s, cy + s, color=color, lw=lw)
    hairline(ax, cx - s, cy + s, cx + s, cy - s, color=color, lw=lw)


def card(ax, k, head, lines, edge=INK, headcol=INK):
    x = CARDX[k]
    box(ax, x, CARDY, CARDW, CARDH, edge=edge, lw=2.6)
    box(ax, x, CARDY + CARDH - 6, CARDW, 6, face=FAINT_FILL, edge=edge, lw=2.6)
    text(ax, x + CARDW / 2, CARDY + CARDH - 3, head, size=13, color=headcol)
    y = CARDY + CARDH - 10
    for s, col, mono in lines:
        text(ax, x + CARDW / 2, y, s, size=12, color=col, mono=mono)
        y -= 4.6


def render(state):
    f, ax = new_fig()
    subs = {
        "valid": "state: valid input -- code in vocabulary, routed to the model",
        "unknown": "state: unknown input -- code not in vocabulary, routed to default",
        "missing": "state: missing mapping -- artifact lost, serves a different category",
    }
    title(ax, "Category schema on the train -> serve line", sub=subs[state])

    # serving request chip (changes per state)
    reqs = {
        "valid": ("serving request:  {tariff_plan_code: 1}", PRIMARY, PRIMARY_FILL),
        "unknown": ("serving request:  {tariff_plan_code: 3}", ORANGE, ORANGE_FILL),
        "missing": ("serving request:  {code: 1}  +  mapping LOST", ORANGE, ORANGE_FILL),
    }
    rtxt, rcol, rfill = reqs[state]
    box(ax, 5, 12, 52, 6.4, face=rfill, edge=rcol, lw=2.4)
    text(ax, 31, 15.2, rtxt, size=12, mono=True, color=INK)
    arrow(ax, 19, 18.6, 19, CARDY - 0.5, color=rcol, lw=2.4, ms=13)

    # Card 1: UCI code (fixed)
    card(ax, 0, "1. UCI code", [
        ("mapping:", MUTED, False),
        ("1 = payg", INK, True),
        ("2 = contract", INK, True),
        ("age_group: int", INK, True),
    ])
    # Card 2: string category (fixed; status forbidden)
    card(ax, 1, "2. string category", [
        ("tariff_plan =", MUTED, False),
        ("'payg'", PRIMARY, True),
        ("age_group = '3'", INK, True),
        ("status  (excluded)", ORANGE, True),
    ])
    cross(ax, CARDX[1] + CARDW / 2 - 8.5, CARDY + 4.2)
    # Card 3: cat_features (fixed)
    card(ax, 2, "3. cat_features", [
        ("cat_features:", MUTED, False),
        ("['tariff_plan',", INK, True),
        (" 'age_group']", INK, True),
        ("stays as strings", MUTED, False),
    ])
    # Card 4: serving validator (verdict changes)
    verdicts = {
        "valid": [("PASS", PRIMARY, False),
                  ("code 1 in vocab", INK, True),
                  ("-> map to 'payg'", INK, True),
                  ("route: MODEL", PRIMARY, False)],
        "unknown": [("UNKNOWN", ORANGE, False),
                    ("code 3 not in", INK, True),
                    ("{1,2}", INK, True),
                    ("route: DEFAULT", ORANGE, False)],
        "missing": [("FAIL", ORANGE, False),
                    ("mapping lost", INK, True),
                    ("serves '1' not", ORANGE, True),
                    ("'payg' -> DRIFT", ORANGE, False)],
    }
    v_edge = PRIMARY if state == "valid" else ORANGE
    card(ax, 3, "4. serving validator", verdicts[state], edge=v_edge,
         headcol=v_edge)

    # arrows between cards
    for k in range(3):
        x1 = CARDX[k] + CARDW
        x2 = CARDX[k + 1]
        col = INK
        if state != "valid" and k == 2:
            col = ORANGE
        arrow(ax, x1 + 0.5, CARDY + CARDH / 2, x2 - 0.5, CARDY + CARDH / 2,
              color=col, lw=2.4, ms=14)

    # routing output below card 4
    routes = {
        "valid": ("-> churn model  (category 'payg')", PRIMARY, PRIMARY_FILL),
        "unknown": ("-> default bucket  (unseen category)", ORANGE, ORANGE_FILL),
        "missing": ("-> serves '1' != train 'payg'  (silent drift)", ORANGE, ORANGE_FILL),
    }
    otxt, ocol, ofill = routes[state]
    box(ax, CARDX[3] - 8, 21, CARDW + 8, 6.0, face=ofill, edge=ocol, lw=2.4)
    text(ax, CARDX[3] + CARDW / 2 - 4, 24, otxt, size=11.5, mono=True, color=INK)
    arrow(ax, CARDX[3] + CARDW / 2, CARDY - 0.5, CARDX[3] + CARDW / 2, 27.2,
          color=ocol, lw=2.4, ms=13)

    caps = {
        "valid": "valid: code maps to the same category used in training",
        "unknown": "unknown: an unseen code routes to the default bucket, not a guessed label",
        "missing": "lose the mapping and the model serves a different category than it trained on",
    }
    caption(ax, caps[state])
    save(f, VIZ, state)


for s in ["valid", "unknown", "missing"]:
    render(s)
