#!/usr/bin/env python3
"""Circular genome map, one panel per replicon, from the Bakta GenBank (.gbff) file.
Rings (outside -> in): forward CDS, reverse CDS, rRNA/tRNA, GC content, GC skew.

usage: genome_map.py <bakta.gbff> <out.png>
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from Bio import SeqIO
from pycirclize import Circos

gbff, out = Path(sys.argv[1]), Path(sys.argv[2])
records = list(SeqIO.parse(gbff, "genbank"))
records = [r for r in records if len(r.seq) >= 10_000] or records  # skip tiny contigs in a draft


def gc_tracks(seq, win, step):
    seq = str(seq).upper()
    pos, gc, skew = [], [], []
    for i in range(0, len(seq) - win + 1, step):
        w = seq[i:i + win]
        g, c = w.count("G"), w.count("C")
        pos.append(i + win / 2); gc.append((g + c) / win); skew.append((g - c) / (g + c) if g + c else 0)
    return np.array(pos), np.array(gc), np.array(skew)


ncol = min(len(records), 3)
nrow = int(np.ceil(len(records) / ncol))
fig = plt.figure(figsize=(6.5 * ncol, 6.8 * nrow))
for idx, rec in enumerate(records):
    size = len(rec.seq)
    circos = Circos({rec.id: size})
    sector = circos.sectors[0]
    win = max(size // 500, 1000)
    sector.text(f"{rec.id}\n{size:,} bp", r=0, size=11)

    outer = sector.add_track((98, 100))
    outer.axis(fc="black")
    ticks = int(10 ** np.floor(np.log10(size / 4)))
    outer.xticks_by_interval(ticks, label_formatter=lambda v: f"{v / 1e6:.1f} Mb" if size > 2e6 else f"{v / 1e3:.0f} kb",
                             label_size=7, label_orientation="vertical")

    cds = [f for f in rec.features if f.type == "CDS"]
    rna = [f for f in rec.features if f.type in ("rRNA", "tRNA")]
    fwd = sector.add_track((88, 96)); fwd.genomic_features([f for f in cds if f.location.strand == 1], fc="#1f77b4")
    rev = sector.add_track((79, 87)); rev.genomic_features([f for f in cds if f.location.strand == -1], fc="#ff7f0e")
    rt = sector.add_track((72, 78))
    rt.genomic_features([f for f in rna if f.type == "rRNA"], fc="#d62728")
    rt.genomic_features([f for f in rna if f.type == "tRNA"], fc="#2ca02c")

    pos, gc, skew = gc_tracks(rec.seq, win, win // 2)
    gtrack = sector.add_track((55, 70))
    gtrack.fill_between(pos, gc - gc.mean(), 0, vmin=-np.abs(gc - gc.mean()).max(),
                        vmax=np.abs(gc - gc.mean()).max(), fc="#555555", lw=0)
    strack = sector.add_track((38, 53))
    lim = np.abs(skew).max() or 1
    strack.fill_between(pos, np.where(skew > 0, skew, 0), 0, vmin=-lim, vmax=lim, fc="#2ca02c", lw=0)
    strack.fill_between(pos, np.where(skew < 0, skew, 0), 0, vmin=-lim, vmax=lim, fc="#9467bd", lw=0)

    ax = fig.add_subplot(nrow, ncol, idx + 1, polar=True)
    circos.plotfig(ax=ax)

handles = [plt.Line2D([], [], color=c, lw=6, label=l) for c, l in [
    ("#1f77b4", "CDS (+ strand)"), ("#ff7f0e", "CDS (− strand)"), ("#d62728", "rRNA"), ("#2ca02c", "tRNA"),
    ("#555555", "GC content (deviation)"), ("#2ca02c", "GC skew +"), ("#9467bd", "GC skew −")]]
fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=9, frameon=False)
fig.suptitle(f"Genome map – {gbff.stem}", fontsize=13)
fig.tight_layout(rect=(0, 0.06, 1, 0.97))
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, dpi=300)
print("Wrote", out)
