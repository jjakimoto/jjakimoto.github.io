# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib==3.10.7", "numpy==2.3.4"]
# ///
"""Reproduce the figure and table: uv run plot.py"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

CURVATURES = np.array([1.0, 10.0])
START = np.array([1.0, 1.0])
STEPS = 50
# learning rate -> line color
RUNS = {0.01: "#257de0", 0.18: "#f47230", 0.21: "#00b894"}

plt.rcParams.update({"svg.hashsalt": "gradient-descent", "font.size": 11})


def loss(w):
    return 0.5 * np.sum(CURVATURES * w**2)


def gradient_descent(learning_rate):
    w = START.copy()
    losses = [loss(w)]
    for _ in range(STEPS):
        w = w - learning_rate * CURVATURES * w
        losses.append(loss(w))
    return losses


fig, ax = plt.subplots(figsize=(7.2, 4.2), layout="constrained")
for learning_rate, color in RUNS.items():
    losses = gradient_descent(learning_rate)
    print(f"eta={learning_rate}: start {losses[0]:.2f}, after {STEPS} steps {losses[-1]:.3g}")
    ax.plot(losses, color=color, linewidth=2, solid_capstyle="round")
    ax.plot(STEPS, losses[-1], "o", color=color, markersize=8, markeredgecolor="white", markeredgewidth=2, clip_on=False, zorder=3)
    ax.annotate(f"η = {learning_rate}", (STEPS, losses[-1]), xytext=(9, 0),
                textcoords="offset points", va="center", color="#191919")

ax.set_yscale("log")
ax.set_xlim(0, STEPS)
ax.set_xlabel("Step", color="#666666")
ax.set_ylabel("Loss (log scale)", color="#666666")
ax.tick_params(colors="#666666", length=0, which="both")
ax.grid(color="#e6e6e6", linewidth=1)
ax.set_axisbelow(True)
ax.spines[:].set_visible(False)
fig.savefig(Path(__file__).with_name("loss.svg"), metadata={"Date": None})
