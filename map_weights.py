import numpy as np
from train import net, X_test, y_test

G_MIN, G_MAX = 1e-6, 100e-6   # assumed cell range (siemens)
V_READ = 0.2                  # largest input voltage

def map_weights(W):
    scale = np.abs(W).max() / (G_MAX - G_MIN)
    Gp = G_MIN + np.maximum(W, 0) / scale    # positive weights
    Gn = G_MIN + np.maximum(-W, 0) / scale   # negative weights
    return Gp, Gn, scale

def layer(x, Gp, Gn, scale):
    V = x * V_READ              # numbers to voltages
    I = V @ Gp - V @ Gn         # Ohm + KCL, then subtract the pair
    return I * scale / V_READ   # current back to numbers

W1, W2 = net.coefs_
b1, b2 = net.intercepts_

h = np.maximum(layer(X_test, *map_weights(W1)) + b1, 0)   # ReLU
h_max = h.max()                                           # keep inputs within 0-1
out = layer(h / h_max, *map_weights(W2)) * h_max + b2

pred = net.classes_[out.argmax(axis=1)]
print("Ideal crossbar accuracy:", np.mean(pred == y_test))
