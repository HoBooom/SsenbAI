"""7.1 log-odds-sigmoid — `-tuning` 비교표 재현 스크립트.

nb-log-odds-sigmoid-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
fixture(6행)·probe(4건)·solver·random_state 는 ml-05-01-fit-probability 셀과
글자 그대로 같고, 바뀌는 것은 LogisticRegression 의 C 하나뿐입니다.

실행: tools/viz/.venv/bin/python outputs/tuning/log-odds-sigmoid.py
"""
import numpy as np
from sklearn.linear_model import LogisticRegression

# ---- ml-05-01-fit-probability 셀과 동일한 fixture ----
X = np.array([[-2.0], [-1.0], [0.0], [1.0], [2.0], [3.0]])
y = np.array([0, 0, 0, 1, 1, 1])
probe = np.array([[-1.0], [0.0], [1.0], [2.0]])

print(f"train={len(X)}행 (음성 3·양성 3, x=-2..3에서 선형분리 가능) probe={len(probe)}건")
print("셀의 설정은 C=1.0 이고, 아래에서 그 자리에만 값을 바꿔 넣습니다.")
print()

header = ("C", "p(x=-1)", "p(x=0)", "p(x=+1)", "p(x=+2)", "gap(+2,+1)",
          "spread", "boundary_x", "class")
print(f"{header[0]:<8}{header[1]:>10}{header[2]:>9}{header[3]:>10}{header[4]:>10}"
      f"{header[5]:>12}{header[6]:>9}{header[7]:>12}{header[8]:>16}")

rows = []
for C in (0.01, 1.0, 100.0):
    model = LogisticRegression(C=C, solver="lbfgs", random_state=0).fit(X, y)
    # 셀과 같은 방식으로 양성 열을 찾습니다 — 열 번호를 상수로 쓰지 않습니다.
    positive_index = int(np.where(model.classes_ == 1)[0][0])
    p = model.predict_proba(probe)[:, positive_index]
    w = float(model.coef_[0][0])
    b = float(model.intercept_[0])
    # p=0.5 가 되는 x — 판정이 갈리는 자리입니다.
    boundary_x = -b / w
    predicted = (p >= 0.5).astype(int).tolist()
    gap = p[3] - p[2]          # 상위 두 건의 간격 — 검토 우선순위가 살아 있는가
    spread = p.max() - p.min()  # 네 건이 확률 축 위에서 차지하는 폭
    rows.append((C, p, w, b, boundary_x, gap, spread, predicted))
    print(f"{C:<8}{p[0]:>10.3f}{p[1]:>9.3f}{p[2]:>10.3f}{p[3]:>10.3f}"
          f"{gap:>12.3f}{spread:>9.3f}{boundary_x:>12.3f}{str(predicted):>16}")
print()

# 표 본문이 인용하는 파생 값들
for C, p, w, b, bx, gap, spread, predicted in rows:
    print(f"C={C}: w={w:+.3f} b={b:+.3f} 판정={predicted} "
          f"경계 x={bx:.3f} (소수 넷째 자리까지 {bx:.4f})")
print()
print(f"세 설정의 판정이 모두 같은가: {len({tuple(r[7]) for r in rows}) == 1}")
print(f"세 설정의 경계 x가 소수 셋째 자리까지 같은가: "
      f"{len({round(r[4], 3) for r in rows}) == 1}")
print(f"상위 두 건 간격 gap: C=0.01 {rows[0][5]:.3f} · C=1.0 {rows[1][5]:.3f} "
      f"· C=100.0 {rows[2][5]:.3f} — 가운데가 가장 큽니다")
print(f"x=+2 한 건이 C 에 따라 받는 값: {rows[0][1][3]:.3f} / "
      f"{rows[1][1][3]:.3f} / {rows[2][1][3]:.3f} (같은 건, 같은 데이터)")
print()
# 지금 셀(C=1.0)의 네 확률이 판정선 0.5에서 얼마나 떨어져 있는가
cell_p = rows[1][1]
for x, value in zip((-1, 0, 1, 2), cell_p):
    print(f"C=1.0 x={x:+d} p={value:.3f} — 0.5에서 {abs(value - 0.5):.3f}")
