#!/usr/bin/env python3
"""Migrate only the 13 visible chapter-7 entries; keep hidden legacy SVD frames."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
P=HERE.parent/"index.json"
d=json.loads(P.read_text())
labels={
"basis-change-states":("같은 벡터, 두 기저",["표준 기저","30° 회전 기저"]),
"basis-coordinates-path":("음수 기저 좌표의 경로",["좌표 경로"]),
"eigenvector-direction-states":("일반 벡터와 고유직선",["일반 벡터","고유벡터"]),
"eigen-scale-arrows":("고유직선별 배율",["방향별 배율"]),
"svd-rotate-stretch-rotate-states":("SVD 입력·출력 공간",["입력 축 정렬 — V^T","방향별 전달 — Σ","출력 축 배치 — U"]),
"singular-value-ranking":("특이값 내림차순",["특이값 순위표"]),
"pca-principal-axes-states":("PCA 축과 투영 손실",["주성분 축과 3D 관점","PC1 투영과 거리 변화"]),
"pca-covariance-eigen":("공분산에서 주성분 분산으로",["공분산 → 고유값"]),
"low-rank-reconstruction-states":("저랭크 복원",["원본 (전체 rank)","rank-1 근사","rank-3 근사"]),
"low-rank-storage-blocks":("저랭크 정확 저장량",["정확한 저장량"]),
"chapter-flow-map":("7장 구조도",["장 구조도"]),
"recsys-latent-factors-states":("추천 잠재요인",["관측 평점 행렬 R","관측값의 rank-2 재구성"]),
"spectral-fiedler-graph":("Fiedler vector 그래프 좌표",["그래프 분할"]),
}
for item in d["items"]:
    if item["id"] not in labels: continue
    title,state_labels=labels[item["id"]]
    if "frames" not in item:
        item.pop("state_contract",None)
        continue
    old=item["frames"]
    assert len(old["states"])==len(state_labels)
    item["title"]=title
    item["type"]="interactive"
    item["asset"]=item["id"]+".html"
    item["sandbox"]={"iframe_attrs":"allow-scripts",
      "csp":"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
      "max_height_px":640}
    del item["frames"]
P.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n")
