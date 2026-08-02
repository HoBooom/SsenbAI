# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · pandas 3.0.3 (tools/viz/.venv)
"""4.3 `-tuning` 재현 재현 — nb-categorical-encoding-tuning의 표를 그대로 찍습니다.

ml-10-02-onehot과 같은 train 4행·request 2행에서 OneHotEncoder의
`min_frequency`만 바꿔 열 이름·train 벡터·unseen 판정을 함께 봅니다.
실행: tools/viz/.venv/bin/python outputs/tuning/categorical-encoding.py
"""
import pandas as pd
from sklearn.preprocessing import OneHotEncoder

train = pd.DataFrame({"job": ["admin", "tech", "service", "admin"]})
request = pd.DataFrame({"job": ["tech", "artist"]})
print("train 빈도", train["job"].value_counts().sort_index().to_dict())

print("\n=== min_frequency 세 값 ===")
for setting in ("없음", 2, 3):
    kwargs = {} if setting == "없음" else {"min_frequency": setting}
    encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False, **kwargs).fit(train)
    names = encoder.get_feature_names_out().tolist()
    train_vectors = encoder.transform(train).astype(int)
    request_vectors = encoder.transform(request).astype(int)
    is_unknown = (request_vectors.sum(axis=1) == 0).astype(int)
    distinct = {tuple(row) for row in train_vectors.tolist()}
    print(f"| {setting} | {len(names)}개 {names} "
          f"| train 4행이 받는 서로 다른 벡터 {len(distinct)}가지 "
          f"| artist is_unknown {int(is_unknown[1])} |")
    print(f"    train 벡터 {train_vectors.tolist()}")
    print(f"    request 표\n{pd.DataFrame(request_vectors, columns=names, index=request['job']).to_string()}")

print("\n=== max_categories도 같은 눈금입니다 ===")
for cap in (1, 2, 3):
    encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False, max_categories=cap).fit(train)
    print(f"max_categories={cap} -> {encoder.get_feature_names_out().tolist()}")
