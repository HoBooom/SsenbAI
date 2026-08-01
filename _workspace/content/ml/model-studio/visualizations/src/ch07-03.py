#!/usr/bin/env python3
"""7.3 Naive Bayes — 조건부 확률과 스팸 분류 — frames 렌더.
viz: prior-to-posterior / joint-vs-decomposed / zero-prob-smoothing / pii-filter / sparse-doc-term.
자산 텍스트는 한국어(전문어 영문 병기) — tools/viz/DESIGN.md §3-1. VIZ_LANG=en 이면 영어 원문. 실행: tools/viz/.venv/bin/python ch07-03.py
"""
import sys, os
import matplotlib
matplotlib.use("Agg")
sys.path.insert(0, "/Users/hobongs/Desktop/SsenbAI/tools/viz")
from vizstyle import CANVAS, INK, PRIMARY, PRIMARY_FILL, ORANGE, ORANGE_FILL, MUTED, FAINT, L
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

BASE = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/model-studio/visualizations/frames"
def outdir(v): d = os.path.join(BASE, v); os.makedirs(d, exist_ok=True); return d
def save(fig, v, s):
    p = os.path.join(outdir(v), s + ".webp")
    fig.savefig(p, format="webp", bbox_inches="tight", facecolor=CANVAS, dpi=110)
    plt.close(fig); print("saved", v, s)
def base_ax():
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS); return fig, ax

TEXTS = [
 'Did you hear about the new "Divorce Barbie"? It comes with all of Ken\'s stuff!',
 'You have an important customer service announcement from PREMIER.',
 'For sale - arsenal dartboard. Good condition but no doubles or trebles!',
 'FreeMsg>FAV XMAS TONES!Reply REAL',
 'Free Msg: get Gnarls Barkleys "Crazy" ringtone TOTALLY FREE just reply GO to this message right now!',
 "You will be receiving this week's Triple Echo ringtone shortly. Enjoy it!",
 'For your chance to WIN a FREE Bluetooth Headset then simply reply back with "ADP"',
 'Latest News! Police station toilet stolen, cops have nothing to go on!',
 'Ok lar... Joking wif u oni...', 'U dun say so early hor... U c already then say...',
 "Nah I don't think he goes to usf, he lives around here though", 'I HAVE A DATE ON SUNDAY WITH WILL!!',
 "Oh k...i'm watching here:)", 'Is that seriously how you spell his name?',
 'Lol your always so convincing.', 'K tell me anything about you.']
y = np.array([1] * 8 + [0] * 8)
vec = CountVectorizer(lowercase=True, binary=True)
Xb = vec.fit_transform(TEXTS)
model = MultinomialNB(alpha=1.0).fit(Xb, y)
vocab = vec.vocabulary_
prior = model.class_log_prior_          # [-0.693, -0.693]  index 0=ham,1=spam

def logp(term, cls):
    return float(model.feature_log_prob_[cls, vocab[term]])

# ================= V1 prior-to-posterior =================
def prior_to_posterior():
    viz = "ml-07-03-prior-to-posterior"
    terms = ["free", "reply"]
    # cumulative log score for spam(1) and ham(0)
    def cum(cls):
        acc = [prior[cls]]
        for tterm in terms:
            acc.append(acc[-1] + logp(tterm, cls))
        return acc
    cs, ch = cum(1), cum(0)
    stages = ["prior", "+ free", "+ reply"]
    states = {"prior": 1, "add-free": 2, "add-reply": 3}
    for state, upto in states.items():
        fig, ax = base_ax()
        ax.text(5, 6.6, L("로그 점수가 쌓입니다: prior + 단어 증거",
                          "log-score accumulates: prior + word evidence"), ha="center", fontsize=18,
                color=INK, fontweight="bold")
        for row, (name, vals, col, fill) in enumerate(
                [("spam", cs, ORANGE, ORANGE_FILL), ("ham", ch, PRIMARY, PRIMARY_FILL)]):
            y0 = 4.4 - row * 2.2
            ax.text(0.6, y0 + 0.75, L("클래스 %s", "class %s") % name, fontsize=15, color=col, fontweight="bold")
            for i in range(upto):
                x = 2.6 + i * 2.3
                ax.add_patch(Rectangle((x, y0), 2.0, 1.5, fc=fill, ec=col, lw=2.2, joinstyle="miter"))
                ax.text(x + 1.0, y0 + 1.1, stages[i], ha="center", fontsize=12, color=INK)
                ax.text(x + 1.0, y0 + 0.5, "%.3f" % vals[i], ha="center", fontsize=17, color=col, fontweight="bold")
                if i < upto - 1:
                    ax.annotate("", xy=(x + 2.3, y0 + 0.75), xytext=(x + 2.0, y0 + 0.75),
                                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.8))
        ax.text(5, 0.8, L("한 단어가 아니라 prior와 누적된 증거가 클래스를 정합니다",
                          "not one word but prior + accumulated evidence decides the class"),
                ha="center", fontsize=13, color=MUTED)
        ax.set_xlim(0, 10); ax.set_ylim(0.3, 7.2); ax.axis("off")
        save(fig, viz, state)

# ================= V2 joint-vs-decomposed =================
def joint_vs_decomposed():
    viz = "ml-07-03-joint-vs-decomposed"
    fig, ax = base_ax()
    ax.text(2.5, 6.6, L("결합표 (모든 조합)", "joint table (all combos)"), ha="center", fontsize=16, color=ORANGE, fontweight="bold")
    ax.text(7.5, 6.6, L("분해표 (단어별)", "decomposed (per-word)"), ha="center", fontsize=16, color=PRIMARY, fontweight="bold")
    combos = ["000", "001", "010", "011", "100", "101", "110", "111"]
    for i, c in enumerate(combos):
        yy = 5.6 - i * 0.62
        ax.add_patch(Rectangle((1.1, yy - 0.26), 2.8, 0.52, fc=ORANGE_FILL, ec=ORANGE, lw=1.6, joinstyle="miter"))
        ax.text(2.5, yy, "P(free,reply,you=%s | y)" % c, ha="center", va="center", fontsize=11, color=INK)
    ax.text(2.5, 0.55, L(r"클래스마다 $2^3 = 8$칸", r"$2^3 = 8$ cells per class"), ha="center", fontsize=13, color=ORANGE, fontweight="bold")
    words = ["free", "reply", "you"]
    for i, w in enumerate(words):
        yy = 5.0 - i * 1.1
        ax.add_patch(Rectangle((6.0, yy - 0.35), 3.0, 0.7, fc=PRIMARY_FILL, ec=PRIMARY, lw=1.8, joinstyle="miter"))
        ax.text(7.5, yy, "P(%s | y)" % w, ha="center", va="center", fontsize=14, color=INK)
    ax.text(7.5, 0.55, L(r"모두 합쳐 $3 \times 2 = 6$칸", r"$3 \times 2 = 6$ cells total"), ha="center", fontsize=13, color=PRIMARY, fontweight="bold")
    ax.annotate("", xy=(5.9, 3.5), xytext=(4.0, 3.5), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.2))
    ax.text(5.0, 3.75, L("naive\n가정", "naive\nassumption"), ha="center", fontsize=11, color=MUTED)
    ax.text(5, 6.95, L("독립 가정은 확률의 정확도를 내주고 칸 수를 크게 줄입니다",
                       "independence trades probability quality for far fewer cells"), ha="center",
            fontsize=14, color=INK, fontweight="bold")
    ax.set_xlim(0, 10); ax.set_ylim(0.2, 7.3); ax.axis("off")
    save(fig, viz, "compare")

# ================= V3 zero-prob-smoothing =================
def zero_prob_smoothing():
    viz = "ml-07-03-zero-prob-smoothing"
    for state, alpha in {"alpha-0": 0, "alpha-1": 1}.items():
        fig, ax = base_ax()
        title = (L("alpha = 0  (smoothing 없음)", "alpha = 0  (no smoothing)") if alpha == 0
                 else L("alpha = 1  (Laplace smoothing)", "alpha = 1  (Laplace smoothing)"))
        col = ORANGE if alpha == 0 else PRIMARY
        fill = ORANGE_FILL if alpha == 0 else PRIMARY_FILL
        ax.text(5, 6.6, title, ha="center", fontsize=19, color=col, fontweight="bold")
        if alpha == 0:
            steps = ["count = 0", L("확률 = 0", "probability = 0"), L("곱 = 0", "product = 0"),
                     L("점수 전체가 사라짐", "whole score erased")]
        else:
            steps = ["count = 0", "(0 + 1) smoothing", L("확률 > 0", "probability > 0"),
                     L("유한한 점수 유지", "finite score kept")]
        for i, s in enumerate(steps):
            x = 0.7 + i * 2.35
            ax.add_patch(Rectangle((x, 3.3), 1.95, 1.4, fc=fill, ec=col, lw=2.4, joinstyle="miter"))
            ax.text(x + 0.975, 4.0, s, ha="center", va="center", fontsize=12.5, color=INK, fontweight="bold")
            if i < len(steps) - 1:
                ax.annotate("", xy=(x + 2.35, 4.0), xytext=(x + 1.95, 4.0),
                            arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.0))
        note = (L("0 확률 하나가 곱 전체를 지웁니다", "one zero probability wipes out the entire product")
                if alpha == 0 else
                L("smoothing은 0을 막을 뿐 새 증거를 만들지 않습니다",
                  "smoothing prevents zeros; it does not invent new evidence"))
        ax.text(5, 2.1, note, ha="center", fontsize=14, color=col, fontweight="bold")
        ax.set_xlim(0, 10); ax.set_ylim(1.5, 7.2); ax.axis("off")
        save(fig, viz, state)

# ================= V4 pii-filter =================
def pii_filter():
    viz = "ml-07-03-pii-filter"
    fig, ax = base_ax()
    ax.text(5, 6.6, L("PII 최소화 필터 레일", "PII minimisation filter rail"), ha="center", fontsize=19, color=INK, fontweight="bold")
    steps = [(L("원본 말뭉치", "raw corpus"), L("메시지 5,574건", "5,574 messages"), MUTED, "#f0f1f4"),
             (L("숫자 / URL /\nplaceholder 제거", "drop digits / URL /\nplaceholder"),
              L("위험한 행 제거", "remove risky rows"), ORANGE, ORANGE_FILL),
             (L("길이 <= 100자", "length <= 100 chars"), L("짧은 행만", "short rows only"), ORANGE, ORANGE_FILL),
             (L("선택된 행 id", "selected row ids"), L("실제 16행 (8/8)", "16 real rows (8/8)"), PRIMARY, PRIMARY_FILL)]
    x = 0.5
    for i, (name, sub, col, fill) in enumerate(steps):
        ax.add_patch(Rectangle((x, 3.3), 2.05, 1.7, fc=fill, ec=col, lw=2.4, joinstyle="miter"))
        ax.text(x + 1.025, 4.45, name, ha="center", va="center", fontsize=12, color=col, fontweight="bold")
        ax.text(x + 1.025, 3.65, sub, ha="center", va="center", fontsize=10.5, color=INK)
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + 2.4, 4.15), xytext=(x + 2.05, 4.15),
                        arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.0))
        x += 2.4
    ax.text(5, 2.3, L("공개 라이선스가 무제한 노출을 요구하지는 않습니다",
                      "a public license does not require unlimited exposure"), ha="center",
            fontsize=15, color=PRIMARY, fontweight="bold")
    ax.text(5, 1.6, L("원문 대신 메타데이터와 제외 사유를 남깁니다",
                      "keep metadata and exclusion reasons over raw text"), ha="center", fontsize=13, color=MUTED)
    ax.set_xlim(0, 10); ax.set_ylim(1.2, 7.2); ax.axis("off")
    save(fig, viz, "rail")

# ================= V5 sparse-doc-term =================
def sparse_doc_term():
    viz = "ml-07-03-sparse-doc-term"
    # pick informative columns present in vocab (real)
    cols = ["free", "reply", "you", "to", "msg", "ringtone", "win", "message", "u", "say", "here", "ok"]
    cols = [c for c in cols if c in vocab]
    Xd = Xb.toarray()
    idx = [vocab[c] for c in cols]
    sub = Xd[:, idx]
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(CANVAS); ax.set_facecolor(CANVAS)
    nrow, ncol = sub.shape
    for r in range(nrow):
        spam = (y[r] == 1)
        for c in range(ncol):
            on = sub[r, c] == 1
            face = (ORANGE if spam else PRIMARY) if on else CANVAS
            ax.add_patch(Rectangle((c, nrow - 1 - r), 1, 1, fc=face, ec=FAINT, lw=1.0, joinstyle="miter"))
    for c, name in enumerate(cols):
        ax.text(c + 0.5, nrow + 0.15, name, ha="left", va="bottom", rotation=45, fontsize=11, color=INK)
    for r in range(nrow):
        cls = "spam" if y[r] == 1 else "ham"
        col = ORANGE if y[r] == 1 else PRIMARY
        ax.text(-0.2, nrow - 1 - r + 0.5, "msg %2d (%s)" % (r, cls), ha="right", va="center", fontsize=10, color=col)
    # per-class column sums (two summary rows beneath matrix)
    ax.text(-0.2, -0.8, L("spam 합", "spam sum"), ha="right", va="center", fontsize=10, color=ORANGE, fontweight="bold")
    ax.text(-0.2, -1.7, L("ham 합", "ham sum"), ha="right", va="center", fontsize=10, color=PRIMARY, fontweight="bold")
    for c in range(ncol):
        s_spam = int(sub[:8, c].sum()); s_ham = int(sub[8:, c].sum())
        ax.text(c + 0.5, -0.8, str(s_spam), ha="center", va="center", fontsize=12, color=ORANGE, fontweight="bold")
        ax.text(c + 0.5, -1.7, str(s_ham), ha="center", va="center", fontsize=12, color=PRIMARY, fontweight="bold")
    ax.text(ncol + 0.4, nrow / 2 + 1.0,
            L("클래스별 열 합이\n단어별 우도\nP(word | class)를 만듭니다",
              "per-class column sums\nfeed the per-word\nlikelihood P(word | class)"),
            ha="left", va="center", fontsize=11, color=MUTED)
    ax.set_xlim(-2.8, ncol + 4.4); ax.set_ylim(-3.1, nrow + 1.4)
    ax.set_aspect("equal"); ax.axis("off")
    ax.text((ncol) / 2, -2.75,
            L("거의 0인 이진 문서-단어 행렬은 Naive Bayes의 빠른 집계와 잘 맞습니다",
              "mostly-zero binary doc-term matrix suits Naive Bayes' fast counting"),
            ha="center", fontsize=13, color=INK, fontweight="bold")
    save(fig, viz, "matrix")

if __name__ == "__main__":
    prior_to_posterior(); joint_vs_decomposed(); zero_prob_smoothing(); pii_filter(); sparse_doc_term()
