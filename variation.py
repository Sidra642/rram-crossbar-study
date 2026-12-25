import numpy as np
from map_weights import map_weights, layer, net, X_test, y_test, W1, W2, b1, b2

def program(G, sigma, rng):
    """Each cell misses its target by a random percentage."""
    noisy = G * (1 + sigma * rng.standard_normal(G.shape))
    return np.maximum(noisy, 0)   # conductance cannot be negative

def accuracy(sigma, seed):
    rng = np.random.default_rng(seed)     # one seed = one simulated chip
    chip = []
    for W in (W1, W2):
        Gp, Gn, scale = map_weights(W)
        chip.append((program(Gp, sigma, rng), program(Gn, sigma, rng), scale))

    h = np.maximum(layer(X_test, *chip[0]) + b1, 0)
    h_max = h.max()
    out = layer(h / h_max, *chip[1]) * h_max + b2
    return np.mean(net.classes_[out.argmax(axis=1)] == y_test)

print("sigma  mean accuracy  std")
for sigma in [0, 0.05, 0.1, 0.2, 0.3, 0.5]:
    results = [accuracy(sigma, seed) for seed in range(30)]
    print(f"{sigma:5.2f}  {np.mean(results):.3f}          {np.std(results):.3f}")
