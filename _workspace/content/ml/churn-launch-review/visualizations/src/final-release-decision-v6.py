"""V6 freshness seal — generated_at / expires_at / sha256 packet seal.
states: match (digest matches, in-date), mismatch (expired or digest mismatch -> HOLD).
data: canonical JSON digest fixture. run: python final-release-decision-v6.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
VID = "final-release-decision-v6"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def draw(state):
    f, ax = new_canvas()
    match = (state == "match")
    title(ax, "Freshness seal  (generated_at / expires_at / sha256)",
          "canonical JSON order is fixed so the digest is reproducible")
    x, y, w, h = 30, 26, 68, 28
    oc = GREEN if match else ORANGE
    box(ax, x, y, w, h, face=CANVAS, edge=oc, lw=2.6, r=1.6)
    rows = [("generated_at", "2026-05-01T00:00Z"),
            ("expires_at", "2026-05-31T00:00Z" if match else "2026-04-15T00:00Z"),
            ("sha256 (16)", "618b4f719183a9f0"),
            ("digest recomputed", "618b4f719183a9f0" if match else "77c1e2aa0b93d4f5")]
    for i, (k, v) in enumerate(rows):
        yy = y + h - 6 - i * 5.4
        text(ax, x + 4, yy, k, size=12.5, ha="left")
        bad = (not match) and (k in ("expires_at", "digest recomputed"))
        text(ax, x + w - 4, yy, v, size=12, ha="right", weight="bold",
             color=(ORANGE if bad else INK), family="DejaVu Sans")
    tag = "MATCH  (in date)" if match else "MISMATCH / EXPIRED"
    box(ax, x + w / 2 - 20, y - 8, 40, 6, face=(GREEN_FILL if match else ORANGE_FILL), edge=oc, lw=2.4, r=1.2)
    text(ax, x + w / 2, y - 5, tag, size=13, color=oc, weight="bold")
    msg = ("digest matches and packet is in date -> reuse allowed"
           if match else "expired or digest mismatch -> HOLD, re-seal the packet and refresh all links")
    text(ax, W / 2, 12, msg, size=13, color=oc, weight="bold" if not match else "normal")
    frozen_tag(ax)
    save(f, VID, state, BASE)


def render():
    for s in ["match", "mismatch"]:
        draw(s)


if __name__ == "__main__":
    render()
