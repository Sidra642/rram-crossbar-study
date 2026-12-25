import numpy as np
from map_weights import map_weights, layer, net, X_test, y_test, W1, W2, b1, b2, G_MIN, G_MAX

def quantize(G, bits):
    """Round each cell to the nearest available level."""
    step = (G_MAX - G_MIN) / (2**bits - 1)
    return G_MIN + np.round((G - G_MIN) / step) * step

def accuracy(bits):
    chip = []
    for W in (W1, W2):
        Gp, Gn, scale = map_weights(W)
        chip.append((quantize(Gp, bits), quantize(Gn, bits), scale))

    h = np.maximum(layer(X_test, *chip[0]) + b1, 0)
    h_max = h.max()
    out = layer(h / h_max, *chip[1]) * h_max + b2
    return np.mean(net.classes_[out.argmax(axis=1)] == y_test)

print("bits  levels  accuracy")
for bits in [1, 2, 3, 4, 6, 8]:
    print(f"{bits:4d}  {2**bits:6d}  {accuracy(bits):.3f}")
