"""Entropy-confound chart for the slide deck (paper §5.6 / Table tab:temp).

Visualizes the central methodological finding: under temperature sampling, every
model's output entropy sits far below the gold GlobalOpinionQA distribution
(1.38 bits), so KS is dominated by the entropy gap rather than by cultural
alignment. Output: reports/presentation/fig_entropy_confound.png
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports/presentation/fig_entropy_confound.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

# Table tab:temp (temperature 0.7, n=150, Korean target)
models = ["Vanilla-3B", "Vanilla-7B", "Cultural-KR\n(3B)", "Cultural-KR\n(7B)"]
ks      = [0.566, 0.576, 0.537, 0.458]
entropy = [0.157, 0.144, 0.379, 0.429]
mode    = [0.380, 0.427, 0.440, 0.547]
GOLD_H = 1.38

x = np.arange(len(models))
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4))

# Left: output entropy vs gold (the confound)
bars = ax1.bar(x, entropy, color="#4C78A8", width=0.6)
ax1.axhline(GOLD_H, ls="--", lw=2, color="#E45756")
ax1.text(len(models) - 0.5, GOLD_H + 0.04, f"gold = {GOLD_H} bits",
         ha="right", color="#E45756", fontsize=10, fontweight="bold")
ax1.set_xticks(x); ax1.set_xticklabels(models, fontsize=9)
ax1.set_ylabel("Output entropy (bits)")
ax1.set_ylim(0, 1.55)
ax1.set_title("Every model is far below gold entropy\n(KS is dominated by this gap)",
              fontsize=10)
for b, v in zip(bars, entropy):
    ax1.text(b.get_x() + b.get_width()/2, v + 0.03, f"{v:.2f}",
             ha="center", fontsize=9)

# Right: KS (entropy-sensitive) vs mode-match (entropy-free)
w = 0.38
ax2.bar(x - w/2, ks, w, label="KS (lower=better)", color="#72B7B2")
ax2.bar(x + w/2, mode, w, label="Mode-match acc. (higher=better)", color="#F58518")
ax2.set_xticks(x); ax2.set_xticklabels(models, fontsize=9)
ax2.set_ylabel("Score")
ax2.set_ylim(0, 0.75)
ax2.set_title("KS ranks track entropy; entropy-free\nmode-match gap is not significant",
              fontsize=10)
ax2.legend(fontsize=8, loc="upper right")
for i in range(len(models)):
    ax2.text(x[i] - w/2, ks[i] + 0.01, f"{ks[i]:.3f}", ha="center", fontsize=8)
    ax2.text(x[i] + w/2, mode[i] + 0.01, f"{mode[i]:.3f}", ha="center", fontsize=8)

plt.tight_layout()
plt.savefig(OUT, bbox_inches="tight", dpi=200)
print(f"wrote {OUT}")
