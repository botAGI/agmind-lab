"""Pictures of the article, drawn from results/*.jsonl.  python3 chart.py RESULTS OUT_DIR   (needs matplotlib)"""
import json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
D, OUT = sys.argv[1], sys.argv[2]
BG, INK, INK2, MUTED, EMPTY, CUT, DONE = "#0a100c", "#f4ead2", "#c9c5b4", "#8a8f86", "#d95926", "#8a8f86", "#7be3a7"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "text.color": INK, "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG})
load = lambda n: [json.loads(l) for l in open(os.path.join(D, n + ".jsonl"), encoding="utf-8", newline="\n")]
LIMITS = (512, 1024, 2048, 3072, 4096)
PANELS = (("Qwen3-4B", "qwen3-4b-full-8192"), ("Qwen4-35B-A3B", "qwen4-35b-noroom-full-8192"))

def outcomes(rows, b):
    empty = sum(r["reasoning_tokens"] >= b for r in rows); over = sum(r["completion_tokens"] > b for r in rows)
    return len(rows) - max(over, empty), max(over - empty, 0), empty

fig, axes = plt.subplots(1, 2, figsize=(12, 7.6), dpi=100, sharey=True); fig.subplots_adjust(left=0.05, right=0.97, top=0.735, bottom=0.135, wspace=0.10)
for ax, (title, name) in zip(axes, PANELS):
    rows = load(name)
    for i, b in enumerate(LIMITS):
        y = 0
        for v, c in zip(outcomes(rows, b), (DONE, CUT, EMPTY)):
            if not v: continue
            ax.bar(i, v, 0.68, bottom=y, color=c, edgecolor=BG, linewidth=2.5, zorder=3)
            if v > 3: ax.text(i, y + v / 2, str(v), ha="center", va="center", fontsize=17, fontweight="bold", color=BG, zorder=4)
            else: ax.text(i + 0.38, y + v / 2 + (0.5 if c == EMPTY else -0.2), str(v), ha="left", va="center", fontsize=14, fontweight="bold", color=c if c != DONE else INK2, zorder=4)  # too thin for a number inside
            y += v
    ax.set_xticks(range(len(LIMITS)), [f"{b:,}" for b in LIMITS], fontsize=16, color=INK2); ax.set_yticks([]); ax.tick_params(length=0, pad=8)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_title(title, fontsize=19, fontweight="bold", loc="left", color=INK, pad=12, x=0.02)
    print(title, {b: outcomes(rows, b) for b in LIMITS}, "| longest reply", max(r["completion_tokens"] for r in rows))
fig.text(0.057, 0.96, "What happens to 48 requests at each max_tokens", fontsize=27, fontweight="bold", va="top")
x = 0.057
for c, t, w in ((DONE, "whole answer", 0.165), (CUT, "cut in the middle", 0.19), (EMPTY, "HTTP 200, empty answer", 0.2)):
    fig.patches.append(Rectangle((x, 0.833), 0.0165, 0.026, transform=fig.transFigure, color=c)); fig.text(x + 0.024, 0.8455, t, fontsize=17, color=INK2, va="center"); x += w
fig.text(0.057, 0.035, "max_tokens. Read off one run per model with a limit of 8,192: 16 everyday requests, three tries each. AGmind, December 2026", fontsize=13, color=MUTED, va="bottom")
fig.savefig(os.path.join(OUT, "outcomes.png"), dpi=100); plt.close(fig)

e = json.load(open(os.path.join(D, "empty-response.json"), encoding="utf-8"))["response"]; u = e["usage"]["completion_tokens"]; c = e["choices"][0]
assert c["finish_reason"] == "length" and not (c["message"].get("content") or "").strip(), "the saved reply is not an empty one"
fig = plt.figure(figsize=(10, 4.2), dpi=200); mono = ["Menlo", "DejaVu Sans Mono"]; R = fig.canvas.get_renderer()
fig.text(0.07, 0.845, "> Plan a simple three-course dinner for four guests", family=mono, fontsize=16, color=MUTED, va="center")
fig.text(0.07, 0.70, "HTTP 200", family=mono, fontsize=24, color=DONE, va="center")
t = fig.text(0.07, 0.51, '"content":', family=mono, fontsize=46, color=INK2, va="center"); w = fig.text(0, -1, "0", family=mono, fontsize=46).get_window_extent(R).width / fig.bbox.width
fig.text(t.get_window_extent(R).x1 / fig.bbox.width + w, 0.51, '""', family=mono, fontsize=46, fontweight="bold", color=EMPTY, va="center")
fig.patches.append(FancyBboxPatch((0.074, 0.215), 0.852, 0.115, boxstyle="round,pad=0,rounding_size=0.012", transform=fig.transFigure, color="#33503f", mutation_aspect=10 / 4.2))
fig.text(0.095, 0.273, f"thinking: {u:,} of {u:,} tokens", fontsize=19, color=INK, va="center"); fig.text(0.926, 0.125, "answer: 0", fontsize=19, fontweight="bold", color=EMPTY, va="center", ha="right")
fig.text(0.074, 0.125, "agmind.ai", fontsize=15, color=MUTED, va="center")
fig.savefig(os.path.join(OUT, "cover.png"), dpi=200); print("cover", u, "tokens")
