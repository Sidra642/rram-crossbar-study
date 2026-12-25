import glob, os
import numpy as np

FS, WIN, STEP = 64, 256, 64          # 64 Hz, 4 s window, 1 s step
freq = np.fft.rfftfreq(WIN, 1 / FS)
loco = (freq >= 0.5) & (freq < 3)    # normal walking rhythm
freeze = (freq >= 3) & (freq <= 8)   # trembling during a freeze

def features(w):                     # w: 256 samples x 9 channels
    power = np.abs(np.fft.rfft(w - w.mean(axis=0), axis=0)) ** 2
    p_loco = power[loco].sum(axis=0) + 1
    p_freeze = power[freeze].sum(axis=0) + 1
    return np.concatenate([np.log(p_loco), np.log(p_freeze), np.log(w.std(axis=0) + 1)])

X, y, subject = [], [], []
for f in sorted(glob.glob("data/**/S*.txt", recursive=True)):
    d = np.loadtxt(f)
    for s in range(0, len(d) - WIN + 1, STEP):
        w = d[s:s + WIN]
        if np.any(w[:, 10] == 0):    # skip time outside the experiment
            continue
        X.append(features(w[:, 1:10]))
        y.append(int(np.mean(w[:, 10] == 2) > 0.5))
        subject.append(int(os.path.basename(f)[1:3]))

X, y, subject = np.array(X), np.array(y), np.array(subject)
np.savez("windows.npz", X=X, y=y, subject=subject)
print("Windows:", X.shape, " freeze windows:", y.sum(), f"({100 * y.mean():.1f} %)")
