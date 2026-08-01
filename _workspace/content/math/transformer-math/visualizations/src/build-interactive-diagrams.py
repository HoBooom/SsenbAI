#!/usr/bin/env python3
"""Build the direct-layout transformer-math visualizations.

The v2 matplotlib sources are preserved beside this file as
``*.v2-frames.py.bak``.  These v3 assets intentionally use boxes, arrows and
number grids, token strips, tensor tiles, pipelines, and node-edge graphs.
"""
from __future__ import annotations

import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def state(sid, label, label_en, story, panels):
    return {"id": sid, "label": label, "label_en": label_en,
            "story": story, "panels": panels}


def panel(title, value, note="", tone="plain", matrix=None, title_en="",
          row_labels=None, col_labels=None, highlights=None, graph=None,
          tokens=None, intensity=False):
    out = {"title": title, "title_en": title_en or title, "value": value,
           "note": note, "tone": tone}
    if matrix is not None:
        out["matrix"] = matrix
    if row_labels is not None:
        out["row_labels"] = row_labels
    if col_labels is not None:
        out["col_labels"] = col_labels
    if highlights is not None:
        out["highlights"] = highlights
    if graph is not None:
        out["graph"] = graph
    if tokens is not None:
        out["tokens"] = tokens
    if intensity:
        out["intensity"] = True
    return out


def sentence_attention_graph():
    """One Query fans out to all allowed past Keys in the shared sentence."""
    tokens = ["cat", "ate", "fish", "then", "it"]
    weights = ["0.52", "0.12", "0.14", "0.10", "0.12"]
    nodes = [{"id": "Q", "label": "Query\nit", "x": 80, "y": 145,
              "box": True, "query": True}]
    edges = []
    for i, (token, weight) in enumerate(zip(tokens, weights)):
        kid = f"K{i}"
        nodes.append({"id": kid, "label": f"Key\n{token}",
                      "x": 300 + (i % 3) * 135,
                      "y": 70 + (i // 3) * 145, "box": True})
        edges.append({"from": "Q", "to": kid, "weight": weight,
                      "hot": token == "cat"})
    return {"viewbox": [0, 0, 650, 290], "nodes": nodes, "edges": edges}


def projection_fork_graph():
    """One X fans out to three independent projections (never Q -> K -> V)."""
    return {
        "viewbox": [0, 0, 620, 260],
        "nodes": [
            {"id": "X", "label": "X\n(n,d_model)", "x": 70, "y": 130, "box": True, "query": True},
            {"id": "Q", "label": "Q = XW_Q\n(n,d_k)", "x": 400, "y": 45, "box": True},
            {"id": "K", "label": "K = XW_K\n(n,d_k)", "x": 400, "y": 130, "box": True},
            {"id": "V", "label": "V = XW_V\n(n,d_v)", "x": 400, "y": 215, "box": True},
        ],
        "edges": [
            {"from": "X", "to": "Q", "label": "W_Q", "hot": True},
            {"from": "X", "to": "K", "label": "W_K", "hot": True},
            {"from": "X", "to": "V", "label": "W_V", "hot": True},
        ],
    }


def fused_projection_graph():
    return {
        "viewbox": [0, 0, 620, 250],
        "nodes": [
            {"id": "X", "label": "X\n(n,d_model)", "x": 65, "y": 125, "box": True},
            {"id": "F", "label": "X[W_Q W_K W_V]\n(n,d_k+d_k+d_v)", "x": 300, "y": 125, "box": True, "query": True},
            {"id": "S", "label": "chunk(dim=-1)\nQ · K · V", "x": 535, "y": 125, "box": True},
        ],
        "edges": [
            {"from": "X", "to": "F", "label": "한 번의 matmul", "hot": True},
            {"from": "F", "to": "S", "label": "마지막 축 분할", "hot": True},
        ],
    }


def transformer_graph(hot):
    nodes = [
        {"id": "E", "label": "token id\n+ embedding/position\nX:(n,d)", "x": 75, "y": 145, "box": True},
        {"id": "M", "label": "MHA\nQKV → scaled attention\nheads → concat/W_O", "x": 245, "y": 75, "box": True},
        {"id": "A1", "label": "Residual + Norm\nsublayer 1", "x": 420, "y": 75, "box": True},
        {"id": "F", "label": "FFN\nposition-wise", "x": 245, "y": 220, "box": True},
        {"id": "A2", "label": "Residual + Norm\nsublayer 2", "x": 420, "y": 220, "box": True},
        {"id": "N", "label": "block × N\ncontextual X'", "x": 570, "y": 145, "box": True},
    ]
    for node in nodes:
        if node["id"] in hot:
            node["query"] = True
    return {
        "viewbox": [0, 0, 650, 310],
        "groups": [{"x": 155, "y": 22, "w": 355, "h": 270, "label": "Transformer block (반복 범위)"}],
        "nodes": nodes,
        "edges": [
            {"from": "E", "to": "M", "hot": "M" in hot},
            {"from": "M", "to": "A1", "hot": "A1" in hot},
            {"from": "A1", "to": "F", "hot": "F" in hot},
            {"from": "F", "to": "A2", "hot": "A2" in hot},
            {"from": "A2", "to": "N", "hot": "N" in hot},
        ],
    }


CFG = {
    "sentence-attention-overview-states": {
        "title": "한 문장이 문맥 벡터로 바뀌는 첫 attention",
        "purpose": "문장, Query의 비교, Value 가중합을 세 상태로 연결합니다.",
        "default": "sentence",
        "states": [
            state("sentence", "① 문장과 토큰", "sentence and tokens",
                  "표면 문장을 여섯 개의 공용 표시 토큰으로 놓습니다.", [
                      panel("surface sentence", "The cat ate the fish, then it slept.",
                            "displayed tokens below", tokens=["cat", "ate", "fish", "then", "it", "slept"])]),
            state("query", "② Query가 Key 비교", "query compares keys",
                  "it의 Query 한 개가 미래 slept를 제외한 과거·현재 Key 다섯 개를 동시에 비교합니다.", [
                      panel("one Query → five Keys", "Q_it × K_j",
                            "row-softmax weights sum to 1", "primary",
                            graph=sentence_attention_graph())]),
            state("context", "③ Value를 섞어 갱신", "mix values into context",
                  "참고 비율로 다섯 Value를 섞어 it의 새 문맥 벡터를 만듭니다.", [
                      panel("attention weights", "shape (1,5)",
                            "cat · ate · fish · then · it", matrix=[[.52,.12,.14,.10,.12]],
                            row_labels=["it"], col_labels=["cat","ate","fish","then","it"],
                            intensity=True),
                      panel("weights · V", "z_it = [0.634, 0.358]",
                            "new contextual it vector", "primary", matrix=[[.634,.358]],
                            row_labels=["it'"], col_labels=["v0","v1"])])],
        "fixture": {
            "weights": [.52,.12,.14,.10,.12],
            "values": [[1,.2],[.2,.6],[.1,.8],[.4,.1],[.3,.5]],
        },
        "claims": [
            {"id":"weights_sum","js":"VIZMATH.sum(weights)","ref":"sum(weights)","value":1,"in_asset":"sum to 1"},
            {"id":"context0","js":"VIZMATH.matmul([weights],values)[0][0]","ref":"(Matrix([weights])*Matrix(values))[0,0]","value":.634,"in_asset":"0.634"},
            {"id":"context1","js":"VIZMATH.matmul([weights],values)[0][1]","ref":"(Matrix([weights])*Matrix(values))[0,1]","value":.358,"in_asset":"0.358"},
        ],
    },
    "embedding-lookup-states": {
        "title": "embedding 룩업 — 토큰 번호는 테이블 주소",
        "purpose": "공용 여섯 토큰도 각각 id가 가리키는 embedding 행을 읽습니다.",
        "default": "tokens-to-ids",
        "states": [
            state("tokens-to-ids", "① 토큰 → 번호", "tokens to ids",
                  "공용 strip의 각 토큰이 embedding table의 행 주소 하나를 받습니다.", [
                      panel("shared token strip", "shape (6,)", "one id per token",
                            tokens=["cat","ate","fish","then","it","slept"]),
                      panel("numeric lookup check", "2 · 4 · 2", "id는 크기가 아닌 주소", "primary")]),
            state("table-lookup", "② 번호 → 행 룩업", "ids to row lookup",
                  "작은 숫자판에서 id 2와 4가 embedding 표의 2번·4번 행을 선택합니다.", [
                      panel("embedding table → 선택된 행", "shape (5,4) · ids 2·4·2", "파란 row 2·4를 읽고 row 2를 다시 사용", "primary", matrix=[[0.1,0.0,0.2,0.3],[0.2,0.1,0.0,0.2],[0.5,-0.2,0.8,0.1],[0.0,0.3,0.1,-0.1],[-0.1,0.7,0.2,0.4]], row_labels=["row 0","row 1","row 2","row 3","row 4"], col_labels=["d0","d1","d2","d3"], highlights=[[2,0],[2,1],[2,2],[2,3],[4,0],[4,1],[4,2],[4,3]])]),
            state("stacked", "③ 행렬로 쌓기", "stack rows",
                  "숫자판의 세 행을 쌓는 규칙을 공용 여섯 토큰에 적용하면 E의 shape은 (6,4)가 됩니다.", [
                      panel("X", "shape (3, 4)", "pos 0과 pos 2가 같습니다", "primary", matrix=[[0.5,-0.2,0.8,0.1],[-0.1,0.7,0.2,0.4],[0.5,-0.2,0.8,0.1]], row_labels=["pos 0","pos 1","pos 2"], col_labels=["d0","d1","d2","d3"], highlights=[[0,0],[0,1],[0,2],[0,3],[2,0],[2,1],[2,2],[2,3]])])],
        "fixture": {"ids": [2,4,2], "table": [[0.1,0,0.2,0.3],[0.2,0.1,0,0.2],[0.5,-0.2,0.8,0.1],[0,0.3,0.1,-0.1],[-0.1,0.7,0.2,0.4]]},
        "claims": [{"id":"lookup","js":"table[ids[0]][0]","ref":"table[ids[0]][0]","value":0.5,"in_asset":"0.5"}],
    },
    "position-added-input-states": {
        "title": "위치 정보를 더하면 같은 토큰도 다른 입력이 됩니다",
        "purpose": "embedding과 위치 벡터가 같은 shape에서 성분별로 더해짐을 봅니다.",
        "default": "same-embedding",
        "states": [
            state("same-embedding", "같은 토큰, 같은 벡터", "same token, same vector",
                  "pos 0과 pos 2의 token id가 같으므로 embedding도 같습니다.", [
                      panel("pos 0 embedding", "[0.5, -0.2, 0.8, 0.1]", "token id 2", matrix=[[0.5,-0.2,0.8,0.1]]),
                      panel("pos 2 embedding", "[0.5, -0.2, 0.8, 0.1]", "token id 2", matrix=[[0.5,-0.2,0.8,0.1]])]),
            state("pe-added", "위치를 더한 뒤", "after adding position",
                  "embedding은 같아도 PE가 달라 최종 입력 두 행이 달라집니다.", [
                      panel("pos 0", "embedding + PE(0)", "→ [0.5, 0.8, 0.8, 1.1]", "primary", matrix=[[0.5,0.8,0.8,1.1]]),
                      panel("pos 2", "embedding + PE(2)", "→ [1.409, -0.616, 0.82, 1.1]", "primary", matrix=[[1.409,-0.616,0.82,1.1]])])],
        "fixture": {"embedding":[0.5,-0.2,0.8,0.1],"pe0":[0,1,0,1],"pe2":[0.909,-0.416,0.02,1]},
        "claims": [
            {"id":"pos0_second","js":"VIZMATH.add(embedding,pe0)[1]","ref":"embedding[1]+pe0[1]","value":0.8,"in_asset":"0.8"},
            {"id":"pos2_first","js":"VIZMATH.add(embedding,pe2)[0]","ref":"embedding[0]+pe2[0]","value":1.409,"in_asset":"1.409"}],
    },
    "qkv-matmul-grid": {
        "title": "같은 X × 다른 가중치 = 다른 Q·K·V",
        "purpose": "행×열 내적으로 결과 한 칸이 채워지는 구조를 비교합니다.",
        "formula": "<math display=\"block\"><msub><mi>Q</mi><mrow><mn>1</mn><mn>1</mn></mrow></msub><mo>=</mo><mn>1</mn><mo>×</mo><mn>1</mn><mo>+</mo><mn>2</mn><mo>×</mo><mn>1</mn><mo>=</mo><mn>3</mn></math>",
        "default": "query",
        "states": [
            state("query", "① Q 한 칸 검산", "verify one Q cell", "Q[1,1]=3은 X의 첫 행 [1,2]와 W_Q의 첫 열 [1,1]을 내적한 값입니다.", [
                panel("X", "shape (2,2)", "첫 행을 선택", matrix=[[1,2],[0,1]], row_labels=["token 1","token 2"], col_labels=["in1","in2"], highlights=[[0,0],[0,1]]),
                panel("W_Q", "shape (2,2)", "첫 열을 선택", matrix=[[1,0],[1,1]], row_labels=["in1","in2"], col_labels=["q1","q2"], highlights=[[0,0],[1,0]]),
                panel("Q = XW_Q", "shape (2,2)", "1×1 + 2×1 = 3", "primary", [[3,2],[1,1]], row_labels=["token 1","token 2"], col_labels=["q1","q2"], highlights=[[0,0]])]),
            state("key", "② K와 비교", "compare K", "입력 X는 그대로 두고 W_K를 곱하면 K가 됩니다. 결과가 달라진 원인은 가중치입니다.", [
                panel("X", "shape (2,2)", "같은 입력", matrix=[[1,2],[0,1]], row_labels=["token 1","token 2"], col_labels=["in1","in2"]),
                panel("W_K", "shape (2,2)", "열쇠용 가중치", matrix=[[0,1],[1,0]], row_labels=["in1","in2"], col_labels=["k1","k2"]),
                panel("K = XW_K", "shape (2,2)", "[[2,1],[1,0]]", "primary", [[2,1],[1,0]], row_labels=["token 1","token 2"], col_labels=["k1","k2"])]),
            state("value", "③ V와 비교", "compare V", "같은 X에 W_V를 곱하면 실제로 운반할 내용 V가 됩니다.", [
                panel("X", "shape (2,2)", "같은 입력", matrix=[[1,2],[0,1]], row_labels=["token 1","token 2"], col_labels=["in1","in2"]),
                panel("W_V", "shape (2,2)", "내용용 가중치", matrix=[[2,0],[0,1]], row_labels=["in1","in2"], col_labels=["v1","v2"]),
                panel("V = XW_V", "shape (2,2)", "[[2,2],[0,1]]", "primary", [[2,2],[0,1]], row_labels=["token 1","token 2"], col_labels=["v1","v2"])])],
        "fixture":{"x":[[1,2],[0,1]],"wq":[[1,0],[1,1]],"wk":[[0,1],[1,0]],"wv":[[2,0],[0,1]]},
        "claims":[{"id":"q00","js":"VIZMATH.matmul(x,wq)[0][0]","ref":"(Matrix(x)*Matrix(wq))[0,0]","value":3,"in_asset":"3"},{"id":"k00","js":"VIZMATH.matmul(x,wk)[0][0]","ref":"(Matrix(x)*Matrix(wk))[0,0]","value":2,"in_asset":"2"},{"id":"v01","js":"VIZMATH.matmul(x,wv)[0][1]","ref":"(Matrix(x)*Matrix(wv))[0,1]","value":2,"in_asset":"2"}],
    },
    "fused-qkv-states": {
        "title":"세 갈래 투영과 fused QKV는 같은 계산입니다", "purpose":"세 가중치를 마지막 축으로 붙인 한 곱의 포함 관계를 읽습니다.", "default":"separate",
        "states":[
            state("separate","수학: 세 갈래 투영","math: three projections","한 입력 X에서 세 화살표가 동시에 갈라집니다. Q→K→V의 직렬 변환이 아닙니다.",[panel("독립 투영 3개","같은 X, 서로 다른 W","세 결과가 동시에 존재", graph=projection_fork_graph())]),
            state("fused","코드: 한 번에 묶기","code: fused projection","가중치를 마지막 축으로 붙여 한 번 곱하고, 출력의 마지막 축을 Q·K·V로 되나눕니다.",[panel("fused projection","한 matmul → 세 tensor","수학적 결과는 동일", "primary", graph=fused_projection_graph())])],
        "fixture":{"dims":[2,2,2]},"claims":[{"id":"fused_width","js":"VIZMATH.sum(dims)","ref":"sum(dims)","value":6,"in_asset":""}],
    },
    "attention-three-steps-states": {
        "title":"attention 세 단계 — it query의 점수가 문맥 벡터가 됩니다", "purpose":"공용 문장 역할을 2×3 숫자판으로 확대해 세 연산을 검산합니다.", "default":"scores",
        "formula":"<math display=\"block\"><mi>Attention</mi><mo>(</mo><mi>Q</mi><mo>,</mo><mi>K</mi><mo>,</mo><mi>V</mi><mo>)</mo><mo>=</mo><mi>softmax</mi><mo>(</mo><mfrac><mrow><mi>Q</mi><msup><mi>K</mi><mi>T</mi></msup></mrow><msqrt><msub><mi>d</mi><mi>k</mi></msub></msqrt></mfrac><mo>)</mo><mi>V</mi></math>",
        "states":[
            state("scores","① 점수 행렬","score matrix","it·slept 두 Query와 cat·ate·it 세 Key이므로 점수표는 (2,3)입니다.",[panel("Q · Kᵀ / √2","scores shape (2,3)","행=Query token, 열=Key token", "plain",[[0.707,0.707,0],[0,0.707,0.707]], row_labels=["it","slept"], col_labels=["cat","ate","it"], intensity=True)]),
            state("softmax","② 행별 softmax","row softmax","it 행을 포함해 각 Query 행만 따로 softmax하므로 행 합이 1이 됩니다.",[panel("row-wise weights","shape (2,3)","각 Query 행의 합 = 1", "plain",[[0.401,0.401,0.198],[0.198,0.401,0.401]], row_labels=["it","slept"], col_labels=["cat","ate","it"], intensity=True)]),
            state("weighted-sum","③ weights · V","weights times values","(2,3) weight가 V(3,2)를 섞어 두 Query의 문맥 표현 (2,2)를 만듭니다.",[panel("weights · V","context shape (2,2)","행=it/slept, 열=Value feature", "plain",[[6.017,3.983],[3.983,6.017]], row_labels=["it","slept"], col_labels=["v1","v2"], intensity=True)])],
        "fixture":{"q":[[1,0],[0,1]],"k":[[1,0],[1,1],[0,1]],"v":[[10,0],[5,5],[0,10]],"scale":1.4142135623730951},
        "claims":[{"id":"score00","js":"VIZMATH.matmul(q,VIZMATH.transpose(k))[0][0]/scale","ref":"(Matrix(q)*Matrix(k).T)[0,0]/sqrt(2)","value":0.7071067811865475,"in_asset":"0.707"},{"id":"out00","js":"VIZMATH.attention(q,k,v)[0][0]","ref":"15*exp(1/sqrt(2))/(2*exp(1/sqrt(2))+1)","value":6.016681390196789,"tol":1e-9,"in_asset":"6.017"}],
    },
    "causal-mask-states": {
        "title":"공용 문장의 causal mask — 미래 칸은 softmax 전에 막습니다", "purpose":"여섯 토큰의 Query×Key 표에서 mask 순서를 확인합니다.", "default":"scores",
        "states":[
            state("scores","① 마스크 전 점수","scores before mask","마스크 전에는 slept처럼 미래 Key 칸에도 유한한 점수가 있습니다.",[panel("QKᵀ / √d_k","shape (6,6)","행=Query · 열=Key",matrix=[[0,.2,.4,.1,.3,.5],[0,1,.3,.2,.4,.1],[0,.5,1,.4,.2,.3],[0,.3,.6,1,.2,.4],[3,0,0,0,0,.8],[0,.2,.4,.1,.5,1]], row_labels=["cat","ate","fish","then","it","slept"], col_labels=["cat","ate","fish","then","it","slept"], intensity=True)]),
            state("masked","② 미래 칸 -∞","future cells to negative infinity","softmax 직전에 현재 Query보다 오른쪽의 미래 Key 칸만 -∞로 바꿉니다.",[panel("masked scores","shape (6,6)","대각선 위 미래 칸 제외", "plain",[[0,"−∞","−∞","−∞","−∞","−∞"],[0,1,"−∞","−∞","−∞","−∞"],[0,.5,1,"−∞","−∞","−∞"],[0,.3,.6,1,"−∞","−∞"],[3,0,0,0,0,"−∞"],[0,.2,.4,.1,.5,1]], row_labels=["cat","ate","fish","then","it","slept"], col_labels=["cat","ate","fish","then","it","slept"], highlights=[[0,1],[0,2],[0,3],[0,4],[0,5],[1,2],[1,3],[1,4],[1,5],[2,3],[2,4],[2,5],[3,4],[3,5],[4,5]])]),
            state("softmax","③ softmax 후 0","zero after softmax","가려진 미래 칸은 0이 되고 남은 칸만 행 합 1의 참고 비율이 됩니다.",[panel("causal weights","shape (6,6)","it → cat = 0.834", "plain",[[1,0,0,0,0,0],[.269,.731,0,0,0,0],[.186,.307,.506,0,0,0],[.145,.196,.264,.395,0,0],[.834,.042,.042,.042,.042,0],[.109,.133,.162,.120,.179,.296]], row_labels=["cat","ate","fish","then","it","slept"], col_labels=["cat","ate","fish","then","it","slept"], highlights=[[4,0]], intensity=True)])],
        "fixture":{"row":[3,0,0,0,0]},"claims":[{"id":"row_sum","js":"VIZMATH.sum(VIZMATH.softmax(row))","ref":"1","value":1,"in_asset":"행 합 1"}],
    },
    "multi-head-roles-states": {
        "title":"세 head 패턴 — 같은 문장을 다른 투영으로 봅니다", "purpose":"공용 여섯 토큰에서 서로 다른 attention 패턴을 비교합니다.", "default":"head-a",
        "states":[
            state("head-a","head A — 인접 관계","head A: local pattern","첫 head에서는 대각선 주변의 가까운 토큰 비율이 큽니다.",[panel("Query × Key","대각선 주변 강조","행 합 = 1", "primary",[[.70,.20,.03,.03,.02,.02],[.15,.70,.10,.02,.02,.01],[.03,.15,.70,.08,.02,.02],[.02,.03,.15,.70,.08,.02],[.02,.02,.03,.15,.70,.08],[.02,.02,.02,.03,.21,.70]], row_labels=["cat","ate","fish","then","it","slept"], col_labels=["cat","ate","fish","then","it","slept"], highlights=[[0,0],[1,1],[2,2],[3,3],[4,4],[5,5]])]),
            state("head-b","head B — it에서 cat","head B: it to cat","둘째 head에서는 it 행과 cat 열의 교차점 0.83이 가장 큽니다.",[panel("Query × Key","it → cat = 0.83","공용 문장의 장거리 관계", "primary",[[.70,.10,.05,.05,.05,.05],[.10,.60,.10,.05,.10,.05],[.10,.10,.60,.05,.10,.05],[.10,.10,.10,.50,.10,.10],[.83,.04,.03,.03,.06,.01],[.10,.10,.10,.10,.50,.10]], row_labels=["cat","ate","fish","then","it","slept"], col_labels=["cat","ate","fish","then","it","slept"], highlights=[[4,0]])]),
            state("head-c","head C — 동사와 논항","head C: verbs and arguments","셋째 head에서는 ate→fish와 slept→it 교차점이 큽니다.",[panel("Query × Key","동사 행에서 논항 열로","head 역할은 학습 결과마다 달라질 수 있음", "primary",[[.60,.10,.10,.05,.10,.05],[.03,.03,.85,.03,.03,.03],[.10,.10,.60,.05,.10,.05],[.10,.10,.10,.50,.10,.10],[.20,.10,.10,.10,.40,.10],[.04,.04,.04,.04,.76,.08]], row_labels=["cat","ate","fish","then","it","slept"], col_labels=["cat","ate","fish","then","it","slept"], highlights=[[1,2],[5,4]])])],
        "fixture":{"head_c_ate":[.03,.03,.85,.03,.03,.03],"head_c_slept":[.04,.04,.04,.04,.76,.08]},"claims":[{"id":"ate_row_sum","js":"VIZMATH.sum(head_c_ate)","ref":"sum(head_c_ate)","value":1,"in_asset":"0.85"},{"id":"slept_row_sum","js":"VIZMATH.sum(head_c_slept)","ref":"sum(head_c_slept)","value":1,"in_asset":"0.76"}],
    },
    "head-split-concat-states": {
        "title":"projection 뒤 마지막 차원을 head 축으로 접습니다", "purpose":"raw X가 아니라 projected Q·K·V가 reshape 대상임을 고정합니다.", "default":"input",
        "formula":"<math display=\"block\"><mi>Q</mi><mo>=</mo><mi>X</mi><msub><mi>W</mi><mi>Q</mi></msub><mo>→</mo><mi>reshape</mi><mo>(</mo><mi>h</mi><mo>,</mo><msub><mi>d</mi><mi>head</mi></msub><mo>)</mo></math>",
        "states":[
            state("input","① projected Q·K·V","projected Q K V","raw X에 세 학습 행렬을 곱한 뒤의 Q·K·V가 head 분할의 입력입니다.",[
                panel("Q = XW_Q","shape (3,4)","projected, raw X 아님", "primary", [[1,0,1,0],[0,1,0,1],[1,1,0,0]], row_labels=["t1","t2","t3"], col_labels=["q0","q1","q2","q3"]),
                panel("K와 V도 독립 투영","K,V 각각 shape (3,4)","K_t1=[1,0,1,0] · V_t1=[1,2,3,4]")]),
            state("split","② head 축 reshape","reshape projected tensors","각 projected tensor의 마지막 차원 4를 heads=2, d_head=2로 접습니다.",[
                panel("Q head 0","shape (3,2)","q0·q1 tile", matrix=[[1,0],[0,1],[1,1]], row_labels=["t1","t2","t3"], col_labels=["q0","q1"]),
                panel("Q head 1","shape (3,2)","q2·q3 tile", "primary", [[1,0],[0,1],[0,0]], row_labels=["t1","t2","t3"], col_labels=["q2","q3"]),
                panel("K,V도 동일 reshape","(Q,K,V):(2,3,2)","heads, seq, d_head")]),
            state("attend","③ head별 scaled attention","attention per head","각 head 안에서만 Q_hK_h^T와 softmax, weights·V_h를 계산합니다.",[
                panel("head 0 weights와 두 head 출력","weights:(3,3) · outputs:(2,3,2)","head0 row1=[0.401,0.198,0.401] · t1 outputs=[0.797,1.401] / [3,3.007]", "primary", [[.401,.198,.401],[.198,.401,.401],[.248,.248,.503]], row_labels=["t1","t2","t3"], col_labels=["t1","t2","t3"])]),
            state("concat","④ concat → W_O","concatenate then output projection","두 head의 실제 출력 tile을 마지막 차원으로 붙여 (3,4)로 복원하고, 학습 행렬 W_O가 head 정보를 다시 섞습니다.",[
                panel("Concat(head 0, head 1) → W_O","Concat shape (3,4)","head 축을 feature 축으로 복원한 뒤 W_O를 곱해 residual 입력 (3,4)로 전달", "primary", [[.797,1.401,3,3.007],[1,1.198,3.255,2.752],[.745,1.248,3,2.667]], row_labels=["t1","t2","t3"], col_labels=["o0","o1","o2","o3"])])],
        "fixture":{"seq":3,"d_model":4,"heads":2,"head0_row":[.401,.198,.401]},"claims":[{"id":"d_head","js":"d_model/heads","ref":"Rational(d_model,heads)","value":2,"in_asset":"d_head=2"},{"id":"head0_sum","js":"VIZMATH.sum(head0_row)","ref":"sum(head0_row)","value":1,"in_asset":"0.401"}],
    },
    "head-loop-vs-parallel-states": {
        "title":"수학의 head 나열과 코드의 head 축은 같은 계산입니다", "purpose":"직렬 실행이 아니라 표기와 tensor 배치의 차이를 읽습니다.", "default":"math-loop",
        "states":[
            state("math-loop","수학: 하나씩 나열","math notation","수식은 head_r를 따로 정의해 개념을 분리합니다.",[panel("head₁ · head₂ · … · head_h","Concat(·) then W^O","개념별 표기")]),
            state("parallel","코드: 병렬 텐서","parallel tensor","코드는 head 축을 둔 batched matmul 한 번으로 같은 계산을 실행합니다.",[panel("Q,K,V","(batch, heads, seq, d_head)","head 축 포함", "primary"),panel("batched matmul","all heads together","Python loop가 필요하지 않음")])],
        "fixture":{"heads":8,"d_head":64},"claims":[{"id":"model_width","js":"heads*d_head","ref":"heads*d_head","value":512,"in_asset":""}],
    },
    "residual-path-states": {
        "title":"residual은 identity 항을 더하지만 전체 gradient를 보장하지는 않습니다", "purpose":"순전파 더하기와 Jacobian의 identity 항을 구분합니다.", "default":"plain",
        "formula":"<math display=\"block\"><mi>y</mi><mo>=</mo><mi>x</mi><mo>+</mo><mi>F</mi><mo>(</mo><mi>x</mi><mo>)</mo><mspace width=\"1em\"/><mfrac><mrow><mi>∂</mi><mi>y</mi></mrow><mrow><mi>∂</mi><mi>x</mi></mrow></mfrac><mo>=</mo><mi>I</mi><mo>+</mo><msub><mi>J</mi><mi>F</mi></msub></math>",
        "states":[
            state("plain","① residual 없음","without residual","출력은 Sublayer가 만든 변화량뿐입니다.",[panel("Sublayer(x)","[0.3, -0.2]","입력 x가 직접 더해지지 않음")]),
            state("residual","② residual 구조","residual path","x와 변화량을 성분별로 더해 y=[2.3,0.8]을 만듭니다.",[panel("x","[2, 1]","identity branch"),panel("Sublayer(x)","[0.3, -0.2]","learned change"),panel("합","[2.3, 0.8]","y=x+F(x)","primary")]),
            state("gradient","③ 역전파 지름길","gradient shortcut","Jacobian에 I가 포함되어 직접 경로를 돕지만 I+J_F의 상쇄·증폭 가능성은 남습니다.",[panel("전체 Jacobian","I + J_F","identity 항 존재", "primary"),panel("보장 범위","도움을 줌 ≠ 항상 보존","다른 층·norm도 영향")])],
        "fixture":{"x":[2,1],"f":[.3,-.2]},"claims":[{"id":"y0","js":"VIZMATH.add(x,f)[0]","ref":"x[0]+f[0]","value":2.3,"in_asset":"2.3"},{"id":"y1","js":"VIZMATH.add(x,f)[1]","ref":"x[1]+f[1]","value":0.8,"in_asset":"0.8"}],
    },
    "layer-norm-steps-states": {
        "title":"layer norm — affine 전 표준화와 affine 후 출력을 구분합니다", "purpose":"한 토큰 내부 축과 γ·β 적용 전후를 구분합니다.", "default":"raw",
        "formula":"<math display=\"block\"><mover><mi>x</mi><mo>^</mo></mover><mo>=</mo><mfrac><mrow><mi>x</mi><mo>−</mo><mi>μ</mi></mrow><msqrt><mrow><msup><mi>σ</mi><mn>2</mn></msup><mo>+</mo><mi>ε</mi></mrow></msqrt></mfrac><mo>,</mo><mspace width=\".7em\"/><mi>LayerNorm</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><mi>γ</mi><mover><mi>x</mi><mo>^</mo></mover><mo>+</mo><mi>β</mi></math>",
        "states":[
            state("raw","① 원래 벡터","raw vector","한 토큰의 세 feature 값과 평균 4를 봅니다.",[panel("x","[2, 4, 6]","mean = 4",matrix=[[2,4,6]])]),
            state("centered","② 평균 빼기","subtract mean","각 성분에서 평균 4를 빼면 [-2,0,2]가 됩니다.",[panel("x − μ","[-2, 0, 2]","mean = 0","primary",[[-2,0,2]])]),
            state("normalized","③ 표준편차로 나누기","divide by standard deviation","x̂는 affine 전 표준화 결과입니다. 실제 LayerNorm 출력은 이어서 γx̂+β를 적용합니다.",[panel("x̂","[-1.225, 0, 1.225]","affine 전: mean≈0, var≈1","primary",[[-1.225,0,1.225]]),panel("LayerNorm(x)","γx̂ + β","affine 후 평균·분산은 달라질 수 있음")])],
        "fixture":{"x":[2,4,6]},"claims":[{"id":"mean","js":"VIZMATH.mean(x)","ref":"Rational(sum(x),len(x))","value":4,"in_asset":"mean = 4"},{"id":"variance","js":"VIZMATH.variance(x)","ref":"sum([(v-Rational(sum(x),len(x)))**2 for v in x])/len(x)","value":2.6666666666666665,"tol":1e-9}],
    },
    "transformer-block-pipeline-states": {
        "title":"embedding은 한 번, 블록 안에는 MHA와 FFN 두 sublayer가 있습니다", "purpose":"multi-head 포함 관계와 반복 범위를 실제 블록 구조로 읽습니다.", "default":"embed",
        "states":[
            state("embed","① embedding은 반복 밖","embedding outside repeated blocks","token id를 embedding row로 바꾸고 위치를 더해 X:(n,d)를 한 번 준비합니다.",[panel("전체 구조","현재: block 입력 준비","embedding은 ×N 안에서 반복하지 않음", graph=transformer_graph({"E"}))]),
            state("qkv","② MHA 안의 QKV와 scaled attention","QKV and scaled attention inside MHA","MHA 상자 안에서 QKV 투영, head별 scaled attention, concat/W_O가 한 묶음으로 실행됩니다.",[panel("전체 구조","현재: MHA 내부","single attention 뒤에 MHA를 또 하지 않음", graph=transformer_graph({"M"}))]),
            state("attention","③ 첫 residual/norm 경계","first residual norm boundary","MHA 출력과 sublayer 입력을 더하고 정규화합니다. pre-LN은 norm의 위치만 달라집니다.",[panel("전체 구조","현재: sublayer 1 경계","MHA 뒤 Add/Norm", graph=transformer_graph({"M","A1"}))]),
            state("stack","④ FFN과 두 번째 경계 → block ×N","FFN second boundary and block repeat","FFN은 별도 sublayer이고 두 번째 residual/norm 뒤의 문맥 표현이 다음 block으로 넘어갑니다.",[panel("전체 구조","현재: 완성된 한 block","MHA와 FFN 두 sublayer를 ×N 반복", "primary", graph=transformer_graph({"F","A2","N"}))])],
        "fixture":{"sublayers":2,"embed_repeats":1},"claims":[{"id":"sublayers","js":"sublayers","ref":"sublayers","value":2,"in_asset":"sublayer 2"}],
    },
    "llm-causal-attention-states": {
        "title":"LLM 출력 경로 — 문맥 행을 다음 토큰 확률로", "purpose":"공용 문장이 block을 지나 vocabulary logits와 softmax에 도달합니다.", "default":"tokens",
        "formula":"<math display=\"block\"><mi>logits</mi><mo>=</mo><msub><mi>h</mi><mi>it</mi></msub><msub><mi>W</mi><mi>U</mi></msub><mo>+</mo><mi>b</mi><mo>,</mo><mspace width=\".8em\"/><mi>p</mi><mo>=</mo><mi>softmax</mi><mo>(</mo><mi>logits</mi><mo>)</mo></math>",
        "states":[
            state("tokens","① 문장과 prefix","sentence and prefix","전체 문장에서 앞의 다섯 토큰을 prefix로 사용하고 slept를 다음 토큰 목표로 둡니다.",[panel("The cat ate the fish, then it slept.","prefix shape (5,d)","target: slept", tokens=["cat","ate","fish","then","it","slept"])]),
            state("blocks","② block을 지난 문맥 행","context rows after blocks","Transformer block을 반복한 뒤 각 위치에는 문맥이 섞인 행 h가 남습니다.",[panel("contextual matrix H","shape (5,d_model)","last prefix row = h_it", "primary", tokens=["h_cat","h_ate","h_fish","h_then","h_it"])]),
            state("logits","③ unembedding logits","unembedding logits","마지막 문맥 행 h_it에 W_U를 곱해 vocabulary 후보 점수를 만듭니다.",[panel("h_it × W_U + b","shape (1, |V|)","four candidate columns shown", "plain",[[2.4,1.2,.4,.1]], row_labels=["logit"], col_labels=["slept","ran","ate","fish"], intensity=True)]),
            state("probabilities","④ softmax와 다음 토큰","softmax and next token","logits를 softmax 확률로 바꾸면 가장 큰 후보 slept가 다음 토큰으로 선택됩니다.",[panel("next-token probabilities","sum = 1.000","slept is largest", "plain",[[.651,.196,.088,.065]], row_labels=["p"], col_labels=["slept","ran","ate","fish"], intensity=True),panel("selected token","slept","append to the prefix", "primary", tokens=["cat","ate","fish","then","it","slept"])])],
        "fixture":{"logits":[2.4,1.2,.4,.1],"shown_probs":[.651,.196,.088,.065]},"claims":[{"id":"softmax_sum","js":"VIZMATH.sum(VIZMATH.softmax(logits))","ref":"1","value":1,"tol":1e-9,"in_asset":"sum = 1.000"},{"id":"shown_sum","js":"VIZMATH.sum(shown_probs)","ref":"sum(shown_probs)","value":1,"in_asset":"1.000"}],
    },
    "vit-patch-states": {
        "title":"ViT — 이미지를 패치 토큰 시퀀스로 바꿉니다", "purpose":"패치화·토큰화·위치·attention을 순서대로 분리합니다.", "default":"patches",
        "states":[
            state("patches","① patch grid","split into patches","4×4 격자로 자르면 16개 패치가 됩니다.",[panel("image → patch grid","4 × 4 patches","patch 0…15",matrix=[[0,1,2,3],[4,5,6,7],[8,9,10,11],[12,13,14,15]])]),
            state("tokens","② grid → sequence","flatten to token sequence","각 패치를 embedding하여 길이 16의 token sequence로 펼칩니다.",[panel("patch token strip","shape (16,d)","공간 격자를 sequence 축으로 이동", "primary", tokens=["p0","p1","p2","p3","p4","…","p14","p15"])]),
            state("position","③ 위치 더하기","add position","sequence로 펼친 뒤에도 원래 patch 위치를 알 수 있도록 위치 정보를 더합니다.",[panel("content + position","shape (16,d)","다음: patch Query×Key", "primary", tokens=["p0+pos0","p1+pos1","…","p15+pos15"])]),
            state("attention","④ 패치 attention","patch attention","query patch 15가 4×4 공간의 patch 0·1·4·5를 각 0.16로 참고합니다.",[panel("query patch 15가 보는 공간","4×4 attention row","파란 칸: patch 0·1·4·5", "primary",[[.16,.16,.01,.01],[.16,.16,.01,.01],[.01,.01,.01,.04],[.01,.01,.04,.20]], row_labels=["r0","r1","r2","r3"], col_labels=["c0","c1","c2","c3"], highlights=[[0,0],[0,1],[1,0],[1,1]])])],
        "fixture":{"weights":[.16,.16,.01,.01,.16,.16,.01,.01,.01,.01,.01,.04,.01,.01,.04,.20]},"claims":[{"id":"patch_count","js":"4*4","ref":"4*4","value":16,"in_asset":"16"}],
    },
    "recsys-sequence-states": {
        "title":"순차 추천 — 행동 기록을 item token으로 읽습니다", "purpose":"다음 item query가 과거 item Value를 가중하는 구조를 봅니다.", "default":"history",
        "states":[
            state("history","① item timeline","watch history timeline","행동을 왼쪽에서 오른쪽 시간 순서로 놓고 마지막 next?를 예측합니다.",[panel("watch history","5 items → next query","time order", tokens=["drama","sf-1","comedy","sf-2","sf-3","next?"])]),
            state("as-tokens","② item → vector token","items as vector tokens","각 item id를 embedding row로 바꾸고 행동 순서를 위치로 둡니다.",[panel("item token strip","shape (6,d)","5 history + 1 next query", "primary", tokens=["E(drama)","E(sf-1)","E(comedy)","E(sf-2)","E(sf-3)","Q(next)"])]),
            state("attention","③ 다음 아이템 예측","next item prediction","next query가 어떤 과거 item Value를 얼마만큼 섞는지 이름과 weight를 같은 열에서 읽습니다.",[panel("next query → history keys","weight 합 = 1","sf-2=0.30 · sf-3=0.42", "primary",[[.04,.18,.06,.30,.42]], row_labels=["next?"], col_labels=["drama","sf-1","comedy","sf-2","sf-3"], highlights=[[0,3],[0,4]])])],
        "fixture":{"weights":[.04,.18,.06,.30,.42]},"claims":[{"id":"sum","js":"VIZMATH.sum(weights)","ref":"sum(weights)","value":1,"in_asset":"weight 합 = 1"}],
    },
    "graph-neighbor-attention-states": {
        "title":"그래프 attention — 엣지가 볼 수 있는 이웃을 정합니다", "purpose":"문장 순서 대신 그래프 엣지가 query 노드의 가시 범위를 만든다는 차이를 읽습니다.", "default":"topology",
        "states":[
            state("topology","① 이웃 범위","graph neighbors","query 노드 E는 엣지로 연결된 A·C·D만 볼 수 있고 B는 직접 참고할 수 없습니다.",[panel("node-edge graph","E의 이웃 = A, C, D","B는 비이웃", "primary", graph={"nodes":[{"id":"A","x":90,"y":70},{"id":"B","x":260,"y":45},{"id":"C","x":420,"y":80},{"id":"D","x":150,"y":210},{"id":"E","x":340,"y":205,"query":True}],"edges":[{"from":"E","to":"A"},{"from":"E","to":"C"},{"from":"E","to":"D"},{"from":"A","to":"B","faint":True},{"from":"B","to":"C","faint":True}]})]),
            state("weights","② 이웃별 weight","neighbor weights","E가 연결된 A·C·D의 Value를 0.25·0.50·0.25 비율로 섞습니다. 비이웃 B의 weight는 0입니다.",[panel("E query의 attention","A 0.25 · C 0.50 · D 0.25","이웃 weight 합 = 1", "primary", graph={"nodes":[{"id":"A","x":90,"y":70},{"id":"B","x":260,"y":45},{"id":"C","x":420,"y":80},{"id":"D","x":150,"y":210},{"id":"E","x":340,"y":205,"query":True}],"edges":[{"from":"E","to":"A","weight":"0.25","hot":True},{"from":"E","to":"C","weight":"0.50","hot":True},{"from":"E","to":"D","weight":"0.25","hot":True},{"from":"A","to":"B","faint":True},{"from":"B","to":"C","faint":True}]})]),
            state("aggregate","③ 이웃 Value 집계","aggregate neighbor values","E의 새 표현은 연결된 이웃 Value의 가중합입니다. 그래프 attention의 mask는 엣지 구조에서 옵니다.",[panel("weighted neighbor sum","0.25 V_A + 0.50 V_C + 0.25 V_D","B는 합에 들어가지 않음", "primary", graph={"nodes":[{"id":"A","x":90,"y":70},{"id":"B","x":260,"y":45},{"id":"C","x":420,"y":80},{"id":"D","x":150,"y":210},{"id":"E","x":340,"y":205,"query":True}],"edges":[{"from":"E","to":"A","weight":"0.25","hot":True},{"from":"E","to":"C","weight":"0.50","hot":True},{"from":"E","to":"D","weight":"0.25","hot":True}]})])],
        "fixture":{"weights":[.25,.50,.25]},"claims":[{"id":"neighbor_sum","js":"VIZMATH.sum(weights)","ref":"sum(weights)","value":1,"in_asset":"합 = 1"}],
    },
}


# Every scene declares its place in the chapter-wide calculation chain.  A
# changed toy fixture is named explicitly instead of pretending that unrelated
# matrices are one continuous numeric run.
IO = {
    "sentence-attention-overview-states": ("6 displayed tokens", "context z_it:(2,)", "embedding과 QKV를 해부", "shared sentence"),
    "embedding-lookup-states": ("6 token ids", "embedding rows E:(6,4)", "+ position → X:(6,4)", "numeric lookup check"),
    "position-added-input-states": ("E row + PE row", "X row:(1,4)", "stack rows → X:(6,4)", "position addition check"),
    "qkv-matmul-grid": ("toy X:(2,2), W:(2,2)", "Q,K,V:(2,2)", "QKᵀ score", "손계산을 위한 별도 2×2 fixture"),
    "fused-qkv-states": ("X:(n,d_model)", "Q/K/V projections", "head별 score", "shape contract"),
    "attention-three-steps-states": ("Q:(2,2), K/V:(3,2)", "context:(2,2)", "head별 attention", "직사각 shape용 별도 fixture"),
    "causal-mask-states": ("score:(6,6)", "causal weights:(6,6)", "weights·V", "shared sentence"),
    "multi-head-roles-states": ("6-token projected Q/K", "head weights:(6,6)", "head output tiles", "설명용 6-token fixture"),
    "head-split-concat-states": ("projected Q/K/V:(3,4)", "Concat:(3,4) → W_O", "residual input:(3,4)", "tensor-shape fixture"),
    "head-loop-vs-parallel-states": ("Q/K/V:(b,h,n,d_head)", "head outputs", "Concat/W_O", "shape contract"),
    "residual-path-states": ("x, F(x):(2,)", "y=x+F(x):(2,)", "LayerNorm", "residual numeric fixture"),
    "layer-norm-steps-states": ("token x:(3,)", "LN(x):(3,)", "next sublayer/block", "[2,4,6] fixture"),
    "transformer-block-pipeline-states": ("token ids", "contextual X':(n,d)", "next block / task head", "architecture contract"),
    "llm-causal-attention-states": ("5-token prefix", "next-token p:(1,|V|)", "append selected token", "shared sentence output path"),
    "vit-patch-states": ("4×4 patch grid", "patch context:(16,d)", "ViT block output", "ViT explanation fixture"),
    "recsys-sequence-states": ("5 item history", "next-query context:(d,)", "item scoring", "recsys explanation fixture"),
    "graph-neighbor-attention-states": ("node E + edge mask", "neighbor context:(d,)", "node update", "graph explanation fixture"),
}
assert set(IO) == set(CFG), (set(IO) ^ set(CFG))
for _viz_id, _cfg in CFG.items():
    _cfg["io"] = dict(zip(("input", "output", "next", "fixture"), IO[_viz_id]))


TOKENS = """:root{--viz-ink:#37352f;--viz-ink-70:rgba(55,53,47,.70);--viz-muted:#787774;--viz-hairline:#E9E9E7;--viz-faint:#D3D1CB;--viz-paper:#ffffff;--viz-cream:#F7F6F3;--viz-accent:#EB5757;--viz-accent-soft:rgba(235,87,87,.12);--viz-primary:#2a6fdb;--viz-primary-deep:#1c4fa0;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;--viz-orange-soft:#f8e8d4;--viz-font:Inter,Pretendard,system-ui,sans-serif}*{box-sizing:border-box}body{margin:0;padding:14px;background:var(--viz-paper);color:var(--viz-ink);font-family:var(--viz-font)}h1{font-size:18px;line-height:1.3;margin:0 0 5px}.purpose{font-size:13px;color:var(--viz-muted);margin:0 0 10px}.steps{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:10px}.steps button{border:1px solid var(--viz-faint);border-radius:3px;background:var(--viz-paper);color:var(--viz-ink);padding:7px 10px;font:700 12px var(--viz-font);cursor:pointer}.steps button[aria-pressed=true]{background:var(--viz-ink);color:var(--viz-paper);border-color:var(--viz-ink)}.stage{min-height:0;border:1px solid var(--viz-hairline);border-radius:4px;background:var(--viz-cream);padding:14px;display:flex;flex-direction:column;justify-content:center}.formula{text-align:center;margin:0 0 12px;font-size:16px}.story{font-size:14px;font-weight:750;line-height:1.45;margin:0 0 14px}.panels{display:grid;grid-template-columns:repeat(auto-fit,minmax(132px,1fr));gap:10px;align-items:stretch}.panel{min-width:0;border:1px solid var(--viz-faint);border-radius:3px;background:var(--viz-paper);padding:11px;text-align:center;position:relative}.panel.primary{border:2px solid var(--viz-primary);background:var(--viz-primary-soft)}.panel:not(:last-child):after{content:'→';position:absolute;right:-10px;top:50%;z-index:2;color:var(--viz-muted);font-weight:900}.pt{font-size:12px;color:var(--viz-muted);font-weight:750;min-height:30px}.pv{font-size:16px;font-weight:900;line-height:1.35;margin:6px 0;font-variant-numeric:tabular-nums;word-break:break-word}.pn{font-size:12px;color:var(--viz-muted);line-height:1.35}.matrix{display:grid;gap:3px;justify-content:center;margin:8px auto 2px;max-width:100%;overflow-x:auto}.cell{min-width:31px;height:29px;padding:0 3px;border:1px solid var(--viz-hairline);background:var(--viz-paper);display:flex;align-items:center;justify-content:center;font:700 11px ui-monospace,monospace;font-variant-numeric:tabular-nums}.cell.hot{background:var(--viz-primary);border-color:var(--viz-primary-deep);color:var(--viz-paper)}.axis-label{min-width:31px;height:29px;padding:0 3px;display:flex;align-items:center;justify-content:center;color:var(--viz-muted);font:750 10px var(--viz-font)}.graph{display:block;width:100%;height:auto;max-height:270px;margin:6px auto}.graph-edge{stroke:var(--viz-faint);stroke-width:3}.graph-edge.hot{stroke:var(--viz-primary);stroke-width:6}.graph-edge.faint{stroke:var(--viz-hairline);stroke-dasharray:7 6}.graph-weight{font:800 12px var(--viz-font);fill:var(--viz-primary-deep);paint-order:stroke;stroke:var(--viz-paper);stroke-width:4px}.graph-node circle{fill:var(--viz-paper);stroke:var(--viz-ink);stroke-width:3}.graph-node.query circle{fill:var(--viz-primary);stroke:var(--viz-primary-deep)}.graph-node text{font:900 15px var(--viz-font);fill:var(--viz-ink);text-anchor:middle;dominant-baseline:central}.graph-node.query text{fill:var(--viz-paper)}.note{font-size:12px;color:var(--viz-muted);line-height:1.45;margin:10px 2px 0}@media(max-width:430px){body{padding:10px}.stage{min-height:0;padding:10px}.formula{font-size:13px}.panels{grid-template-columns:repeat(2,minmax(0,1fr))}.panels.single-panel,.panels.wide-panels{grid-template-columns:1fr}.panel{padding:8px}.panel:not(:last-child):after{display:none}.cell,.axis-label{min-width:22px;height:25px;font-size:10px}.graph{max-height:220px}}@media(prefers-reduced-motion:reduce){*{transition:none!important}}"""


TOKENS += """
.io{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin:0 0 10px}.io div{border-top:2px solid var(--viz-hairline);padding:6px 7px;background:var(--viz-cream);min-width:0}.io b{display:block;font-size:10px;color:var(--viz-muted);margin-bottom:2px}.io span{display:block;font-size:11px;font-weight:750;line-height:1.3;overflow-wrap:anywhere}
.stage{min-height:0;justify-content:flex-start}.panel:not(:last-child):after{display:none}.matrix{width:100%;overflow:visible}.cell,.axis-label{min-width:0;font-size:10px;line-height:1.05;overflow-wrap:anywhere}body.viz-head-split-concat-states .cell{white-space:nowrap;overflow-wrap:normal;word-break:normal}
.cell.heat-1{background:rgba(42,111,219,.08)}.cell.heat-2{background:rgba(42,111,219,.20)}.cell.heat-3{background:rgba(42,111,219,.36)}.cell.heat-4{background:rgba(42,111,219,.56);color:var(--viz-ink)}.cell.heat-5{background:rgba(42,111,219,.82);border-color:var(--viz-primary-deep);color:var(--viz-paper)}
.token-strip{display:flex;align-items:center;justify-content:center;gap:5px;flex-wrap:wrap;margin:12px auto 4px}.token{border:1px solid var(--viz-faint);border-radius:3px;background:var(--viz-paper);padding:7px 8px;font:800 11px var(--viz-font)}.token-arrow{color:var(--viz-muted);font:800 11px var(--viz-font);flex:0 0 auto}
.graph-group{fill:none;stroke:var(--viz-muted);stroke-width:1.5;stroke-dasharray:6 5}.graph-group-label{font:750 11px var(--viz-font);fill:var(--viz-muted)}.graph-node rect{fill:var(--viz-paper);stroke:var(--viz-ink);stroke-width:2}.graph-node.query rect{fill:var(--viz-primary-soft);stroke:var(--viz-primary)}.graph-node text{font-size:12px}.graph-node.query text{fill:var(--viz-ink)}.graph-edge-label{font:750 10px var(--viz-font);fill:var(--viz-muted);paint-order:stroke;stroke:var(--viz-paper);stroke-width:4px}
@media(max-width:430px){.stage{min-height:0}.io{grid-template-columns:repeat(3,minmax(0,1fr))}.panels{grid-template-columns:repeat(2,minmax(0,1fr))}.panels.single-panel{grid-template-columns:1fr}.panels.wide-panels:not(.single-panel){grid-template-columns:repeat(2,minmax(0,1fr))}.panels.panels-3:not(.wide-panels){grid-template-columns:repeat(3,minmax(0,1fr))}.cell,.axis-label{font-size:10px;height:auto;min-height:25px;padding-top:3px;padding-bottom:3px}.token{font-size:10px;padding:6px}.token-arrow{font-size:10px}.graph{max-height:none}}
"""


MATH_JS = """var VIZMATH={sum:function(a){return a.reduce(function(s,v){return s+v},0)},add:function(a,b){return a.map(function(v,i){return v+b[i]})},mean:function(a){return VIZMATH.sum(a)/a.length},variance:function(a){var m=VIZMATH.mean(a);return VIZMATH.sum(a.map(function(v){return (v-m)*(v-m)}))/a.length},transpose:function(a){return a[0].map(function(_,j){return a.map(function(r){return r[j]})})},matmul:function(a,b){var bt=VIZMATH.transpose(b);return a.map(function(r){return bt.map(function(c){return r.reduce(function(s,v,i){return s+v*c[i]},0)})})},softmax:function(a){var m=Math.max.apply(null,a),e=a.map(function(v){return Math.exp(v-m)}),z=VIZMATH.sum(e);return e.map(function(v){return v/z})},attention:function(q,k,v){var s=VIZMATH.matmul(q,VIZMATH.transpose(k)).map(function(r){return r.map(function(x){return x/Math.sqrt(q[0].length)})}),w=s.map(VIZMATH.softmax);return VIZMATH.matmul(w,v)}};if(typeof module!==\"undefined\")module.exports=VIZMATH;"""


APP_JS = r"""(function(){
var cfg=JSON.parse(document.getElementById('viz-config').textContent), stage=document.getElementById('stage'), current=cfg.default;
function el(tag,cls,text){var n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n}
function svgEl(tag,attrs){var n=document.createElementNS('http://www.w3.org/2000/svg',tag);Object.keys(attrs||{}).forEach(function(k){n.setAttribute(k,attrs[k])});return n}
function drawMatrix(c,p){
  var g=el('div','matrix'), hasR=!!p.row_labels, hasC=!!p.col_labels, cols=p.matrix[0].length+(hasR?1:0);
  g.style.gridTemplateColumns='repeat('+cols+',minmax(0,1fr))';g.style.maxWidth=(cols*46)+'px';
  var hot={};(p.highlights||[]).forEach(function(rc){hot[rc[0]+','+rc[1]]=true});
  var nums=[];if(p.intensity)p.matrix.forEach(function(row){row.forEach(function(v){if(typeof v==='number')nums.push(v)})});
  var lo=nums.length?Math.min.apply(null,nums):0,hi=nums.length?Math.max.apply(null,nums):0;
  if(hasC){if(hasR)g.appendChild(el('span','axis-label',''));p.col_labels.forEach(function(v){g.appendChild(el('span','axis-label',v))})}
  p.matrix.forEach(function(row,r){if(hasR)g.appendChild(el('span','axis-label',p.row_labels[r]));row.forEach(function(v,col){var heat='';if(p.intensity&&typeof v==='number'){var level=hi===lo?3:Math.round((v-lo)/(hi-lo)*4)+1;heat=' heat-'+level}g.appendChild(el('span','cell'+heat+(hot[r+','+col]?' hot':''),String(v)))})});
  c.appendChild(g);
}
function drawTokens(c,tokens){var s=el('div','token-strip');tokens.forEach(function(v,i){s.appendChild(el('span','token',v));if(i<tokens.length-1)s.appendChild(el('span','token-arrow','→'))});c.appendChild(s)}
function labelText(svg,x,y,label,cls){var t=svgEl('text',{x:x,y:y,class:cls||''});String(label).split('\n').forEach(function(line,i){var sp=svgEl('tspan',{x:x,dy:i?15:0});sp.textContent=line;t.appendChild(sp)});svg.appendChild(t)}
function drawGraph(c,data){
  var vb=data.viewbox||[0,0,520,270],svg=svgEl('svg',{class:'graph',viewBox:vb.join(' '),role:'img','aria-label':'계산 관계와 shape를 보여 주는 구조도'}),by={};
  var defs=svgEl('defs'),marker=svgEl('marker',{id:'arrow',viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:6,markerHeight:6,orient:'auto-start-reverse'}),path=svgEl('path',{d:'M 0 0 L 10 5 L 0 10 z',fill:'var(--viz-muted)'});marker.appendChild(path);defs.appendChild(marker);svg.appendChild(defs);
  (data.groups||[]).forEach(function(g){svg.appendChild(svgEl('rect',{x:g.x,y:g.y,width:g.w,height:g.h,rx:3,class:'graph-group'}));labelText(svg,g.x+8,g.y+16,g.label,'graph-group-label')});
  data.nodes.forEach(function(n){by[n.id]=n});
  data.edges.forEach(function(e){var a=by[e.from],b=by[e.to],line=svgEl('line',{x1:a.x,y1:a.y,x2:b.x,y2:b.y,class:'graph-edge'+(e.hot?' hot':'')+(e.faint?' faint':''),'marker-end':'url(#arrow)'});svg.appendChild(line);var txt=e.weight||e.label;if(txt)labelText(svg,(a.x+b.x)/2,(a.y+b.y)/2-8,txt,e.weight?'graph-weight':'graph-edge-label')});
  data.nodes.forEach(function(n){var g=svgEl('g',{class:'graph-node'+(n.query?' query':'')});if(n.box){g.appendChild(svgEl('rect',{x:n.x-66,y:n.y-31,width:132,height:62,rx:3}))}else{g.appendChild(svgEl('circle',{cx:n.x,cy:n.y,r:25}))}var t=svgEl('text',{x:n.x,y:n.box?n.y-8:n.y});String(n.label||n.id).split('\n').forEach(function(line,i){var sp=svgEl('tspan',{x:n.x,dy:i?15:0});sp.textContent=line;t.appendChild(sp)});g.appendChild(t);svg.appendChild(g)});c.appendChild(svg);
}
function render(id){var st=cfg.states.find(function(x){return x.id===id});stage.innerHTML='';stage.setAttribute('aria-label',st.story);if(cfg.formula){var fm=el('div','formula');fm.innerHTML=cfg.formula;stage.appendChild(fm)}stage.appendChild(el('p','story',st.story));var ps=el('div','panels panels-'+st.panels.length);if(st.panels.length===1)ps.classList.add('single-panel');if(st.panels.some(function(p){return p.matrix&&p.matrix[0].length+(p.row_labels?1:0)>=4}))ps.classList.add('wide-panels');st.panels.forEach(function(p){var c=el('section','panel '+(p.tone||'plain'));var t=el('div','pt',p.title);t.dataset.en=p.title_en;c.appendChild(t);c.appendChild(el('div','pv',p.value));if(p.tokens)drawTokens(c,p.tokens);if(p.matrix)drawMatrix(c,p);if(p.graph)drawGraph(c,p.graph);c.appendChild(el('div','pn',p.note));ps.appendChild(c)});stage.appendChild(ps)}
function lockHeight(){stage.style.minHeight='0px';var max=0;cfg.states.forEach(function(s){render(s.id);max=Math.max(max,stage.getBoundingClientRect().height)});stage.style.minHeight=Math.ceil(max)+'px';render(current)}
var bs=document.querySelectorAll('.steps button');bs.forEach(function(b){b.addEventListener('click',function(){current=b.dataset.s;bs.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});render(current)})});lockHeight();var timer;window.addEventListener('resize',function(){clearTimeout(timer);timer=setTimeout(lockHeight,80)});
})();"""


def build_one(viz_id: str, cfg: dict) -> None:
    buttons = "".join(
        f'<button type="button" data-s="{html.escape(s["id"])}" '
        f'aria-pressed="{str(s["id"] == cfg["default"]).lower()}" '
        f'data-en="{html.escape(s["label_en"])}">{html.escape(s["label"])}</button>'
        for s in cfg["states"])
    decl = {"kind": "numeric", "fixture": cfg["fixture"], "claims": cfg["claims"]}
    io = cfg["io"]
    io_html = "".join(
        f'<div><b>{label}</b><span>{html.escape(io[key])}</span></div>'
        for key, label in (("input", "입력"), ("output", "출력"), ("next", "다음 전달"))
    )
    config_json = json.dumps({"default":cfg["default"],"formula":cfg.get("formula",""),"states":cfg["states"]}, ensure_ascii=False).replace("</", "<\\/")
    math_json = json.dumps(decl, ensure_ascii=False).replace("</", "<\\/")
    doc = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(cfg["title"])}</title><style>{TOKENS}</style></head><body class="viz-{html.escape(viz_id)}"><h1>{html.escape(cfg["title"])}</h1><p class="purpose">{html.escape(cfg["purpose"])}</p><div class="io" aria-label="계산 사슬의 입출력">{io_html}</div><div class="steps" role="group" aria-label="시각자료 상태">{buttons}</div><div id="stage" class="stage" role="img" aria-live="polite"></div><p class="note">버튼은 어느 순서로든 눌러 비교할 수 있습니다. 화면에는 선택한 상태의 정보만 표시됩니다.</p><script type="application/json" id="viz-config">{config_json}</script><script type="application/json" id="viz-math">{math_json}</script><script id="viz-math-js">{MATH_JS}</script><script>{APP_JS}</script></body></html>'''
    (ROOT / f"{viz_id}.html").write_text(doc, encoding="utf-8")


if __name__ == "__main__":
    for key, value in CFG.items():
        build_one(key, value)
        print(f"built {key}.html")

    # Preserve existing item order and the intentionally hidden legacy item.
    # The 19 prior visible entries plus the graph follow-up use HTML.
    index_path = ROOT / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    if not any(item["id"] == "sentence-attention-overview-states" for item in index["items"]):
        index["items"].insert(0, {
            "id": "sentence-attention-overview-states",
            "title": "문장 → Query/Key 비교 → Value 가중합",
            "type": "interactive",
            "bound_section": "embedding-and-positional-encoding",
            "asset": "sentence-attention-overview-states.html",
        })
    visible = set(CFG) | {
        "positional-encoding-frequency-states",
        "embedding-position-vector-states",
        "qkv-projection-states",
        "attention-token-vector-matrix-states",
        "attention-scaling-states",
        "residual-stability-states",
    }
    for item in index["items"]:
        if item["id"] not in visible:
            continue
        item.pop("frames", None)
        item["type"] = "interactive"
        item["asset"] = f'{item["id"]}.html'
        item["sandbox"] = {
            "iframe_attrs": "allow-scripts",
            "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
            "max_height_px": 720,
        }
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("updated index.json (23 interactive + 1 hidden frames)")
