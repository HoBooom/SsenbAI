#!/usr/bin/env python3
"""position-added-input-states — 같은 토큰이라도 위치 벡터를 더하면 다른 입력이 됨을 2상태로.

8.1 md 설계 메모: 프레임1 같은 토큰 id 2가 위치 0과 위치 2에서 같은 embedding을 갖는 모습,
프레임2 서로 다른 positional vector가 더해져 최종 입력 벡터가 달라지는 모습(행렬 덧셈).
본문 결속: embedding row(id 2) = [0.5, -0.2, 0.8, 0.1] (embedding-lookup-states 테이블과 동일),
PE(pos=0, d=4) = [0, 1, 0, 1], PE(pos=2, d=4) = [0.909, -0.416, 0.02, 1.0] (§1 코드 실측 출력).
상태:
  same-embedding : 위치 0·2의 토큰 2 — 완전히 같은 벡터
  pe-added       : embedding + PE(pos) = input — 두 위치의 입력이 달라짐
2상태 공통 캔버스(xlim/ylim 고정, bbox_inches 미사용 — 크기 고정 1280x720). 프레임 안 한글 없음.
실행: tools/viz/.venv/bin/python _workspace/content/math/transformer-math/visualizations/src/position-added-input-states.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vizstyle import CANVAS, FAINT, INK, MUTED, ORANGE, ORANGE_FILL, PRIMARY, PRIMARY_FILL, sq

OUT = Path(__file__).resolve().parent.parent / "frames" / "position-added-input-states"
OUT.mkdir(parents=True, exist_ok=True)

EMB = [0.5, -0.2, 0.8, 0.1]
PE0 = [0.0, 1.0, 0.0, 1.0]
PE2 = [0.909, -0.416, 0.02, 1.0]
IN0 = [round(a + b, 3) for a, b in zip(EMB, PE0)]
IN2 = [round(a + b, 3) for a, b in zip(EMB, PE2)]


def base():
    f, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    f.patch.set_facecolor(CANVAS)
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.2)
    return f, ax


def title(ax, main, sub):
    ax.text(6.4, 6.72, main, ha="center", va="center", fontsize=23,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 6.18, sub, ha="center", va="center", fontsize=15, color=MUTED)


def vec(ax, x0, y0, vals, s=0.92, face="#fff", edge=INK, fs=12, lw=2.4):
    for c, v in enumerate(vals):
        sq(ax, x0 + c * s, y0, f"{v:g}", s=s, face=face, edge=edge, tcol=INK,
           lw=lw, fs=fs)


def render_same_embedding():
    f, ax = base()
    title(ax, "token id 2 at position 0 and position 2",
          "embedding lookup only  ->  exactly the same vector")
    s = 0.92
    x0 = 4.6
    for y, pos in [(4.35, 0), (2.35, 2)]:
        ax.text(x0 - 0.5, y + s / 2, f"pos {pos}", ha="right", va="center",
                fontsize=17, color=INK, fontweight="bold")
        vec(ax, x0, y, EMB, s=s, face=PRIMARY_FILL, edge=PRIMARY, fs=15)
    ax.text(x0 + 2 * s, 3.81, "=", ha="center", va="center", fontsize=30,
            color=PRIMARY, fontweight="bold")
    ax.text(6.4, 1.35, "attention cannot tell these two apart yet",
            ha="center", va="center", fontsize=15, color=MUTED)
    f.savefig(OUT / "same-embedding.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered same-embedding.webp")


def render_pe_added():
    f, ax = base()
    title(ax, "embedding + positional encoding = model input",
          "different position  ->  different PE  ->  different input")
    s = 0.82
    x_emb, x_pe, x_in = 1.55, 5.55, 9.55
    for y, pos, pe_v, in_v in [(4.15, 0, PE0, IN0), (2.15, 2, PE2, IN2)]:
        ax.text(x_emb - 0.35, y + s / 2, f"pos {pos}", ha="right", va="center",
                fontsize=16, color=INK, fontweight="bold")
        vec(ax, x_emb, y, EMB, s=s, face="#fff", edge=FAINT, fs=12, lw=1.8)
        ax.text(x_pe - 0.38, y + s / 2, "+", ha="center", va="center",
                fontsize=24, color=INK, fontweight="bold")
        vec(ax, x_pe, y, pe_v, s=s, face="#fff", edge=MUTED, fs=11.5)
        ax.text(x_in - 0.38, y + s / 2, "=", ha="center", va="center",
                fontsize=24, color=INK, fontweight="bold")
        vec(ax, x_in, y, in_v, s=s, face=ORANGE_FILL, edge=ORANGE, fs=11.5)
    ax.text(x_emb + 2 * s, 5.35, "embedding (id 2)", ha="center", va="center",
            fontsize=13.5, color=MUTED)
    ax.text(x_pe + 2 * s, 5.35, "PE(pos)", ha="center", va="center",
            fontsize=13.5, color=MUTED)
    ax.text(x_in + 2 * s, 5.35, "input to transformer", ha="center", va="center",
            fontsize=13.5, color=ORANGE, fontweight="bold")
    ax.text(6.4, 1.15, "same word, different position  ->  the model now sees different vectors",
            ha="center", va="center", fontsize=15, color=MUTED)
    f.savefig(OUT / "pe-added.webp", format="webp", facecolor=CANVAS, dpi=100)
    plt.close(f)
    print("rendered pe-added.webp")


if __name__ == "__main__":
    render_same_embedding()
    render_pe_added()
