import sys; from pathlib import Path
sys.path.insert(0,"/Users/hobongs/Desktop/SsenbAI/tools/viz")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from vizstyle import CANVAS, INK, PRIMARY, MUTED, FAINT, ORANGE, PRIMARY_FILL, ORANGE_FILL, L
OUT = Path("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/logistic-regression/visualizations")

VID = "dataset-card-review"

ROWS = [
    "source / DOI",
    "license (CC BY 4.0)",
    "grain & extraction",
    "sensitive fields (race, sex, age)",
    "raw snapshot hash",
    "internal legal approval",
    "intended use",
]

# status: OK / NEED / STOP
INITIAL = {
    "source / DOI": "OK",
    "license (CC BY 4.0)": "OK",
    "grain & extraction": "NEED",
    "sensitive fields (race, sex, age)": "NEED",
    "raw snapshot hash": "NEED",
    "internal legal approval": "STOP",
    "intended use": "STOP",
}
WITH_EVIDENCE = {
    "source / DOI": "OK",
    "license (CC BY 4.0)": "OK",
    "grain & extraction": "OK",
    "sensitive fields (race, sex, age)": "OK",
    "raw snapshot hash": "OK",
    "internal legal approval": "OK",
    "intended use": "STOP",   # high-risk automated use stays STOP
}
# 행 키는 영어 그대로 두고(딕셔너리 조회용), 화면 라벨만 분리한다.
ROW_LABEL = {
    "source / DOI": L("출처 / DOI", "source / DOI"),
    "license (CC BY 4.0)": L("라이선스 (CC BY 4.0)", "license (CC BY 4.0)"),
    "grain & extraction": L("데이터 단위 & 추출 경위", "grain & extraction"),
    "sensitive fields (race, sex, age)": L("민감 필드 (race, sex, age)",
                                           "sensitive fields (race, sex, age)"),
    "raw snapshot hash": L("원본 스냅샷 해시", "raw snapshot hash"),
    "internal legal approval": L("내부 법무 승인", "internal legal approval"),
    "intended use": L("의도된 용도", "intended use"),
}

USE_LABEL = {
    "intended use": {
        "OK": L("의도된 용도", "intended use"),
        "STOP": L("의도된 용도 (고위험 자동 판정) STOP",
                  "intended use (high-risk automated) STOP"),
    }
}

STY = {
    "OK":   (PRIMARY, PRIMARY_FILL, "OK"),
    "NEED": (MUTED, "#ffffff", L("증거 필요", "NEED-EVIDENCE")),
    "STOP": (ORANGE, ORANGE_FILL, "STOP"),
}

def render(state, statuses, subtitle):
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); ax.axis("off")
    ax.set_xlim(0, 16); ax.set_ylim(0, 9)
    # card frame
    ax.add_patch(Rectangle((1.4, 0.9), 13.2, 6.6, facecolor="#ffffff", edgecolor=INK,
                           linewidth=2.4, joinstyle="miter", zorder=1))
    ax.add_patch(Rectangle((1.4, 6.7), 13.2, 0.8, facecolor=INK, edgecolor=INK,
                           linewidth=2.4, joinstyle="miter", zorder=2))
    ax.text(2.0, 7.1, "Dataset card : Adult (UCI)", ha="left", va="center",
            fontsize=17, color="#ffffff", fontweight="bold", zorder=3)
    ax.text(8, 8.2, L("Dataset card 점검", "Dataset card review"),
            ha="center", va="center", fontsize=19,
            color=INK, fontweight="bold")
    ax.text(8, 0.45, subtitle, ha="center", va="center", fontsize=14, color=MUTED,
            fontweight="bold")

    n = len(ROWS)
    top = 6.5; bot = 1.1
    rh = (top - bot) / n
    for i, row in enumerate(ROWS):
        ry = top - (i+0.5)*rh
        if i % 2 == 1:
            ax.add_patch(Rectangle((1.5, top-(i+1)*rh), 13.0, rh, facecolor="#f4f5f7",
                                   edgecolor="none", zorder=1))
        label = ROW_LABEL[row]
        st = statuses[row]
        if row in USE_LABEL:
            label = USE_LABEL[row].get(st, label)
        ax.text(2.1, ry, label, ha="left", va="center", fontsize=15, color=INK,
                fontweight="bold", zorder=3)
        col, fill, txt = STY[st]
        bx = 10.7; bw = 3.4
        ax.add_patch(Rectangle((bx, ry-0.28), bw, 0.56, facecolor=fill, edgecolor=col,
                               linewidth=2.0, joinstyle="miter", zorder=3))
        ax.text(bx+bw/2, ry, txt, ha="center", va="center", fontsize=13, color=col,
                fontweight="bold", zorder=4)
    p = OUT/"frames"/VID/f"{state}.webp"; p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, format="webp", facecolor=CANVAS, dpi=100); plt.close(fig)
    from PIL import Image
    assert Image.open(p).size == (1280, 720), Image.open(p).size
    print(str(p), Image.open(p).size)

render("initial", INITIAL,
       L("공개 출처는 확인됨 — 내부 사용 승인은 별개의 상태입니다",
         "public source confirmed - internal use approval is a SEPARATE state"))
render("with-evidence", WITH_EVIDENCE,
       L("해시 + 법무 승인으로 행이 OK로 바뀌어도 — 고위험 자동 판정 용도는 여전히 stop",
         "hash + legal approval flip rows to OK - high-risk automated use STAYS stop"))
