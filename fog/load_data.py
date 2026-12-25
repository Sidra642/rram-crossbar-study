import glob
import numpy as np
import matplotlib.pyplot as plt

files = sorted(glob.glob("data/**/S*.txt", recursive=True))
print("Files found:", len(files))

for f in files:
    d = np.loadtxt(f)
    label = d[:, 10]          # 0 = not in experiment, 1 = no freeze, 2 = freeze
    used = label > 0
    print(f[-10:], "freeze %:", round(100 * np.mean(label[used] == 2), 1))

d = np.loadtxt(files[0])
plt.plot(d[:2000, 1:4])       # ankle accelerometer, 3 axes
plt.xlabel("sample (64 per second)")
plt.ylabel("acceleration (mg)")
plt.savefig("ankle.png")
