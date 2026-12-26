"""Draw the README figures. Numbers are the recorded outputs of the scripts in this repo;
the settling waveform is simulated afresh from settling.cir."""
import os, subprocess, tempfile
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "docs/figures"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"axes.grid": True, "grid.alpha": 0.3, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 10, "savefig.dpi": 160})

def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{OUT}/{name}.png", facecolor="white")
    plt.close(fig)

# 1. Device non-idealities
fig, ax = plt.subplots(2, 2, figsize=(10, 7))
a = ax[0, 0]
a.errorbar([0, 5, 10, 20, 30, 50], [96.7, 96.7, 95.8, 91.9, 85.0, 68.3],
           yerr=[0, .4, .7, 2.7, 7.1, 12.4], marker="o", capsize=3)
a.set(title="Programming variation", xlabel="sigma (%)", ylabel="accuracy (%)")
a = ax[0, 1]
a.plot([1, 2, 3, 4, 6, 8], [25.6, 88.4, 95.3, 97.3, 96.7, 96.7], marker="o")
a.set(title="Conductance precision", xlabel="bits per cell")
a = ax[1, 0]
a.plot([0, 2, 5, 10, 20, 30], [96.7, 96.9, 96.6, 95.7, 91.7, 84.5], marker="o")
a.set(title="Read noise", xlabel="sigma (%)", ylabel="accuracy (%)")
a = ax[1, 1]
a.plot([0, 2, 4, 6, 8], [96.7, 96.0, 93.2, 86.2, 75.8], marker="o", label="uncalibrated")
a.plot([0, 2, 4, 6, 8], [96.7, 96.0, 93.4, 88.0, 80.2], marker="s", label="gain calibration")
a.set(title="Drift (simplified model)", xlabel="log10(time in s)")
a.legend()
save(fig, "nonidealities")

# 2. Circuit effects
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
ax[0].bar(["10", "100", "100 000"], [13.8, 1.6, 0.0015], color="C1")
ax[0].set(title="Op-amp gain (one column)", xlabel="gain", ylabel="current error (%)")
ax[1].plot([4, 8, 16, 32, 64], [0.16, 0.51, 1.89, 6.86, 21.51], marker="o", color="C3")
ax[1].set(title="Wire resistance, 2 ohm per segment", xlabel="array size N x N",
          ylabel="mean current error (%)")
save(fig, "circuit_effects")

# 3. Settling waveform from the transistor-level amplifier
base = open("settling.cir").read().split(".control")[0]
fig, ax = plt.subplots(figsize=(10, 4))
with tempfile.TemporaryDirectory() as tmp:
    for cc in ["0.5p", "1p", "2p", "5p"]:
        data, cir = f"{tmp}/{cc}.txt", f"{tmp}/{cc}.cir"
        net = base.replace("Cc  n2 out 1p", f"Cc  n2 out {cc}")
        open(cir, "w").write(net + f".control\ntran 1n 400n\nwrdata {data} v(out)\n.endc\n.end\n")
        subprocess.run(["ngspice", "-b", cir], capture_output=True, check=True)
        t, v = np.loadtxt(data, unpack=True)
        ax.plot(t * 1e9, v * 1e3, label=f"Cc = {cc}F")
ax.set(title="Column amplifier output after the inputs switch on",
       xlabel="time (ns)", ylabel="output (mV)", xlim=(80, 300))
ax.legend()
save(fig, "settling")

# 4. Freezing of gait
fig, ax = plt.subplots(2, 1, figsize=(10, 7))
p = np.arange(1, 11)
sens = [1.0, .461, .968, np.nan, .801, .220, .915, .631, .729, np.nan]
spec = [.378, .975, .750, .937, .813, .984, .673, .434, .948, .984]
ax[0].bar(p - .2, sens, .4, label="sensitivity")
ax[0].bar(p + .2, spec, .4, label="specificity")
for i in (4, 10):
    ax[0].text(i - .2, .03, "no freeze", rotation=90, ha="center", va="bottom", fontsize=8)
ax[0].set(title="Float model, tested on each unseen patient", xlabel="patient",
          xticks=p, ylim=(0, 1.25))
ax[0].legend(ncol=2, loc="upper center")
s = [0, 10, 20, 30]
ax[1].plot(s, [.730, .726, .711, .686], marker="o", label="float")
ax[1].plot(s, [.731, .726, .710, .685], marker="x", ls="--", label="two powers of 2")
ax[1].plot(s, [.679, .677, .659, .641], marker="s", label="one power of 2")
ax[1].set(title="Crossbar with programming variation (8 patients)",
          xlabel="sigma (%)", ylabel="balanced accuracy", xticks=s)
ax[1].legend()
save(fig, "freezing_of_gait")
print("Figures written to", OUT)
