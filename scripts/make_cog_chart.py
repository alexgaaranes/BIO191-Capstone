#!/usr/bin/env python3
"""Horizontal bar chart of CDS per COG functional category (from summarize_annotation.py output).

usage: make_cog_chart.py <cog_category_counts.tsv> <out.png>
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

src, out = sys.argv[1], sys.argv[2]
d = pd.read_csv(src, sep="\t").sort_values("CDS")
fig, ax = plt.subplots(figsize=(9, 0.32 * len(d) + 1.4))
bars = ax.barh([f"{c}  {n}" for c, n in zip(d["COG"], d["Category"])], d["CDS"], color="#0e6b63", height=0.7)
for b, v in zip(bars, d["CDS"]):
    ax.text(b.get_width() + max(d["CDS"]) * 0.01, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=8)
ax.set_xlabel("CDS (a gene can carry more than one category)")
ax.set_title("COG functional categories – R. solanacearum VH59KT_2 (Bakta)", fontsize=11)
ax.spines[["top", "right"]].set_visible(False)
ax.tick_params(axis="y", labelsize=8.5)
ax.set_xlim(0, max(d["CDS"]) * 1.1)
fig.tight_layout()
fig.savefig(out, dpi=200)
print("Wrote", out)
