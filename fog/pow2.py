import numpy as np
from sklearn.neural_network import MLPClassifier
from baseline import X, y, subject, balance   # this reruns the baseline first

def to_pow2(W, levels):
    """Round each weight to +/- 2^k, keeping only `levels` powers below the largest."""
    top = np.round(np.log2(np.abs(W).max()))
    k = np.round(np.log2(np.abs(W) + 1e-12))
    k = np.minimum(k, top)
    return np.where(k > top - levels, np.sign(W) * 2.0**k, 0.0)   # tiny weights become 0

def predict(Xin, W1, W2, b1, b2):
    h = np.maximum(Xin @ W1 + b1, 0)
    return ((h @ W2 + b2)[:, 0] > 0).astype(int)

settings = ["float", 8, 6, 4, 2]
scores = {k: ([], []) for k in settings}          # (sensitivity, specificity)

for s in np.unique(subject):
    train, test = subject != s, subject == s
    mean, std = X[train].mean(axis=0), X[train].std(axis=0)
    Xtr, Xte = (X[train] - mean) / std, (X[test] - mean) / std
    Xb, yb = balance(Xtr, y[train], np.random.default_rng(0))
    net = MLPClassifier((16,), alpha=0.01, max_iter=100, early_stopping=True, random_state=0)
    net.fit(Xb, yb)
    (W1, W2), (b1, b2) = net.coefs_, net.intercepts_

    for k in settings:
        A, B = (W1, W2) if k == "float" else (to_pow2(W1, k), to_pow2(W2, k))
        pred = predict(Xte, A, B, b1, b2)
        if y[test].sum() > 0:
            scores[k][0].append(np.mean(pred[y[test] == 1] == 1))
        scores[k][1].append(np.mean(pred[y[test] == 0] == 0))

print("\nlevels  sensitivity  specificity  balanced")
for k in settings:
    se, sp = np.mean(scores[k][0]), np.mean(scores[k][1])
    print(f"{str(k):>6}  {se:11.3f}  {sp:11.3f}  {(se + sp) / 2:8.3f}")
