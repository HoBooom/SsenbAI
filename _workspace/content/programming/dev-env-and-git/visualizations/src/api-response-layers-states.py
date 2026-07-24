#!/usr/bin/env python3
"""api-response-layers-states — JSON 응답의 층과 값까지 가는 길 3상태
(섹션 http-and-api-response).

난점: 응답이 "딕셔너리 안의 리스트 안의 딕셔너리"라서, 필요한 값이 몇 층 아래에 있는지
글로 읽으면 곧바로 흩어진다. 또 실패 응답은 층 구조 자체가 다르다는 점이 안 보인다.
표현: 중첩 상자 다이어그램 + 접근 경로를 상태로 분해(트랙 표준 §6 "구조·흐름").

상태: shape(응답의 층) / path(content까지 가는 네 걸음) / guard(실패 응답은 층이 다르다).

본문 결속: 상자 안의 키·값은 http-and-api-response 절 code 블록의 resp_001/resp_002와 동일.

실행: tools/viz/.venv/bin/python api-response-layers-states.py
"""
from pathlib import Path

from matplotlib.patches import Rectangle

from diagram import (FAINT, INK, MONO, MUTED, ORANGE, ORANGE_FILL, PRIMARY,
                     PRIMARY_FILL, canvas, frame_border, note, save, title)

OUT = Path(__file__).resolve().parent.parent / "frames" / "api-response-layers-states"


def layer(ax, x, y, w, h, label, edge=INK, face="#ffffff", lw=2.2, label_size=14):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, linewidth=lw,
                           zorder=2, joinstyle="miter"))
    ax.text(x + 1.6, y + h - 3.0, label, ha="left", va="center", fontsize=label_size,
            color=edge, fontfamily=MONO, fontweight="bold", zorder=5)


def kv(ax, x, y, text, color=INK, size=13.5):
    ax.text(x, y, text, ha="left", va="center", fontsize=size, color=color,
            fontfamily=MONO, zorder=5)


def base(ax, hot=(), hot_color=PRIMARY, hot_fill=PRIMARY_FILL):
    """성공 응답의 층 구조. hot: 강조할 층 이름 집합."""
    def c(name):
        return hot_color if name in hot else INK

    def f(name):
        return hot_fill if name in hot else "#ffffff"

    layer(ax, 6, 24, 88, 52, "response  (dict)", edge=c("root"), face=f("root"))
    kv(ax, 9, 66, '"id": "resp_001"', color=MUTED)
    kv(ax, 9, 61, '"model": "text-classifier-v2"', color=MUTED)
    layer(ax, 9, 32, 56, 25, '"choices"  (list)', edge=c("choices"), face=f("choices"))
    layer(ax, 12, 35, 50, 16, "[0]  (dict)", edge=c("item"), face=f("item"))
    layer(ax, 15, 37, 44, 9, '"message"  (dict)', edge=c("message"), face=f("message"))
    kv(ax, 32, 39.5, '"content": "spam"',
       color=hot_color if "content" in hot else INK)
    layer(ax, 70, 32, 22, 25, '"usage"  (dict)', edge=MUTED)
    kv(ax, 72, 46, '"input_tokens": 41', color=MUTED, size=12.5)
    kv(ax, 72, 41, '"output_tokens": 3', color=MUTED, size=12.5)


def draw(state):
    fig, ax = canvas()
    frame_border(ax)

    if state == "shape":
        title(ax, "A response is boxes inside boxes")
        base(ax)
        note(ax, 6, 17, "the text you want is four layers down, and one of them is a list",
             color=INK, size=15)

    elif state == "path":
        title(ax, "Four steps to the text")
        base(ax, hot=("root", "choices", "item", "message", "content"))
        note(ax, 66, 70, "1  response", color=PRIMARY, size=14)
        note(ax, 66, 65.5, '2  ["choices"]', color=PRIMARY, size=14)
        note(ax, 66, 61, "3  [0]", color=PRIMARY, size=14)
        note(ax, 66, 28, '4  ["message"]["content"]', color=PRIMARY, size=14)
        note(ax, 6, 17, 'read it as one path: response["choices"][0]["message"]["content"]',
             color=INK, size=15)

    else:
        title(ax, "A failed response has a different shape")
        layer(ax, 6, 40, 88, 34, "response  (dict)", edge=ORANGE, face=ORANGE_FILL)
        kv(ax, 9, 64, '"id": "resp_002"', color=MUTED)
        layer(ax, 9, 44, 56, 14, '"error"  (dict)', edge=ORANGE)
        kv(ax, 12, 50, '"type": "rate_limit"', color=ORANGE)
        kv(ax, 12, 46.5, '"message": "too many requests"', color=ORANGE)
        note(ax, 66, 52, "no  \"choices\"  here", color=ORANGE, size=15)
        note(ax, 6, 31, 'response["choices"][0]["message"]["content"]  ->  KeyError',
             color=ORANGE, size=15)
        note(ax, 6, 24, "so the path is only safe after you check which shape arrived",
             color=INK, size=15)
        note(ax, 6, 17, "status code first, then the error key, then the value you wanted",
             color=MUTED, size=14, weight="normal")

    save(fig, OUT, state)


for s in ("shape", "path", "guard"):
    draw(s)
