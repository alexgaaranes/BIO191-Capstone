#!/usr/bin/env python3
"""Collect QUAST, BUSCO, CheckM2 (and skani) results for all pipelines into one table and
draw the pipeline QC comparison heatmap.

usage: compare_assemblies.py <qc_compare_dir> <out_table.tsv> <out_heatmap.png>
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

qc_dir, out_tsv, out_png = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ORDER = ["p1_flye_medaka", "p2_flye_polypolish", "p3_spades", "p4_unicycler",
         # optional extras (INCLUDE_EXTRAS=1 in 06_assembly_qc.sh)
         "p1_flye_draft", "p1b_flye_raw_medaka", "p1c_integrated_medaka", "p2c_integrated_polypolish"]

# metric name -> (source column, higher_is_better)
QUAST_METRICS = {
    "Contigs": ("# contigs", False),
    "Contigs >= 1 kb": ("# contigs (>= 1000 bp)", False),
    "Total length (bp)": ("Total length", None),
    "Largest contig (bp)": ("Largest contig", True),
    "N50 (bp)": ("N50", True),
    "L50": ("L50", False),
    "GC (%)": ("GC (%)", None),
    "N's per 100 kbp": ("# N's per 100 kbp", False),
    "Misassemblies": ("# misassemblies", False),
    "Mismatches per 100 kbp": ("# mismatches per 100 kbp", False),
    "Indels per 100 kbp": ("# indels per 100 kbp", False),
    "Genome fraction (%)": ("Genome fraction (%)", True),
}
direction = {k: v[1] for k, v in QUAST_METRICS.items()}
rows = {}

# --- QUAST ---------------------------------------------------------------
q = qc_dir / "quast" / "transposed_report.tsv"
if q.exists():
    qt = pd.read_csv(q, sep="\t").set_index("Assembly")
    for name, (col, _) in QUAST_METRICS.items():
        if col in qt.columns:
            rows[name] = pd.to_numeric(qt[col], errors="coerce")

# --- BUSCO ---------------------------------------------------------------
# With --auto-lineage-prok BUSCO writes a generic (domain, e.g. bacteria_odb12) and a specific
# (placed lineage) summary. Both are shown, labelled with the lineage name, because a wrong
# placement makes the specific score look low even for a complete genome.
SUMMARY = re.compile(r"C:([\d.]+)%\[S:([\d.]+)%,D:([\d.]+)%\],F:([\d.]+)%,M:([\d.]+)%,n:(\d+)")
busco = {"generic": {}, "specific": {}}
lineages = {"generic": set(), "specific": set()}
for asm_dir in sorted((qc_dir / "busco").glob("*")) if (qc_dir / "busco").exists() else []:
    for kind in ("generic", "specific"):
        files = sorted(asm_dir.glob(f"short_summary.{kind}.*.txt"))
        if kind == "specific" and not files:   # a run with a fixed -l lineage has no prefix
            files = [f for f in sorted(asm_dir.glob("short_summary*.txt")) if ".generic." not in f.name]
        if not files:
            continue
        text = files[0].read_text()
        m = SUMMARY.search(text)
        lin = re.search(r"lineage dataset is: (\S+)", text)
        if m:
            busco[kind][asm_dir.name] = dict(zip(["C", "S", "D", "F", "M", "n"], map(float, m.groups())))
            lineages[kind].add(lin.group(1) if lin else "?")
for kind, label in (("generic", "domain"), ("specific", "placed")):
    if not busco[kind]:
        continue
    b = pd.DataFrame(busco[kind]).T
    lin = "/".join(sorted(lineages[kind]))
    for col, name, hib in (("C", "complete", True), ("D", "duplicated", False), ("F", "fragmented", False), ("M", "missing", False)):
        if kind == "generic" and col in ("D", "F"):
            continue  # keep the generic block short: complete + missing
        key = f"BUSCO {lin} {name} (%)"
        rows[key] = b[col].astype(float); direction[key] = hib
    print(f"BUSCO {label} lineage: {lin}")

# --- CheckM2 -------------------------------------------------------------
ck = qc_dir / "checkm2" / "quality_report.tsv"
if ck.exists():
    c = pd.read_csv(ck, sep="\t").set_index("Name")
    rows["CheckM2 completeness (%)"] = c["Completeness"]; direction["CheckM2 completeness (%)"] = True
    rows["CheckM2 contamination (%)"] = c["Contamination"]; direction["CheckM2 contamination (%)"] = False
    if "Coding_Density" in c:
        rows["Coding density"] = c["Coding_Density"]; direction["Coding density"] = True

# --- skani ANI vs reference ----------------------------------------------
sk = qc_dir / "skani_vs_ref.tsv"
if sk.exists() and sk.stat().st_size:
    s = pd.read_csv(sk, sep="\t")
    s["asm"] = s["Query_file"].map(lambda p: Path(p).stem)
    rows["ANI vs reference (%)"] = s.set_index("asm")["ANI"]; direction["ANI vs reference (%)"] = True

if not rows:
    sys.exit("No QC results found yet in " + str(qc_dir))

table = pd.DataFrame(rows).T
table = table[[c for c in ORDER if c in table.columns]]
table = table.dropna(how="all")
out_tsv.parent.mkdir(parents=True, exist_ok=True)
table.to_csv(out_tsv, sep="\t", float_format="%.4g")
print(table.to_string())

# --- Heatmap: colour = how good each pipeline is on that row (green best, red worst) --------
score = pd.DataFrame(np.nan, index=table.index, columns=table.columns)
for metric in table.index:
    vals = table.loc[metric].astype(float)
    hib = direction.get(metric)
    if hib is None or vals.nunique() <= 1:
        continue  # neutral rows (length, GC) or ties stay grey
    rng = vals.max() - vals.min()
    # Treat trivial spreads as ties so colour never exaggerates noise:
    # < 0.5 percentage points for % metrics, < 1% of the mean otherwise.
    tol = 0.5 if "(%)" in metric else 0.01 * abs(vals.mean())
    if rng < tol:
        continue
    s = (vals - vals.min()) / rng
    score.loc[metric] = s if hib else 1 - s

fig, ax = plt.subplots(figsize=(1.9 * len(table.columns) + 3, 0.42 * len(table.index) + 1.6))
cmap = matplotlib.colormaps["RdYlGn"].copy(); cmap.set_bad("#e6e6e6")
ax.imshow(np.ma.masked_invalid(score.values.astype(float)), cmap=cmap, vmin=0, vmax=1, aspect="auto")
for i, metric in enumerate(table.index):
    for j, asm in enumerate(table.columns):
        v = table.loc[metric, asm]
        if pd.isna(v):
            txt = "–"
        elif abs(v) >= 10000:
            txt = f"{v:,.0f}"
        elif float(v).is_integer():
            txt = f"{int(v)}"
        else:
            txt = f"{v:.2f}"
        ax.text(j, i, txt, ha="center", va="center", fontsize=8)
ax.set_xticks(range(len(table.columns)), [c.replace("_", "\n", 1) for c in table.columns], fontsize=9)
ax.set_yticks(range(len(table.index)), table.index, fontsize=9)
ax.set_xticks(np.arange(-.5, len(table.columns)), minor=True)
ax.set_yticks(np.arange(-.5, len(table.index)), minor=True)
ax.grid(which="minor", color="white", linewidth=1.5); ax.tick_params(which="minor", length=0)
ax.set_title("Assembly QC comparison – VH59KT_2 (Bud11)\n"
             "colour: best (green) to worst (red) per row; grey = neutral or tied\n(ties: spread < 0.5 percentage points for % rows, < 1% otherwise)", fontsize=10)
fig.tight_layout()
out_png.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out_png, dpi=300)
print("Wrote", out_tsv, "and", out_png)
