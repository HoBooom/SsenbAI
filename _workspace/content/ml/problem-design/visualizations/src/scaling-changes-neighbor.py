"""scaling-changes-neighbor — 거리를 재는 자를 바꾸면 P1의 최근접 이웃이 바뀐다.

v3.1 이관(2026-07-29): frames(webp 2상태) → 경로 C(tools/viz/mplsvg.py).
  막대·눈금이 본질인 수치 플롯이므로 경로 C. 손좌표 SVG로 그리면 반려 대상이다.

데이터 보존(§9): 구 자산과 **완전히 같은 9행**을 쓴다 — Palmer Penguins 공개 데이터에서
  네 측정값이 모두 있는 앞 9행(원본 4행은 측정값이 전부 비어 있어 빠진다. 그래서 P4가 없다).
  거리는 구 자산과 같이 **네 열 전부**에서 잰다. Seed: n/a — 난수 없음.
  구 자산의 결론(원단위 최근접 P2 d=50.27 / 0~1 스케일 최근접 P7 d=0.296)도 그대로다.
  이 두 값은 notebook.json `ml-01-05-scale-neighbor` 의 static_output 과 글자 단위로 같다.

표현을 다시 본 것(§9 "다시 본다"):
  ① 구 자산은 **네 열에서 잰 거리**로 최근접을 고르고는 그것을 **두 열(부리 길이 × 몸무게)**
     산점도에 그렸다. 화면에 있는 것은 2차원 위치인데 결론을 가른 것은 4차원 거리라서,
     학습자가 "왜 P7이 더 가까운가"를 화면에서 검증할 방법이 없었다(브리프 §6-2 4번 —
     결론을 갈라 내는 변수가 fixture 안에만 있음). 그래서 화면을 **거리 자체**로 바꿨다:
     후보 여덟에 대해 P1과의 거리와, 그 거리 제곱을 네 열이 각각 얼마씩 나눠 갖는지를 그린다.
  ② 막대는 **100% 구성비**다. 원단위 거리는 50.27 ~ 925.11 로 18배 차이가 나서 길이 막대로
     그리면 정답인 최단 막대가 화면에서 사라진다(visualization-standard §2 실패모드 3).
     길이 대신 구성비를 그리고 거리 값은 각 줄에 숫자로 적었다 — 원단위에서 여덟 줄이 전부
     몸무게 한 색으로 덮이는 것이 이 자료의 논지다.
  ③ 순위 번호를 줄 왼쪽에 두어 상태를 바꿀 때 **자리가 바뀌는 것이 눈에 남게** 했다.
     줄 순서(P2·P3·P5·P6·P7·P8·P9·P10)는 두 상태에서 같다.
  ④ 색: 네 열을 구분하는 범주색(primary·teal·purple·yellow)이다.
     [R3] 몸무게 열을 magenta 에서 yellow 로 옮겼다 — 같은 절 clustering-assumptions 가 k=4 의
     네 번째 묶음에 magenta 를 쓰므로, 절 안에서 같은 색이 '열'과 '묶음' 두 종류를 가리키고
     있었다(검수 관찰). 근거는 visualization-standard.md §4 다 — "yellow 는 백지 대비가 낮아 주
     계열 선에 부적합하다 … yellow 는 막대·영역 채움에만". 이 자산은 구성비 **막대**라 그 조건에
     맞고, 점 마커가 필요한 clustering 쪽에는 같은 이유로 쓸 수 없다.
     (2026-07-29 R4 정정: 앞서 이 자리에 "DESIGN §4" 라고 적었으나 tools/viz/DESIGN.md 에는 §4 가
     없다. 해당 규정은 visualization-standard.md §4 에 있다 — 규정은 실재하고 문서 지시가 틀렸다.
     DESIGN.md 쪽 관련 기술은 §2 표의 "데이터 범주 … 의미=색 고정" 한 줄이며, 이 절의 범주색 문법은
     primary/teal/purple 에서 이미 그 고정을 벗어나 있으므로 yellow 만 달리 볼 이유가 없다.) 이 절 clustering-assumptions
     의 묶음 색과 같은 팔레트이고 뜻도 같다 — **순서 없는 이름표**. accent 는 이 자산에서
     `최근접` 한 곳에만 쓴다(= 이 화면이 판단을 요구하는 지점).
     [2026-07-29 R2] 처음에는 몸무게 열을 accent 로 두었는데, 원단위 상태에서 여덟 줄이 전부
     accent 로 덮여 **최근접 행의 accent 테두리가 배경과 구분되지 않았다**(검수 지적). accent 가
     '열 이름'과 '판단 지점' 두 뜻을 겸하던 것도 §6-1 ①(한 자산에 두 문법 금지) 위반에 가깝다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "..", "..", "..", "tools", "viz"))
from matplotlib.patches import Rectangle  # noqa: E402
from mplsvg import P, write2d_mpl, L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "scaling-changes-neighbor.html")

# bill_length_mm, bill_depth_mm, flipper_length_mm, body_mass_g
NAME = ["P1", "P2", "P3", "P5", "P6", "P7", "P8", "P9", "P10"]
ROWS = [
    (39.1, 18.7, 181, 3750),   # P1  — 기준 개체
    (39.5, 17.4, 186, 3800),   # P2
    (40.3, 18.0, 195, 3250),   # P3
    (36.7, 19.3, 193, 3450),   # P5
    (39.3, 20.6, 190, 3650),   # P6
    (38.9, 17.8, 181, 3625),   # P7
    (39.2, 19.6, 195, 4675),   # P8
    (34.1, 18.1, 193, 3475),   # P9
    (42.0, 20.2, 190, 4250),   # P10
]
COLS = [
    (L("부리 길이 (mm)", "bill length (mm)"), P.PRIMARY),
    (L("부리 깊이 (mm)", "bill depth (mm)"), P.TEAL),
    (L("날개 길이 (mm)", "flipper length (mm)"), P.PURPLE),
    (L("몸무게 (g)", "body mass (g)"), P.YELLOW),
]

MINS = [min(r[j] for r in ROWS) for j in range(4)]
MAXS = [max(r[j] for r in ROWS) for j in range(4)]


def scaled(row):
    return tuple((v - lo) / (hi - lo) for v, lo, hi in zip(row, MINS, MAXS))


def table(state):
    """(이름, 거리, [열별 제곱 기여]) 리스트 — P1 을 뺀 후보 여덟."""
    pts = ROWS if state == "raw" else [scaled(r) for r in ROWS]
    base = pts[0]
    out = []
    for i in range(1, len(pts)):
        parts = [(pts[i][j] - base[j]) ** 2 for j in range(4)]
        out.append((NAME[i], sum(parts) ** 0.5, parts))
    return out


RAW = table("raw")
SCL = table("scaled")

# 본문·readout·실습 셀이 주장하는 수치를 소스에서 고정한다(1·4절 선례).
assert min(RAW, key=lambda r: r[1])[0] == "P2"
assert min(SCL, key=lambda r: r[1])[0] == "P7"
assert round(min(RAW, key=lambda r: r[1])[1], 2) == 50.27
assert round(min(SCL, key=lambda r: r[1])[1], 3) == 0.296
_p2 = next(r for r in RAW if r[0] == "P2")
_p7 = next(r for r in SCL if r[0] == "P7")
assert round(100 * _p2[2][3] / sum(_p2[2]), 1) == 98.9, 100 * _p2[2][3] / sum(_p2[2])
assert round(100 * _p7[2][1] / sum(_p7[2]), 1) == 90.5, 100 * _p7[2][1] / sum(_p7[2])
# 원단위에서 몸무게 몫이 여덟 줄 모두 98% 이상 — "거리 = 몸무게 차이" 라는 본문 주장의 근거
assert min(100 * r[2][3] / sum(r[2]) for r in RAW) > 98.0
# P7 은 원단위 3위 → 스케일 뒤 1위
assert sorted(RAW, key=lambda r: r[1]).index(_p2) == 0
assert [n for n, _, _ in sorted(RAW, key=lambda r: r[1])].index("P7") == 2
# 본문: 몸무게 한 열만으로 잰 P1–P2 거리가 50이고, 네 열을 다 넣어도 50.27 (0.27 증가)
assert abs(_p2[2][3] ** 0.5 - 50.0) < 1e-9
assert abs(round(sum(_p2[2]) ** 0.5 - 50.0, 2) - 0.27) < 1e-9


def draw(ax, state):
    fig = ax.figure
    # 모든 상태에서 캔버스 범위를 고정한다(bbox_inches="tight" 로 viewBox 가 흔들리지 않게).
    fig.add_artist(Rectangle((0, 0), 1, 1, transform=fig.transFigure,
                             facecolor="none", edgecolor="none", linewidth=0))
    rows = RAW if state == "raw" else SCL
    order = {n: i + 1 for i, (n, _, _) in enumerate(sorted(rows, key=lambda r: r[1]))}
    nearest = min(rows, key=lambda r: r[1])[0]
    digits = 2 if state == "raw" else 3

    ax.set_position([0.005, 0.02, 0.99, 0.96])
    ax.set_xlim(-0.46, 1.02)
    ax.set_ylim(len(rows) - 0.30, -1.80)          # 위에서 아래로
    ax.set_facecolor("none")
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)

    # 기준 개체 P1 — 화면에 값이 있어야 거리를 직접 검산할 수 있다
    ax.text(-0.46, -1.50,
            L("기준 P1 — 부리 39.1 / 깊이 18.7 / 날개 181 / 몸무게 3750",
              "reference P1 — 39.1 / 18.7 / 181 / 3750"),
            fontsize=9.5, fontweight="bold", color=P.INK, ha="left", va="center")
    ax.text(-0.46, -0.85, L("순위", "rank"), fontsize=8.5, color=P.MUTED,
            ha="left", va="center")
    ax.text(-0.345, -0.85, L("개체", "row"), fontsize=8.5, color=P.MUTED,
            ha="left", va="center")
    ax.text(-0.03, -0.85, L("P1과의 거리", "distance from P1"), fontsize=8.5,
            color=P.MUTED, ha="right", va="center")
    ax.text(0.0, -0.85,
            L("거리 제곱을 네 열이 나눠 갖는 몫 (%)",
              "share of squared distance by column (%)"),
            fontsize=8.5, color=P.MUTED, ha="left", va="center")
    ax.plot([-0.46, 1.0], [-0.42, -0.42], color=P.HAIRLINE, linewidth=1.0)

    for y, (name, dist, parts) in enumerate(rows):
        hot = name == nearest
        col = P.ACCENT if hot else P.INK
        ax.text(-0.44, y, "%d" % order[name], fontsize=10, fontweight="bold",
                color=col, ha="left", va="center")
        ax.text(-0.345, y, name, fontsize=10, fontweight="bold", color=col,
                ha="left", va="center")
        ax.text(-0.03, y, ("%%.%df" % digits) % dist, fontsize=10,
                fontweight="bold" if hot else "normal", color=col,
                ha="right", va="center")
        left = 0.0
        total = sum(parts)
        for j, (_, ccol) in enumerate(COLS):
            wid = parts[j] / total
            ax.add_patch(Rectangle((left, y - 0.30), wid, 0.60, facecolor=ccol,
                                   edgecolor=P.PAPER, linewidth=0.7, zorder=2))
            if wid > 0.12:
                # 99.95% 이상을 "100.0%" 로 반올림하면 정확히 100 인 것처럼 읽힌다.
                lab = ">99.9%" if wid < 1.0 and wid >= 0.9995 else "%.1f%%" % (wid * 100)
                # yellow 채움 위에서는 흰 글자가 읽히지 않는다(visualization-standard §4 — 백지 대비가 낮다)
                ax.text(left + wid / 2, y, lab, fontsize=8.5,
                        fontweight="bold",
                        color=P.INK if ccol == P.YELLOW else P.PAPER,
                        ha="center", va="center", zorder=3)
            left += wid
        if hot:
            ax.add_patch(Rectangle((0.0, y - 0.34), 1.0, 0.68, facecolor="none",
                                   edgecolor=P.ACCENT, linewidth=1.8, zorder=4))
            ax.text(1.0, y - 0.52, L("최근접", "nearest"), fontsize=8.5,
                    fontweight="bold", color=P.ACCENT, ha="right", va="center")


NARROW_CSS = """
@media (max-width:470px){
 body{padding:10px 10px 14px}
 .kicker{font-size:10px}
 h1{font-size:15px;margin:0 0 8px}
 .steps{gap:6px;margin-bottom:8px}
 .steps button{font-size:11.5px;padding:6px 9px}
 .legend{gap:8px;font-size:11px;margin-bottom:6px}
 .stage{padding:8px}
 .readout{grid-template-columns:1fr;gap:6px;margin-top:8px}
 .cell{padding:6px 9px}
 .cell .k{font-size:11px;margin-bottom:2px}
 .cell .v{font-size:14px}
 .note{font-size:11.5px;margin-top:8px}
}
"""


def _narrow(path):
    """좁은 폭에서 문서가 세로로 늘어나는 것을 줄인다(브리프 §5-1 — 선언값만 올리지 않는다).
    공용 mplsvg 는 미디어 쿼리를 넣지 않으므로 생성된 파일에 이 절에서만 덧붙인다."""
    with open(path, encoding="utf-8") as fh:
        doc = fh.read()
    doc = doc.replace("</style></head><body>", NARROW_CSS + "</style></head><body>", 1)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)


MATH = {
    "kind": "numeric",
    "fixture": {
        "rows": [list(r) for r in ROWS],
        "mins": MINS,
        "maxs": MAXS,
    },
    "claims": [
        {"id": "raw_nearest_dist",
         "shown_as": "원단위에서 P1과 가장 가까운 개체(P2)까지의 거리",
         "js": "VIZMATH.nearest(rows, false).d",
         "ref": "min([sp.sqrt(sum([(rows[i][j]-rows[0][j])**2 for j in range(4)])) "
                "for i in range(1, len(rows))])",
         "value": 50.267783, "tol": 1e-5, "in_asset": "50.27"},
        {"id": "scaled_nearest_dist",
         "shown_as": "0~1 스케일에서 P1과 가장 가까운 개체(P7)까지의 거리",
         "js": "VIZMATH.nearest(rows, true).d",
         "ref": "min([sp.sqrt(sum([((rows[i][j]-mins[j])/(maxs[j]-mins[j]) - "
                "(rows[0][j]-mins[j])/(maxs[j]-mins[j]))**2 for j in range(4)])) "
                "for i in range(1, len(rows))])",
         "value": 0.295698, "tol": 1e-5, "in_asset": "0.296"},
        {"id": "raw_nearest_index",
         "shown_as": "원단위 최근접 개체의 행 번호(P1을 0으로 셀 때)",
         "js": "VIZMATH.nearest(rows, false).i",
         "ref": "sorted([(sp.sqrt(sum([(rows[i][j]-rows[0][j])**2 for j in range(4)])), i) "
                "for i in range(1, len(rows))])[0][1]",
         "value": 1, "tol": 1e-9, "in_asset": "P2"},
        {"id": "scaled_nearest_index",
         "shown_as": "0~1 스케일 최근접 개체의 행 번호(P1을 0으로 셀 때)",
         "js": "VIZMATH.nearest(rows, true).i",
         "ref": "sorted([(sp.sqrt(sum([((rows[i][j]-mins[j])/(maxs[j]-mins[j]) - "
                "(rows[0][j]-mins[j])/(maxs[j]-mins[j]))**2 for j in range(4)])), i) "
                "for i in range(1, len(rows))])[0][1]",
         "value": 5, "tol": 1e-9, "in_asset": "P7"},
        {"id": "mass_share_raw_p2",
         "shown_as": "원단위 P1–P2 거리 제곱에서 몸무게 열이 차지하는 몫 (%)",
         "js": "VIZMATH.share(rows, false, 1, 3)",
         "ref": "100*(rows[1][3]-rows[0][3])**2 / "
                "sum([(rows[1][j]-rows[0][j])**2 for j in range(4)])",
         "value": 98.937397, "tol": 1e-4, "in_asset": "98.9%"},
        {"id": "depth_share_scaled_p7",
         "shown_as": "0~1 스케일 P1–P7 거리 제곱에서 부리 깊이 열이 차지하는 몫 (%)",
         "js": "VIZMATH.share(rows, true, 5, 1)",
         "ref": "100*((rows[5][1]-mins[1])/(maxs[1]-mins[1]) - "
                "(rows[0][1]-mins[1])/(maxs[1]-mins[1]))**2 / "
                "sum([((rows[5][j]-mins[j])/(maxs[j]-mins[j]) - "
                "(rows[0][j]-mins[j])/(maxs[j]-mins[j]))**2 for j in range(4)])",
         "value": 90.466756, "tol": 1e-4, "in_asset": "90.5%"},
        {"id": "raw_rank_of_p7",
         "shown_as": "원단위에서 P7의 순위(1이 최근접)",
         "js": "VIZMATH.rank(rows, false, 5)",
         "ref": "1 + len([i for i in range(1, len(rows)) if "
                "sum([(rows[i][j]-rows[0][j])**2 for j in range(4)]) < "
                "sum([(rows[5][j]-rows[0][j])**2 for j in range(4)])])",
         "value": 3, "tol": 1e-9, "in_asset": False},
        {"id": "min_mass_share_raw",
         "shown_as": "원단위 여덟 줄에서 몸무게 몫의 최솟값 (%)",
         "js": "VIZMATH.minMassShare(rows)",
         "ref": "min([100*(rows[i][3]-rows[0][3])**2 / "
                "sum([(rows[i][j]-rows[0][j])**2 for j in range(4)]) "
                "for i in range(1, len(rows))])",
         "value": 98.937397, "tol": 1e-4, "in_asset": False},
    ],
}

MATH_JS = """/* 순수 함수만 — DOM 접근 금지(mathcheck 가 node 로 단독 실행한다) */
var VIZMATH=(function(){
  function prep(rows,doScale){
    if(!doScale) return rows.map(function(r){return r.slice();});
    var lo=[],hi=[],j,i;
    for(j=0;j<4;j++){ lo[j]=rows[0][j]; hi[j]=rows[0][j];
      for(i=1;i<rows.length;i++){ if(rows[i][j]<lo[j])lo[j]=rows[i][j];
                                  if(rows[i][j]>hi[j])hi[j]=rows[i][j]; } }
    return rows.map(function(r){ return r.map(function(v,j){
      return (v-lo[j])/(hi[j]-lo[j]); }); });
  }
  function parts(rows,doScale,i){
    var p=prep(rows,doScale), out=[];
    for(var j=0;j<4;j++){ var d=p[i][j]-p[0][j]; out.push(d*d); }
    return out;
  }
  function d2(rows,doScale,i){
    var pr=parts(rows,doScale,i), s=0;
    for(var j=0;j<4;j++) s+=pr[j];
    return s;
  }
  function nearest(rows,doScale){
    var best=1, bd=d2(rows,doScale,1);
    for(var i=2;i<rows.length;i++){ var v=d2(rows,doScale,i); if(v<bd){bd=v;best=i;} }
    return {i:best, d:Math.sqrt(bd)};
  }
  function rank(rows,doScale,i){
    var v=d2(rows,doScale,i), n=1;
    for(var k=1;k<rows.length;k++) if(k!==i && d2(rows,doScale,k)<v) n++;
    return n;
  }
  function share(rows,doScale,i,col){ return 100*parts(rows,doScale,i)[col]/d2(rows,doScale,i); }
  function minMassShare(rows){
    var m=Infinity;
    for(var i=1;i<rows.length;i++){ var v=share(rows,false,i,3); if(v<m)m=v; }
    return m;
  }
  return {nearest:nearest, rank:rank, share:share, minMassShare:minMassShare};
})();"""

write2d_mpl(
    os.path.abspath(OUT),
    title="Rescaling changes which row is nearest",
    purpose="거리를 재는 자(단위)를 바꾸면 같은 아홉 행에서 P1의 최근접 이웃이 바뀐다. 원단위에서는 거리의 99퍼센트가 몸무게 한 열에서 나온다.",
    kicker=L("1장 · 레이블이 없을 때", "ch.1 · learning without labels"),
    h1=L("같은 아홉 행, 자를 바꾸면 이웃이 바뀝니다",
         "same nine rows, a different ruler gives a different neighbour"),
    states=[
        ("raw", L("원단위", "raw units"),
         "여덟 후보가 P1과의 거리 순위·거리 값과 함께 줄지어 있고, 각 줄의 막대는 그 거리 제곱을 네 열이 나눠 갖는 몫이다. 여덟 줄 모두 몸무게 색이 막대의 99퍼센트를 덮는다. 최근접은 P2이고 거리는 50.27이다.",
         draw),
        ("scaled", L("0~1 스케일", "min-max scaled"),
         "각 열을 0에서 1 사이로 맞춘 뒤의 같은 그림이다. 막대에서 몸무게 색의 몫이 줄고 네 색이 섞인다. 최근접이 P7로 바뀌고 거리는 0.296이며, 원단위에서 3위였던 P7이 1위로 올라온다.",
         draw),
    ],
    legend=[(lab, "var(--viz-primary)") if c == P.PRIMARY else
            (lab, "var(--viz-teal)") if c == P.TEAL else
            (lab, "var(--viz-purple)") if c == P.PURPLE else
            (lab, "var(--viz-yellow)")
            for lab, c in COLS] + [(L("최근접 — 이 화면이 묻는 것", "nearest — what this figure asks"),
                                    "var(--viz-accent)")],
    readout=[
        (L("원단위 최근접", "nearest, raw"), "P2 (d = 50.27)"),
        (L("0~1 스케일 최근접", "nearest, scaled"), "P7 (d = 0.296)"),
        (L("원단위 P1–P2 거리의 몸무게 몫", "mass share, raw P1–P2"), "98.9%"),
        (L("스케일 뒤 P1–P7 거리의 부리 깊이 몫", "depth share, scaled P1–P7"), "90.5%"),
    ],
    note='<math display="inline"><mi>d</mi><mo>=</mo><msqrt><mrow><mo>&#8721;</mo>'
         '<msup><mrow><mo>(</mo><msub><mi>x</mi><mi>j</mi></msub><mo>&#8722;</mo>'
         '<msub><mi>z</mi><mi>j</mi></msub><mo>)</mo></mrow><mn>2</mn></msup></mrow></msqrt>'
         '</math> &#8212; 자를 바꿔도 식은 그대로입니다. 바뀌는 것은 '
         '<math display="inline"><msub><mi>x</mi><mi>j</mi></msub></math> 에 어떤 단위의 '
         '숫자가 들어가는가뿐입니다. 아홉 행은 Palmer Penguins 공개 데이터의 실제 값입니다.',
    math=MATH, math_js=MATH_JS, w=7.2, h=3.35, seed="n/a")

_narrow(os.path.abspath(OUT))
