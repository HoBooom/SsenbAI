"""7.3 decision-boundary-limits — `-tuning` 비교표 재현 스크립트.

nb-decision-boundary-limits-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
XOR 네 점·상호작용 축·solver·random_state 는 ml-05-03-xor-interaction 셀과
글자 그대로 같고, 바뀌는 것은 두 LogisticRegression 의 C 하나뿐입니다.

실행: tools/viz/.venv/bin/python outputs/tuning/decision-boundary-limits.py
"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# ---- ml-05-03-xor-interaction 셀과 동일한 fixture ----
X = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
y = np.array([0, 1, 1, 0])
X_interaction = np.column_stack([X, X[:, 0] * X[:, 1]])

print(f"XOR {len(X)}점 · 정답 y={y.tolist()} — 이 네 점이 곧 전체 데이터입니다.")
print("셀의 설정은 두 모델 모두 C=100.0 이고, 아래에서 그 자리에만 값을 바꿔 넣습니다.")
print()

header = ("C", "linear pred", "lin acc", "|coef| linear",
          "interaction pred", "int acc", "coef x1*x2")
print(f"{header[0]:<9}{header[1]:>16}{header[2]:>9}{header[3]:>16}"
      f"{header[4]:>20}{header[5]:>9}{header[6]:>13}")

rows = []
for C in (1.0, 10.0, 100.0):
    linear = LogisticRegression(C=C, solver="lbfgs", random_state=0).fit(X, y)
    expanded = LogisticRegression(C=C, solver="lbfgs", random_state=0).fit(X_interaction, y)
    lin_pred = linear.predict(X).tolist()
    exp_pred = expanded.predict(X_interaction).tolist()
    lin_acc = accuracy_score(y, lin_pred)
    exp_acc = accuracy_score(y, exp_pred)
    lin_coef_max = float(np.abs(linear.coef_[0]).max())
    interaction_coef = float(expanded.coef_[0][2])
    exp_p = expanded.predict_proba(X_interaction)[:, 1]
    rows.append((C, lin_pred, lin_acc, lin_coef_max, exp_pred, exp_acc,
                 interaction_coef, exp_p))
    print(f"{C:<9}{str(lin_pred):>16}{lin_acc:>9.2f}{lin_coef_max:>16.3f}"
          f"{str(exp_pred):>20}{exp_acc:>9.2f}{interaction_coef:>13.3f}")
print()

# 표 본문이 인용하는 파생 값들
print("linear 쪽 계수는 세 설정에서 전부 0 근처입니다 (규제가 아니라 대칭 때문입니다):")
for C, lin_pred, lin_acc, lin_coef_max, *_ in rows:
    print(f"  C={C}: max|coef|={lin_coef_max:.3f} (지수표기 {lin_coef_max:.2e}) "
          f"예측={lin_pred} 정확도={lin_acc:.2f}")
print()
print(f"linear 예측이 세 설정에서 모두 같은가: {len({tuple(r[1]) for r in rows}) == 1}")
print(f"interaction 정확도: C=1.0 {rows[0][5]:.2f} · C=10.0 {rows[1][5]:.2f} "
      f"· C=100.0 {rows[2][5]:.2f}")
print(f"interaction 계수 크기: {rows[0][6]:.3f} -> {rows[1][6]:.3f} -> {rows[2][6]:.3f} "
      f"(C=10.0 에서 C=100.0 로 {abs(rows[2][6] / rows[1][6]):.1f}배)")
for C, *_rest in rows:
    p = [r for r in rows if r[0] == C][0][7]
    print(f"C={C} 확장 공간 확률: {np.round(p, 3).tolist()}")
print()
print("C=1.0 은 sklearn 기본값입니다 — 셀의 C=100.0 을 지우고 돌리면 여기로 떨어집니다.")
