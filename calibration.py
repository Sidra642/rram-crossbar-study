import numpy as np
from train import X_train
from map_weights import map_weights, layer, net, X_test, y_test, W1, W2, b1, b2

def drift(G, t, rng):
    nu = np.maximum(rng.normal(0.05, 0.02, G.shape), 0)
    return G * t ** (-nu)

def best_gain(ideal, measured):
    """Least squares: the g that makes g * measured closest to ideal."""
    return np.sum(ideal * measured) / np.sum(measured**2)

def run(t, seed):
    rng = np.random.default_rng(seed)
    chip = []
    for W in (W1, W2):
        Gp, Gn, scale = map_weights(W)
        chip.append((drift(Gp, t, rng), drift(Gn, t, rng), scale))

    # calibrate on training images
    x = X_train[:100]
    g1 = best_gain(x @ W1, layer(x, *chip[0]))
    h = np.maximum(x @ W1 + b1, 0)
    h = h / h.max()
    g2 = best_gain(h @ W2, layer(h, *chip[1]))

    scores = []
    for a, c in [(1, 1), (g1, g2)]:      # without, then with calibration
        h = np.maximum(layer(X_test, *chip[0]) * a + b1, 0)
        h_max = h.max()
        out = layer(h / h_max, *chip[1]) * h_max * c + b2
        scores.append(np.mean(net.classes_[out.argmax(axis=1)] == y_test))
    return scores

print("time(s)  uncalibrated  calibrated")
for t in [1, 1e2, 1e4, 1e6, 1e8]:
    r = np.mean([run(t, seed) for seed in range(30)], axis=0)
    print(f"{t:7.0e}  {r[0]:.3f}         {r[1]:.3f}")
