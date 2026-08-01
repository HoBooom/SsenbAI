"""셀 출력 재현 소스 — ml-07-03-nb-terms (contracts/notebook-cell-outputs.md §5).

산출: outputs/ml-07-03-nb-terms/sklearn-1.webp (dpi=200)
셀의 full_solution과 동일한 계산이며 plt.show() 대신 savefig로 굽는다.

    tools/viz/.venv/bin/python <this file>
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

DPI = 200
OUT = Path(__file__).resolve().parents[1] / "ml-07-03-nb-terms" / "sklearn-1.webp"

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

# UCI SMS Spam Collection에서 숫자·URL·이름이 없는 짧은 실제 행만 16개 옮겨 왔습니다.
texts = [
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
 'Lol your always so convincing.', 'K tell me anything about you.'
]
y = np.array([1] * 8 + [0] * 8)   # 앞 8건 spam · 뒤 8건 ham

# binary=True — "몇 번 나왔나"가 아니라 "나왔나"만 셉니다. 짧은 메시지에서는 이 편이 안정적입니다.
vectorizer = CountVectorizer(lowercase=True, binary=True)
X = vectorizer.fit_transform(texts)
model = MultinomialNB(alpha=1.0).fit(X, y)

print("vocab", len(vectorizer.vocabulary_), "docs", X.shape[0], "nonzero", X.nnz)
# prior는 그냥 클래스 비율의 로그입니다. 8/8이라 두 값이 같습니다 — 판정은 전부 단어가 합니다.
print("class_log_prior", np.round(model.class_log_prior_, 3).tolist())

terms = ["free", "reply", "you", "so", "here", "say"]
index = [vectorizer.vocabulary_[t] for t in terms]
ham_lp, spam_lp = model.feature_log_prob_[0, index], model.feature_log_prob_[1, index]
table = pd.DataFrame({"term": terms,
                      "ham_log_prob": ham_lp.round(3),
                      "spam_log_prob": spam_lp.round(3),
                      "spam_minus_ham": (spam_lp - ham_lp).round(3)})
print(table.to_string(index=False))

# alpha=1이 없었다면 ham에 한 번도 안 나온 free의 확률이 0이 되어 곱 전체가 0이 됩니다.
print("free_in_ham_docs", int(X[8:, vectorizer.vocabulary_["free"]].sum()))
print("free_ham_prob_with_alpha1", f"{np.exp(ham_lp[0]):.5f}")

fig, ax = plt.subplots(figsize=(6.4, 3.2))
diff = spam_lp - ham_lp
ax.barh(terms, diff, color=["tab:orange" if d > 0 else "tab:blue" for d in diff])
ax.axvline(0.0, color="gray", linewidth=0.8)
ax.invert_yaxis()
ax.set_xlabel("spam log prob - ham log prob")
ax.set_title("evidence each word contributes")
plt.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=DPI, facecolor="white")
print(f"wrote {OUT}")
