import numpy as np
from sklearn.neural_network import MLPClassifier
from baseline import X, y, subject, balance

def one_term(W, levels=8):
    top = np.round(np.log2(np.abs(W).max()))
    k = np.minimum(np.round(np.log2(np.abs(W) + 1e-12)), top)
    return np.where(k > top - levels, np.sign(W) * 2.0**k, 0.0)

def two_term(W):
    first = one_term(W)
    return first + one_term(W - first)       # second shift covers the leftover

def logits(Xin, W1, W2, b1, b2):
    return (np.maximum(Xin @ W1 + b1, 0) @ W2 + b2)[:, 0]

names = ["float", "1 term", "1 term + threshold", "2 terms", "2 terms + threshold"]
scores = {n: ([], []) for n in names}

for s in np.unique(subject):
    train, test = subject != s, subject == s
    mean, std = X[train].mean(axis=0), X[train].std(axis=0)
    Xtr, Xte = (X[train] - mean) / std, (X[test] - mean) / std
    Xb, yb = balance(Xtr, y[train], np.random.default_rng(0))
    net = MLPClassifier((16,), alpha=0.01, max_iter=100, early_stopping=True, random_state=0)
    net.fit(Xb, yb)
    (W1, W2), (b1, b2) = net.coefs_, net.intercepts_

    # share of TRAINING freezes that the float model catches
    target = np.mean(logits(Xtr, W1, W2, b1, b2)[y[train] == 1] > 0)

    for n in names:
        f = {"f": lambda W: W, "1": one_term, "2": two_term}[n[0]]
        A, B = f(W1), f(W2)
        thr = 0.0
        if "threshold" in n:
            z = logits(Xtr, A, B, b1, b2)[y[train] == 1]
            thr = np.quantile(z, 1 - target)
        pred = logits(Xte, A, B, b1, b2) > thr
        if y[test].sum() > 0:
            scores[n][0].append(np.mean(pred[y[test] == 1]))
        scores[n][1].append(np.mean(~pred[y[test] == 0]))

print(f"\n{'model':22s} sensitivity  specificity  balanced")
for n in names:
    se, sp = np.mean(scores[n][0]), np.mean(scores[n][1])
    print(f"{n:22s} {se:11.3f}  {sp:11.3f}  {(se + sp) / 2:8.3f}")
