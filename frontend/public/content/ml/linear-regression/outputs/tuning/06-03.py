# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""6.3 `-tuning` 판정 근거 — 이 절에는 `-tuning` 셀을 만들지 않았습니다.

`lr`은 실제 조정값이지만 개념 본문의 「세 학습률의 경로」 자료가 이미 세 값으로 같은
교환을 보여 주므로 비교표를 다시 만들지 않았습니다. nb-06-03-reading 말미가 인용하는
수치(닫힌 해, 스텝을 늘렸을 때의 w)를 여기서 찍습니다.
fixture·표준화·루프는 ml-04-03-gd-steps 답안과 동일합니다(난수 없음, 결정론).
실행: tools/viz/.venv/bin/python outputs/tuning/06-03.py
"""
import numpy as np

# ml-04-03-gd-steps와 같은 8행입니다. UCI Concrete 원본 행 1,45,90,135,179,224,269,314.
x = np.array([540.0, 427.5, 439.0, 362.6, 286.3, 166.09, 212.0, 295.71])
y = np.array([79.986111, 41.542997, 39.300132, 71.298713,
              76.800732, 33.543007, 47.815161, 52.041648])

xs = (x - x.mean()) / x.std()
ys = (y - y.mean()) / y.std()


def run(lr, steps=6):
    """셀과 같은 루프입니다 — 출력은 '갱신 전' 상태, history[k]가 step k의 loss입니다."""
    w = b = 0.0
    history, w_history = [], []
    for _ in range(steps):
        prediction = w * xs + b
        history.append(np.mean((prediction - ys) ** 2))
        w_history.append(w)
        error = prediction - ys
        w -= lr * 2 * np.mean(error * xs)
        b -= lr * 2 * np.mean(error)
    run.w_history = w_history
    return history, w, b


print("=== 표: lr 세 설정 (6 steps) ===")
print(f"{'lr':>6} {'step 5 loss':>12} {'final w':>9} {'final b':>9}")
for lr in (0.05, 0.2, 0.5):
    history, w, b = run(lr)
    print(f"{lr:>6} {history[5]:>12.4f} {w:>9.4f} {b:>9.4f}")

# 닫힌 해 — xs가 표준화돼 있으므로 w* = mean(xs*ys)/mean(xs*xs)입니다.
w_opt = float(np.mean(xs * ys) / np.mean(xs * xs))
loss_opt = float(np.mean((w_opt * xs - ys) ** 2))
print("\n=== 닫힌 해 ===")
print(f"w_opt {w_opt:.4f}  loss_opt {loss_opt:.4f}")
print(f"셀의 step 5 출력 w=0.3619 loss=0.8470 과의 거리: "
      f"dw={w_opt - 0.3619:.4f} ({100 * (w_opt - 0.3619) / w_opt:.1f}%)  "
      f"dloss={0.8470 - loss_opt:.4f} ({100 * (0.8470 - loss_opt) / loss_opt:.1f}%)")

print("\n=== lr=0.2에서 스텝을 늘리면 ===")
for steps in (6, 11, 21, 41):
    history, w, _ = run(0.2, steps)
    print(f"steps {steps - 1:>2} 갱신 후  w {w:.4f}  loss {history[-1]:.4f}")

print("\n=== 절벽 ===")
for lr in (0.9, 1.0, 1.1):
    history, w, _ = run(lr)
    print(f"lr {lr:>4} step 5 loss {history[5]:.4f}  final w {w:.4f}")
    print(f"        loss {[round(float(v), 4) for v in history]}")
    print(f"           w {[round(float(v), 4) for v in run.w_history]}")

print("\n=== 눈금이 어디서 오는가 ===")
print(f"표준화 후 mean(xs^2) = {np.mean(xs * xs):.4f}  ->  최적 lr {0.5 / np.mean(xs * xs):.4f}, "
      f"발산 경계 {1.0 / np.mean(xs * xs):.4f}")
print(f"원단위 mean(x^2) = {np.mean(x * x):.3f}  ->  최적 lr {0.5 / np.mean(x * x):.3e}")
