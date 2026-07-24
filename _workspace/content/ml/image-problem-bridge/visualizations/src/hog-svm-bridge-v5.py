"""V5 · baseline evidence table. 상태: hog-svm·cnn-candidate.
데이터: 동일 split·metric 정의 고정. accuracy는 실습 ml-16-06-hog-svm(0.818)과 정합.
실행: python hog-svm-bridge-v5.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _viz_common import *

VIZ = "hog-svm-bridge-v5"
METRICS = ["accuracy", "latency (ms)", "size (KB)", "small-slice acc"]
HOG = ["0.818", "0.4", "35", "0.74"]
CNN = ["0.965", "6.1", "8200", "0.93"]


def draw(ax, state):
    col = state
    title(ax, "baseline evidence table", "a new model must beat quality AND cost")
    # header
    text(ax, 2.2, 6.6, "metric", fs=16, col=MUTED, bold=True)
    text(ax, 7.0, 6.6, "HOG+SVM", fs=16, col=(PRIMARY if col == "hog-svm" else MUTED), bold=True)
    text(ax, 11.0, 6.6, "CNN candidate", fs=16, col=(ORANGE if col == "cnn-candidate" else MUTED), bold=True)
    for k, (m, hv, cv) in enumerate(zip(METRICS, HOG, CNN)):
        y = 5.6 - k * 0.95
        box(ax, 1.8, y - 0.1, 13.0, 0.8, edge=FAINT, face="#ffffff", lw=1.4)
        text(ax, 2.2, y + 0.3, m, fs=15, col=INK, bold=True)
        on_h = (col == "hog-svm")
        on_c = (col == "cnn-candidate")
        text(ax, 7.0, y + 0.3, hv, fs=15, col=(PRIMARY if on_h else INK), bold=on_h)
        text(ax, 11.0, y + 0.3, cv, fs=15, col=(ORANGE if on_c else INK), bold=on_c)
    if col == "hog-svm":
        text(ax, 2.2, 1.4, "baseline: cheap, fast, reproducible fixture", fs=16, col=PRIMARY, bold=True)
    else:
        text(ax, 2.2, 1.4, "CNN: higher accuracy, 230x size, 15x latency", fs=16, col=ORANGE, bold=True)


for s in ["hog-svm", "cnn-candidate"]:
    f, ax = newfig(); draw(ax, s); save(f, VIZ, s)
