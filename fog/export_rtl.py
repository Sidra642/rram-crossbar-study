import os
import numpy as np
from sklearn.neural_network import MLPClassifier

PATIENT = 3                                   # held-out test patient
d = np.load("windows.npz")
X, y, subject = d["X"], d["y"], d["subject"]
train, test = subject != PATIENT, subject == PATIENT
mean, std = X[train].mean(axis=0), X[train].std(axis=0)
Xtr, Xte = (X[train] - mean) / std, (X[test] - mean) / std

rng = np.random.default_rng(0)                # same balancing as baseline.py
pos, neg = np.where(y[train] == 1)[0], np.where(y[train] == 0)[0]
idx = np.concatenate([neg, rng.choice(pos, len(neg))])
rng.shuffle(idx)
net = MLPClassifier((16,), alpha=0.01, max_iter=100, early_stopping=True, random_state=0)
net.fit(Xtr[idx], y[train][idx])
(W1, W2), (b1, b2) = net.coefs_, net.intercepts_

def one_term(W):
    top = np.round(np.log2(np.abs(W).max()))
    k = np.minimum(np.round(np.log2(np.abs(W) + 1e-12)), top)
    keep = (k > top - 8) & (k >= -8)          # hardware shifts stop at -8
    return np.where(keep, np.sign(W) * 2.0**k, 0.0)

def encode(w):                                # -> (shift, negative, zero)
    if w == 0:
        return (0, 0, 1)
    k = int(np.log2(abs(w)))
    assert -8 <= k <= 7
    return (k, int(w < 0), 0)

def layer_codes(W):
    a = one_term(W)
    b = one_term(W - a)
    return [[encode(a[i, j]) + encode(b[i, j]) for i in range(W.shape[0])]
            for j in range(W.shape[1])]       # [neuron][input]

C1, C2 = layer_codes(W1), layer_codes(W2)
B1 = [int(round(v * 65536)) for v in b1]
B2 = int(round(b2[0] * 65536))

def term(x, sh, ng, zr):                      # integer copy of shift_mult.v
    if zr:
        return 0
    wide = x << 8
    s = wide << sh if sh >= 0 else wide >> -sh
    return -s if ng else s

def neuron(xs, codes, bias):
    return bias + sum(term(x, *c[:3]) + term(x, *c[3:]) for x, c in zip(xs, codes))

Xq = np.clip(np.round(Xte * 256), -32768, 32767).astype(int).tolist()
expected = []
for x in Xq:
    h = [min(max(neuron(x, C1[j], B1[j]), 0) >> 8, 32767) for j in range(16)]
    expected.append(neuron(h, C2[0], B2))

os.makedirs("rtl/data", exist_ok=True)
with open("rtl/data/weights.txt", "w") as f:
    for codes in C1 + C2:
        for c in codes:
            f.write(" ".join(map(str, c)) + "\n")
with open("rtl/data/biases.txt", "w") as f:
    f.write("\n".join(map(str, B1 + [B2])) + "\n")
with open("rtl/data/samples.txt", "w") as f:
    for x, e in zip(Xq, expected):
        f.write(" ".join(map(str, x + [e])) + "\n")

pred = np.array(expected) > 0
yt = y[test]
print("Test windows:", len(yt))
print("Fixed-point sensitivity:", round(float(pred[yt == 1].mean()), 3))
print("Fixed-point specificity:", round(float((~pred[yt == 0]).mean()), 3))
