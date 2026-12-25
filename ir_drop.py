import subprocess, re
import numpy as np

def spice_currents(G, V, r_wire):
    n = len(V)
    lines = ["* crossbar with wire resistance"]
    for i in range(n):                        # row wires
        lines.append(f"Vin{i} in{i} 0 {V[i]}")
        prev = f"in{i}"
        for j in range(n):
            lines.append(f"Rr{i}_{j} {prev} r{i}_{j} {r_wire}")
            lines.append(f"Rc{i}_{j} r{i}_{j} c{i}_{j} {1/G[i,j]}")
            prev = f"r{i}_{j}"
    for j in range(n):                        # column wires
        for i in range(n):
            nxt = f"c{i+1}_{j}" if i < n - 1 else f"end{j}"
            lines.append(f"Rv{i}_{j} c{i}_{j} {nxt} {r_wire}")
        lines.append(f"Vs{j} end{j} 0 0")
    lines += [".control", "set numdgt=10", "op"]
    lines += [f"print i(Vs{j})" for j in range(n)]
    lines += [".endc", ".end"]
    open("/tmp/ir.cir", "w").write("\n".join(lines))
    out = subprocess.run(["ngspice", "-b", "/tmp/ir.cir"],
                         capture_output=True, text=True).stdout
    return np.array([float(x) for x in re.findall(r"i\(vs\d+\) = (\S+)", out)])

print("size  mean error (%)   (2 ohm per wire segment)")
for n in [4, 8, 16, 32, 64]:
    rng = np.random.default_rng(1)
    errors = []
    for trial in range(5):
        G = rng.uniform(1e-6, 100e-6, (n, n))
        V = rng.uniform(0, 0.2, n)
        ideal = V @ G
        real = spice_currents(G, V, 2)
        errors.append(np.mean(np.abs(real - ideal) / ideal))
    print(f"{n:4d}  {100 * np.mean(errors):.3f}")
