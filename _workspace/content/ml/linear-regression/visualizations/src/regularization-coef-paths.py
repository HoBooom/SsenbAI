"""4.6 V3 regularization-coef-paths. Four panels (OLS/Ridge/Lasso/ElasticNet): x = log10
alpha, y = standardized coefficient of each of the 8 features. Ridge shrinks smoothly,
Lasso drives some paths to 0, ElasticNet is in between. Single state, computed from the
fixed UCI 24-row 8-feature data."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge, Lasso, ElasticNet, LinearRegression
from sklearn.preprocessing import StandardScaler
from _lrviz import save1280, out_dir_for, L, CANVAS, INK, PRIMARY, ORANGE, MUTED, FAINT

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
Xs = StandardScaler().fit_transform(X)
alphas = np.logspace(-2, 1.5, 20)
la = np.log10(alphas)
OUT = out_dir_for("regularization-coef-paths")
ols = LinearRegression().fit(Xs, y).coef_


def paths(mk):
    return np.array([mk(a).fit(Xs, y).coef_ for a in alphas])


def render():
    P = {
        L("OLS (벌점 없음)", "OLS (no penalty)"): np.tile(ols, (len(alphas), 1)),
        "Ridge (L2)": paths(lambda a: Ridge(alpha=a)),
        "Lasso (L1)": paths(lambda a: Lasso(alpha=a, max_iter=200000)),
        "ElasticNet (L1+L2)": paths(lambda a: ElasticNet(alpha=a, l1_ratio=0.5, max_iter=200000)),
    }
    fig, axes = plt.subplots(1, 4, figsize=(12.8, 7.2), dpi=100, sharey=True)
    fig.patch.set_facecolor(CANVAS)
    for ax, (name, C) in zip(axes, P.items()):
        for j in range(8):
            ax.plot(la, C[:, j], linewidth=2.0, color=PRIMARY if C[-1, j] >= 0 else ORANGE, alpha=0.8)
        ax.axhline(0, color=INK, linewidth=1.0)
        ax.set_title(name, fontsize=13.5, color=INK, fontweight="bold")
        ax.set_xlabel("log10 alpha", fontsize=12, color=INK)
        ax.tick_params(labelsize=10, colors=INK)
        for sp in ax.spines.values():
            sp.set_color(INK); sp.set_linewidth(1.3)
    axes[0].set_ylabel(L("표준화 계수", "standardized coefficient"), fontsize=13, color=INK)
    fig.suptitle(L("계수 경로 : Ridge는 매끄럽게 줄이고, Lasso는 일부를 0으로, ElasticNet은 그 중간입니다",
                   "coefficient paths : Ridge shrinks smoothly, Lasso zeroes some, ElasticNet is between"),
                 fontsize=17, color=INK, fontweight="bold", y=0.98)
    fig.text(0.5, 0.02, L("특성 8개, 같은 표준화 데이터 ; 파랑 = 최종 계수 양수, 주황 = 음수",
                          "8 features, same standardized data ; blue = positive final coef, orange = negative"),
             ha="center", fontsize=12, color=MUTED)
    fig.tight_layout(rect=[0, 0.04, 1, 0.93])
    save1280(fig, OUT, "paths")


render()
