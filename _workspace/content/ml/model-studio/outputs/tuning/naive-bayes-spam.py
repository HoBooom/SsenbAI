# 검증 환경: python 3.13.3 · scikit-learn 1.9.0 · numpy 2.5.1 · pandas 3.0.3 (tools/viz/.venv)
"""9.3 naive-bayes-spam — `-tuning` 비교표 재현 스크립트.

nb-naive-bayes-spam-tuning 의 표에 적힌 숫자를 전부 여기서 찍습니다.
fixture·분할·seed 는 ml-07-03-sms-pipeline / ml-07-03-nb-terms 셀과 글자 그대로 같습니다.
실행: MPLBACKEND=Agg tools/viz/.venv/bin/python outputs/tuning/naive-bayes-spam.py
"""
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

# ---- ml-07-03-sms-pipeline 셀과 동일한 fixture ----
texts = np.array([
 'Did you hear about the new "Divorce Barbie"? It comes with all of Ken\'s stuff!',
 'You have an important customer service announcement from PREMIER.',
 'For sale - arsenal dartboard. Good condition but no doubles or trebles!', 'FreeMsg>FAV XMAS TONES!Reply REAL',
 'Free Msg: get Gnarls Barkleys "Crazy" ringtone TOTALLY FREE just reply GO to this message right now!',
 "You will be receiving this week's Triple Echo ringtone shortly. Enjoy it!",
 'For your chance to WIN a FREE Bluetooth Headset then simply reply back with "ADP"',
 'Latest News! Police station toilet stolen, cops have nothing to go on!',
 'Ok lar... Joking wif u oni...', 'U dun say so early hor... U c already then say...',
 "Nah I don't think he goes to usf, he lives around here though", 'I HAVE A DATE ON SUNDAY WITH WILL!!',
 "Oh k...i'm watching here:)", 'Is that seriously how you spell his name?',
 'Lol your always so convincing.', 'K tell me anything about you.'
], dtype=object)
y = np.array([1] * 8 + [0] * 8)
X_train, X_test, y_train, y_test = train_test_split(texts, y, test_size=4, stratify=y, random_state=42)

labels = [m[:28] + "…" if len(m) > 28 else m for m in X_test]
print(f"train_docs={len(X_train)} test_docs={len(X_test)} (셀과 동일한 분할)")
for label, t in zip(labels, y_test):
    print(f"  true={t}  {label}")
print()

header = ("alpha", "acc", "pred", "prob_date", "prob_premier", "prob_lol", "prob_win", "span")
print(f"{header[0]:<8}{header[1]:>7}{header[2]:>16}{header[3]:>11}{header[4]:>14}"
      f"{header[5]:>10}{header[6]:>10}{header[7]:>8}")
for alpha in (0.1, 1.0, 10.0, 0.01, 100.0):
    model = make_pipeline(CountVectorizer(), MultinomialNB(alpha=alpha)).fit(X_train, y_train)
    prediction = model.predict(X_test)
    probability = model.predict_proba(X_test)[:, 1]
    print(f"{alpha:<8}{accuracy_score(y_test, prediction):>7.3f}{str(prediction.tolist()):>16}"
          f"{probability[0]:>11.3f}{probability[1]:>14.3f}{probability[2]:>10.3f}"
          f"{probability[3]:>10.3f}{probability.max() - probability.min():>8.3f}")
print()
for alpha in (0.1, 0.01):
    m = make_pipeline(CountVectorizer(), MultinomialNB(alpha=alpha)).fit(X_train, y_train)
    p = m.predict_proba(X_test)[:, 1]
    print(f"alpha={alpha} 오답 행(true=0)의 spam_prob 원값 = {p[0]:.6f} "
          f"(표의 1.000은 소수 셋째 자리 반올림)")
print("네 건의 예측 벡터는 alpha 0.01~100 전 구간에서 [1, 1, 0, 1]로 같습니다 — "
      "틀리는 한 건도 그대로입니다.")

# ---- ml-07-03-nb-terms 셀(16건 전체 fit, binary=True)에서 같은 손잡이를 다시 봅니다 ----
print()
vectorizer = CountVectorizer(lowercase=True, binary=True)
X_all = vectorizer.fit_transform(list(texts))
for alpha in (0.1, 1.0, 10.0):
    model = MultinomialNB(alpha=alpha).fit(X_all, y)
    free = vectorizer.vocabulary_["free"]
    ham_lp = model.feature_log_prob_[0, free]
    spam_lp = model.feature_log_prob_[1, free]
    print(f"terms alpha={alpha:<6} free_ham_prob={np.exp(ham_lp):.5f} "
          f"free_spam_minus_ham={spam_lp - ham_lp:.3f}")
