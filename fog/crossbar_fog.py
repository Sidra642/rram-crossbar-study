import numpy as np
from sklearn.neural_network import MLPClassifier
from baseline import X, y, subject, balance
from pow2_fix import one_term, two_term, logits

G_MIN, G_MAX = 1e-6, 100e-6

def on_chip(W, sigma, rng):
    """Map to a conductance pair, add programming error, read back the weight."""
    scale = np.abs(W).max() / (G_MAX - G_MIN)
    Gp = G_MIN + np.maximum(W, 0) / scale
    Gn = G_MIN + np.maximum(-W, 0) / scale
    Gp = np.maximum(Gp * (1 + sigma * rng.standard_normal(W.shape)), 0)
    Gn = np.maximum(Gn * (1 + sigma * rng.standard_normal(W.shape)), 0)
    return (Gp - Gn) * scale

models = {"float": lambda W: W, "1 term": one_term, "2 terms": two_term}
sigmas = [0, 0.1, 0.2, 0.3]
res = {(m, s): [] for m in models for s in sigmas}

for p in np.unique(subject):
    train, test = subject != p, subject == p
    mean, std = X[train].mean(axis=0), X[train].std(axis=0)
    Xtr, Xte = (X[train] - mean) / std, (X[test] - mean) / std
    Xb, yb = balance(Xtr, y[train], np.random.default_rng(0))
    net = MLPClassifier((16,), alpha=0.01, max_iter=100, early_stopping=True, random_state=0)
    net.fit(Xb, yb)
    (W1, W2), (b1, b2) = net.coefs_, net.intercepts_
    if y[test].sum() == 0:
        continue                      # balanced accuracy needs both classes

    for name, f in models.items():
        for sg in sigmas:
            vals = []
            for chip in range(20):
                rng = np.random.default_rng(chip)
                pred = logits(Xte, on_chip(f(W1), sg, rng), on_chip(f(W2), sg, rng), b1, b2) > 0
                vals.append((pred[y[test] == 1].mean() + (~pred[y[test] == 0]).mean()) / 2)
            res[name, sg].append(np.mean(vals))

print("\nbalanced accuracy (8 patients with freezes, 20 chips each)")
print("sigma    " + "  ".join(f"{m:>8s}" for m in models))
for sg in sigmas:
    print(f"{sg:5.2f}    " + "  ".join(f"{np.mean(res[m, sg]):8.3f}" for m in models))
