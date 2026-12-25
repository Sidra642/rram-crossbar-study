import numpy as np
from map_weights import map_weights, layer, net, X_test, y_test, W1, W2, b1, b2

def drift(G, t, rng):
    """t is in seconds after programming; each cell drifts at its own rate."""
    nu = np.maximum(rng.normal(0.05, 0.02, G.shape), 0)
    return G * t ** (-nu)

def accuracy(t, seed):
    rng = np.random.default_rng(seed)
    chip = []
    for W in (W1, W2):
        Gp, Gn, scale = map_weights(W)
        chip.append((drift(Gp, t, rng), drift(Gn, t, rng), scale))

    h = np.maximum(layer(X_test, *chip[0]) + b1, 0)
    h_max = h.max()
    out = layer(h / h_max, *chip[1]) * h_max + b2
    return np.mean(net.classes_[out.argmax(axis=1)] == y_test)

print("time(s)  mean accuracy  std")
for t in [1, 1e2, 1e4, 1e6, 1e8]:
    results = [accuracy(t, seed) for seed in range(30)]
    print(f"{t:7.0e}  {np.mean(results):.3f}          {np.std(results):.3f}")
