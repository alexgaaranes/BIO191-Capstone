#!/usr/bin/env python3
"""Draw the Methods workflow flowchart (figures/workflow_flowchart.png + .svg).

Boxes are coloured by data type: nanopore (green), Illumina (blue), hybrid (purple),
quality control (grey), identification and annotation (orange). Tool versions and key
settings are those recorded in report/tables/tool_versions.tsv and PROJECT_LOG.md.

usage: make_flowchart.py <out_prefix>      e.g. figures/workflow_flowchart
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

out = Path(sys.argv[1] if len(sys.argv) > 1 else "figures/workflow_flowchart")
C = {  # fill, edge
    "ont": ("#e3f2e6", "#2e7d4f"), "ill": ("#e2ecf8", "#2d5aa8"), "hyb": ("#efe6f6", "#6a3d9a"),
    "qc": ("#eef0f0", "#5b6b68"), "ann": ("#fbeedd", "#b3651d"), "out": ("#ffffff", "#15211f"),
}

fig, ax = plt.subplots(figsize=(13, 15.5))
ax.set_xlim(0, 100); ax.set_ylim(0, 124); ax.axis("off")
boxes = {}


def box(key, x, y, w, h, title, body, kind):
    fc, ec = C[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=10.5, fontweight="bold", color=ec)
    ax.text(x + w / 2, y + h - 4.6, body, ha="center", va="top", fontsize=8.6, color="#15211f", linespacing=1.35)
    boxes[key] = (x, y, w, h)


def arrow(a, b, side_a="b", side_b="t", dx_a=0, dx_b=0, color="#5b6b68", ls="-"):
    xa, ya, wa, ha = boxes[a]; xb, yb, wb, hb = boxes[b]
    pa = {"b": (xa + wa / 2 + dx_a, ya - 0.4), "r": (xa + wa + 0.4, ya + ha / 2), "l": (xa - 0.4, ya + ha / 2)}[side_a]
    pb = {"t": (xb + wb / 2 + dx_b, yb + hb + 0.4), "l": (xb - 0.4, yb + hb / 2), "r": (xb + wb + 0.4, yb + hb / 2)}[side_b]
    ax.annotate("", xy=pb, xytext=pa, arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4, ls=ls, shrinkA=0, shrinkB=0))


def band(y, label):
    ax.text(0.5, y, label, rotation=90, ha="left", va="center", fontsize=9, color="#5b6b68", fontweight="bold")


ax.text(50, 123, "Workflow: Ralstonia solanacearum VH59KT_2 (strain Bud11)", ha="center", va="top", fontsize=14, fontweight="bold")

# 1. Input reads
band(112, "INPUT")
box("ont", 6, 106, 40, 11, "Oxford Nanopore reads", "R10.4.1, Dorado SUP v4.3.0\n31,620 reads · 325.4 Mb · N50 20.7 kb · Q21", "ont")
box("ill", 54, 106, 40, 11, "Illumina reads", "2 × 151 bp paired-end\n13.9 M reads · 2.10 Gb", "ill")

# 2. Read QC
band(97, "READ QC")
box("ontqc", 6, 91, 40, 11, "NanoPlot 1.48 → Filtlong 0.3.1", "--min_length 1000 --keep_percent 95\n21,668 reads · 309 Mb (≈55×)", "ont")
box("illqc", 54, 91, 40, 11, "FastQC 0.13 → fastp 1.4.0", "--detect_adapter_for_pe --length_required 50\n13.74 M reads · 2.06 Gb (≈368×)", "ill")
arrow("ont", "ontqc"); arrow("ill", "illqc")

# 3. Assembly pipelines
band(77, "ASSEMBLY")
box("p1", 3, 70, 22, 13, "P1 · long reads", "Flye 2.9.7 --nano-hq\n↓\nMedaka 2.3.0 --bacteria\n4 contigs", "ont")
box("p2", 27, 70, 22, 13, "P2 · long-read-first hybrid", "P1 assembly\n↓ BWA 0.7.19 mem -a (per mate)\nPolypolish 0.7.1\n4 contigs · 12 bases fixed", "hyb")
box("p3", 51, 70, 22, 13, "P3 · short reads", "SPAdes 4.3.0 --isolate\n77 contigs ≥ 1 kb\nN50 146 kb", "ill")
box("p4", 75, 70, 22, 13, "P4 · short-read-first hybrid", "Unicycler 0.5.1\nIllumina graph + ONT bridges\n7 contigs", "hyb")
arrow("ontqc", "p1", dx_a=-8)
arrow("p1", "p2", side_a="r", side_b="l")
arrow("illqc", "p2", side_a="b", dx_a=-14, dx_b=4, color=C["ill"][1])
arrow("illqc", "p3", dx_a=-2)
arrow("illqc", "p4", dx_a=10, color=C["ill"][1])
arrow("ontqc", "p4", dx_a=14, dx_b=-6, color=C["ont"][1], ls="--")

# 4. Assembly QC
band(56, "ASSEMBLY QC")
box("qc", 14, 52, 72, 9, "Quality comparison of P1–P4",
    "QUAST 5.3.0 (-r type strain NCPPB 325) · BUSCO 5.8.3 (burkholderiaceae_odb12) · CheckM2 1.1.0\n"
    "→ heatmap · final assembly = P2 (4 contigs, 5,592,705 bp, 66.65% GC)", "qc")
for p in ("p1", "p2", "p3", "p4"):
    arrow(p, "qc")

# 5. Identification and annotation
band(37, "ID + ANNOTATION")
box("id", 3, 30, 30, 14, "Species identification", "PubMLST rMLST (web)\nANI (skani 0.4.0) vs type strains\nMiGA TypeMat (site unavailable)\n→ R. solanacearum (96.17% ANI)", "ann")
box("bakta", 35, 30, 30, 14, "Genome annotation", "Bakta 1.12.2 web (DB v6.0 full)\nRASTk on BV-BRC\nCDS · tRNA · rRNA · ncRNA\nCOG · GO · KEGG · EC", "ann")
box("genes", 67, 30, 30, 14, "Gene searches", "AMRFinderPlus 3.12.8 --plus\nABRicate 1.4.0 (VFDB, CARD)\nmlst 2.35.0\nvirulence-system keyword search", "ann")
arrow("qc", "id", dx_a=-22); arrow("qc", "bakta"); arrow("bakta", "genes", side_a="r", side_b="l")

# 6. Outputs
band(16, "OUTPUTS")
box("outputs", 10, 8, 80, 11, "Deliverables",
    "Annotated genome (GFF3, GenBank) · feature summary · functional annotation table · COG counts\n"
    "Figures: QC heatmap, assembly graphs, circular genome map · tables of read QC, ANI, virulence systems\n"
    "Report (PDF) · GitHub Pages site · every command logged in logs/RUN_JOURNAL.md", "out")
arrow("id", "outputs", dx_b=-25); arrow("bakta", "outputs"); arrow("genes", "outputs", dx_b=25)

# Legend
for i, (k, lab) in enumerate([("ont", "Nanopore"), ("ill", "Illumina"), ("hyb", "Hybrid"), ("qc", "Quality control"), ("ann", "Identification / annotation")]):
    x = 8 + i * 18
    ax.add_patch(FancyBboxPatch((x, 1.2), 2.4, 1.6, boxstyle="round,pad=0.2", fc=C[k][0], ec=C[k][1], lw=1.2))
    ax.text(x + 3.4, 2, lab, va="center", fontsize=9)

out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out.with_suffix(".png"), dpi=200, bbox_inches="tight")
fig.savefig(out.with_suffix(".svg"), bbox_inches="tight")
print("Wrote", out.with_suffix(".png"), "and", out.with_suffix(".svg"))
