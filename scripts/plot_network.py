"""Draw a solved pipe network: tube width and label show the flux, arrows its direction.

    python scripts/plot_network.py [pipedata.txt] [fluxes.csv] [output.png]

Defaults: data/pipedata.txt, fluxes.csv, docs/figures/network_fluxes.png.
Also prints the mass-balance residual at every node as a check of the solution.
"""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
inp = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "data", "pipedata.txt")
flx = sys.argv[2] if len(sys.argv) > 2 else "fluxes.csv"
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(root, "docs", "figures", "network_fluxes.png")

tokens = open(inp).read().split()
n_nodes, n_tubes = int(tokens[0]), int(tokens[1])
vals = tokens[2:]
nodes = [tuple(float(v) for v in vals[3 * i:3 * i + 3]) for i in range(n_nodes)]           # x, y, Q
off = 3 * n_nodes
tubes = [(int(vals[off + 3 * j]), int(vals[off + 3 * j + 1]), float(vals[off + 3 * j + 2])) for j in range(n_tubes)]
q = [float(r["flux_m3_per_s"]) for r in csv.DictReader(open(flx))]

# Mass balance: inflow through tubes minus outflow must equal the node's prescribed outflow Q
residual = [0.0] * n_nodes
for (a, b, _), qj in zip(tubes, q):          # q > 0 means flow from node a to node b
    residual[a] -= qj
    residual[b] += qj
residual = [r - nodes[i][2] for i, r in enumerate(residual)]
print("max mass-balance residual: %.2e m^3/s" % max(abs(r) for r in residual))

fig, ax = plt.subplots(figsize=(10, 5.6))
qmax = max(abs(v) for v in q)
for j, ((a, b, d), qj) in enumerate(zip(tubes, q)):
    (xa, ya, _), (xb, yb, _) = nodes[a], nodes[b]
    if qj < 0:                                # draw every arrow in the direction of flow
        (xa, ya), (xb, yb) = (xb, yb), (xa, ya)
    ax.annotate("", xy=(xb, yb), xytext=(xa, ya),
                arrowprops=dict(arrowstyle="-|>", lw=1 + 7 * abs(qj) / qmax, color="tab:blue",
                                shrinkA=14, shrinkB=14, mutation_scale=18))
    ax.text((xa + xb) / 2, (ya + yb) / 2, f"{abs(qj):.1f}", fontsize=9, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"))
for i, (x, y, Q) in enumerate(nodes):
    color = "tab:green" if Q < 0 else ("tab:red" if Q > 0 else "0.3")
    ax.plot(x, y, "o", ms=20, color=color, zorder=3)
    ax.text(x, y, str(i), color="white", ha="center", va="center", fontsize=10, weight="bold", zorder=4)
    if Q != 0:
        ax.text(x + 35, y - 40, f"{'in' if Q < 0 else 'out'} {abs(Q):g}", ha="left", va="top", fontsize=10,
                color=color, weight="bold")
ax.set_title("Pipe network: tube fluxes in m³/s (arrow = flow direction, width ∝ |q|)\n"
             "green = inflow node, red = outflow node, all tubes d = 0.5 m")
ax.set_xlabel("x [m]"); ax.set_ylabel("y [m]")
ax.set_aspect("equal"); ax.margins(0.1); ax.grid(alpha=0.2)
fig.tight_layout()
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out, dpi=130)
print("saved", out)
