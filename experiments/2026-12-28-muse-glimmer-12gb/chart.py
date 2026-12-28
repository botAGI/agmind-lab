#!/usr/bin/env python3
"""The picture of the report, drawn from raw/ladder.  python3 chart.py   (needs matplotlib)"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
BG, INK, INK2, MUTED, GRID = "#0a100c", "#f4ead2", "#c9c5b4", "#8a8f86", "#1f2a22"
LINES = (("iq2-f16", "#338ced", "IQ2_XS", "2.5 bits, ordinary cache", (8192, 32768, 65536, 131072, 229376)),
         ("iq3-f16", "#00a888", "IQ3_XXS", "3 bits, ordinary cache", (8192, 32768, 65536, 114688)),
         ("iq3-q8", "#e76624", "IQ3_XXS", "3 bits, 8-bit cache", (65536, 131072, 188416)))
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "text.color": INK, "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG})

fig, ax = plt.subplots(figsize=(12, 6.75), dpi=100)
fig.subplots_adjust(left=0.065, right=0.80, top=0.76, bottom=0.155)
for name, color, label, sub, windows in LINES:
    pts = []
    for n in windows:
        q = {x["name"]: x for x in json.loads((HERE / f"raw/ladder/{name}-{n}/step.json").read_text(encoding="utf-8"))["requests"]}
        pts.append((q["needle"]["timings"]["prompt_n"] / 1000, q["retelling"]["timings"]["predicted_per_second"]))
    x, y = zip(*pts)
    ax.plot(x, y, color=color, lw=2.6, zorder=3, solid_capstyle="round")
    ax.plot(x, y, "o", ms=10, color=color, mec=BG, mew=2, zorder=4)
    ax.annotate(f"{y[-1]:.0f}", (x[-1], y[-1]), xytext=(0, -27 if name == "iq3-f16" else 13), textcoords="offset points", ha="center", fontsize=17, fontweight="bold", color=INK)
    print(label, sub, [(round(a, 1), round(b, 1)) for a, b in pts])
    ends = {"iq2-f16": (238, 34.9), "iq3-f16": (117, 33.6), "iq3-q8": (192, 21.4)}[name]
    ax.text(ends[0], ends[1], label, fontsize=17, fontweight="bold", color=INK, va="center", clip_on=False, zorder=2, bbox={"facecolor": BG, "edgecolor": "none", "pad": 0.5})
    ax.text(ends[0], ends[1] - 3.0, sub, fontsize=14, color=INK2, va="center", clip_on=False, zorder=2, bbox={"facecolor": BG, "edgecolor": "none", "pad": 0.5})
ax.set_xlim(0, 232)
ax.set_ylim(0, 45)
ax.set_xticks([0, 50, 100, 150, 200], ["0", "50", "100", "150", "200 thousand"], fontsize=15, color=INK2)
ax.set_yticks([0, 10, 20, 30, 40], ["0", "10", "20", "30", "40"], fontsize=15, color=INK2)
ax.grid(axis="y", color=GRID, lw=1, zorder=0)
ax.tick_params(length=0, pad=8)
for s in ax.spines.values():
    s.set_visible(False)
fig.text(0.04, 0.955, "A longer text: change the file, not the cache", fontsize=27, fontweight="bold", va="top")
fig.text(0.04, 0.865, "Tokens a second while it retells a novel, by the length of the request in tokens", fontsize=16, color=INK2, va="top")
fig.text(0.04, 0.035, "Muse Glimmer 1.5 30B, RTX 5070 Ti Laptop with 12 GB, llama.cpp b13747, 28 December 2026. AGmind", fontsize=13, color=MUTED, va="bottom")
fig.savefig(HERE / "speed.png", dpi=100)
