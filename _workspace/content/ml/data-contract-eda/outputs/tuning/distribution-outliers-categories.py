# 검증 환경: python 3.13.3 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""2.4 파라미터 조정 재현 — nb-distribution-outliers-categories-tuning의 표를 그대로 찍습니다.

ml-02-03-category-tail의 `counts < 2` 임계선과 ml-02-03-tail-summary의
`np.quantile(..., 0.90)` 보간 방식을 같은 fixture로 돌립니다.
실행: tools/viz/.venv/bin/python outputs/tuning/distribution-outliers-categories.py
"""
import numpy as np
import pandas as pd

# ml-02-03-category-tail와 글자 그대로 같은 10건입니다.
weather = pd.Series([
    "clear", "clear", "clear", "clear", "clear", "clear",
    "mist", "mist", "rain", "storm",
], name="weather")
counts = weather.value_counts().sort_index()

print("=== 희귀 임계선 세 값 (셀의 `counts < 2` 자리) ===")
print("| 임계선 | rare 목록 | 남는 범주 | 보고에 남는 관측 |")
for threshold in (1, 2, 3):
    rare = sorted(counts[counts < threshold].index.tolist())
    kept_categories = sorted(counts[counts >= threshold].index.tolist())
    kept_rows = int(counts[counts >= threshold].sum())
    print(f"| < {threshold} | {rare} | {len(kept_categories)}개 {kept_categories} "
          f"| {kept_rows}/10 |")

print("\n=== p90 보간 방식 (셀의 `np.quantile(counts, 0.90)` 자리) ===")
hourly = np.array([0, 1, 2, 3, 4, 5, 8, 13, 21, 144])
for method in ("linear", "lower", "nearest", "higher"):
    value = float(np.quantile(hourly, 0.90, method=method))
    observed = value in set(hourly.tolist())
    print(f"| {method} | p90 = {value:.1f} | 관측값인가 {observed} |")
print("관측값 목록:", hourly.tolist())
