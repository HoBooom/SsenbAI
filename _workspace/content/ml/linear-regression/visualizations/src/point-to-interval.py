"""4.7 V4 point-to-interval. Six test rows as horizontal error bars: actual, point
prediction, and a shared half-width of 24.210 MPa. Five of six actuals fall inside
(coverage 0.833) but that is not a long-run 80% guarantee. Computed from the fixed 24 rows
with random_state=42."""
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from _lrviz import new_fig, save1280, out_dir_for, L, INK, PRIMARY, ORANGE, MUTED, FAINT, GREEN, RED

rows = np.array([
 [540,0,0,162,2.5,1040,676,28,79.986111],[427.5,47.5,0,228,0,932,594,90,41.542997],
 [439,177,0,186,11.1,884.9,707.9,3,39.300132],[362.6,189,0,164.9,11.6,944.7,755.8,28,71.298713],
 [286.3,200.9,0,144.7,11.2,1004.6,803.7,91,76.800732],[166.09,0,163.27,176.46,4.49,1058.6,780.09,100,33.543007],
 [212,0,124.78,159,7.84,1085.4,799.54,100,47.815161],[295.71,0,95.64,171.54,8.87,955.14,859.2,100,52.041648],
 [277.19,97.82,24.46,160.7,11.19,1061.7,782.46,56,66.824014],[285,190,0,163,7.6,1031,685,28,53.579180],
 [178.03,129.8,118.6,179.94,3.57,1007.3,746.8,56,48.587374],[387,20,94,157,13.93,938,845,7,45.898417],
 [393,0,0,192,0,940.6,785.6,28,39.604880],[181.9,272.8,0,185.7,0,1012.4,714.3,7,12.372647],
 [236,0,0,193,0,968,885,7,9.990507],[236,157,0,192,0,972.6,749.1,7,20.416074],
 [141.3,212,0,203.5,0,971.8,748.5,90,39.662107],[350,0,0,203,0,974,775,56,29.978416],
 [393,0,0,192,0,940,758,90,48.794217],[156,243,0,180,11,1022,698,28,37.362704],
 [143,169,143,191,8,967,643,28,29.723310],[145.9,230.5,0,202.5,3.4,827,871.8,28,32.720463],
 [154.8,0,142.8,193.3,9.1,877.2,867.7,28,9.738159],[260.9,100.5,78.3,200.6,8.6,864.5,761.5,28,32.401235],
], dtype=float)
X, y = rows[:, :8], rows[:, 8]
Xd, Xt, Yd, Yt = train_test_split(X, y, test_size=6, random_state=42)
Xtr, Xc, Ytr, Yc = train_test_split(Xd, Yd, test_size=5, random_state=42)
model = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(Xtr, Ytr)
hw = float(np.quantile(np.abs(Yc - model.predict(Xc)), 0.8, method="higher"))
pred = model.predict(Xt)
cov = float(np.mean((Yt >= pred - hw) & (Yt <= pred + hw)))
OUT = out_dir_for("point-to-interval")


def render():
    fig, ax = new_fig()
    order = np.argsort(pred)
    for k, idx in enumerate(order):
        p = pred[idx]; a = Yt[idx]
        inside = (p - hw) <= a <= (p + hw)
        c = GREEN if inside else RED
        ax.plot([p - hw, p + hw], [k, k], color=PRIMARY, linewidth=3.0, alpha=0.5, zorder=2)
        ax.plot([p - hw, p - hw], [k - 0.16, k + 0.16], color=PRIMARY, linewidth=2.4, zorder=2)
        ax.plot([p + hw, p + hw], [k - 0.16, k + 0.16], color=PRIMARY, linewidth=2.4, zorder=2)
        ax.scatter([p], [k], marker="o", s=130, color=PRIMARY, zorder=4,
                   label=L("점 예측", "point prediction") if k == 0 else None)
        ax.scatter([a], [k], marker="D", s=140, color=c, edgecolor=INK, linewidth=1.2,
                   zorder=5, label=L("실제값", "actual") if k == 0 else None)
        ax.text(90, k, L("포함", "IN") if inside else L("이탈", "OUT"), fontsize=13, color=c,
                fontweight="bold", va="center", ha="center")
    ax.text(0.5, 0.955, L("점 예측 + 반폭 24.210 MPa 구간 : 커버리지 0.833 (6개 중 5개)",
                          "point + half-width 24.210 MPa interval : coverage 0.833 (5 of 6)"),
            transform=ax.transAxes, ha="center", fontsize=19, color=INK, fontweight="bold")
    ax.set_xlim(-5, 98); ax.set_ylim(-0.7, 5.8)
    ax.set_yticks(range(6))
    ax.set_yticklabels([L("테스트 %d행", "test row %d") % (i + 1) for i in range(6)])
    ax.set_xlabel("strength (MPa)", fontsize=16, color=INK)
    ax.tick_params(labelsize=12, colors=INK)
    ax.legend(loc="upper left", fontsize=12, frameon=True)
    for sp in ax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.6)
    ax.text(0.02, 0.04, L("표본이 작고 분할도 한 번입니다 — 장기 80% 보장이 아닙니다",
                          "small sample, single split - not a long-run 80% guarantee"),
            transform=ax.transAxes, fontsize=13, color=MUTED)
    fig.tight_layout()
    save1280(fig, OUT, "intervals")
    assert abs(hw - 24.210) < 0.01 and abs(cov - 0.833) < 0.01, (hw, cov)


render()
