import numpy as np
from sklearn.neural_network import MLPClassifier

data = np.load("windows.npz")
X, y, subject = data["X"], data["y"], data["subject"]

def balance(Xtr, ytr, rng):
    """Repeat freeze windows until both classes are equally common (training only)."""
    pos, neg = np.where(ytr == 1)[0], np.where(ytr == 0)[0]
    idx = np.concatenate([neg, rng.choice(pos, len(neg))])
    rng.shuffle(idx)
    return Xtr[idx], ytr[idx]

sens_all, spec_all = [], []
print("subject  sensitivity  specificity")
for s in np.unique(subject):
    train, test = subject != s, subject == s
    mean, std = X[train].mean(axis=0), X[train].std(axis=0)   # training data only
    Xtr, Xte = (X[train] - mean) / std, (X[test] - mean) / std

    Xb, yb = balance(Xtr, y[train], np.random.default_rng(0))
    net = MLPClassifier((16,), alpha=0.01, max_iter=100, early_stopping=True, random_state=0)
    net.fit(Xb, yb)
    pred = net.predict(Xte)

    spec = np.mean(pred[y[test] == 0] == 0)
    spec_all.append(spec)
    if y[test].sum() > 0:
        sens = np.mean(pred[y[test] == 1] == 1)
        sens_all.append(sens)
        print(f"{s:7d}  {sens:11.3f}  {spec:11.3f}")
    else:
        print(f"{s:7d}    no freeze  {spec:11.3f}")

print(f"\nMean sensitivity: {np.mean(sens_all):.3f}")
print(f"Mean specificity: {np.mean(spec_all):.3f}")
