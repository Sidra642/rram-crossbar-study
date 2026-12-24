def column_currents(G, V):
    rows = len(G)
    cols = len(G[0])
    I = [0.0] * cols
    for j in range(cols):
        for i in range(rows):
            I[j] += G[i][j] * V[i]   # Ohm's law per cell and KCL
    return I


G = [[1, 2, 3],
     [2, 1, 2],
     [3, 2, 1]]
V = [0.1, 0.2, 0.3]

print(column_currents(G, V))
