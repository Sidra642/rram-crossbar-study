import numpy as np
from map_weights import map_weights, net, X_test, y_test, W1, W2, b1, b2, V_READ

def noisy_current(V, G, sigma, rng):
    """Column currents, with fresh noise in every cell on every read."""
    I = V @ G
    std = sigma * np.sqrt((V**2) @ (G**2))   # independent cell noises combined
    return I + std * rng.standard_normal(I.shape)

def noisy_layer(x, W, sigma, rng):
    Gp, Gn, scale = map_weights(W)
    V = x * V_READ
    I = noisy_current(V, Gp, sigma, rng) - noisy_current(V, Gn, sigma, rng)
    return I * scale / V_READ

def accuracy(sigma, seed):
    rng = np.random.default_rng(seed)
    h = np.maximum(noisy_layer(X_test, W1, sigma, rng) + b1, 0)
    h_max = h.max()
    out = noisy_layer(h / h_max, W2, sigma, rng) * h_max + b2
    return np.mean(net.classes_[out.argmax(axis=1)] == y_test)

print("sigma  mean accuracy  std")
for sigma in [0, 0.02, 0.05, 0.1, 0.2, 0.3]:
    results = [accuracy(sigma, seed) for seed in range(30)]
    print(f"{sigma:5.2f}  {np.mean(results):.3f}          {np.std(results):.3f}")
