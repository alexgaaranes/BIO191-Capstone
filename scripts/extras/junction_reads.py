#!/usr/bin/env python3
"""Count long reads supporting each structure of a candidate mobile element.

Reads are mapped (minimap2 PAF, primary + supplementary) to the "integrated" model, a
chromosome that contains the element between coordinates L and R. Each read is put in
one or more classes:

  integrated_L / integrated_R  one alignment runs straight through that border with
                               >= ANCHOR bp on both sides (element inside the chromosome)
  empty_site                   one segment ends at L and the next part of the read
                               continues from R (chromosome WITHOUT the element)
  circle                       one segment ends at R and the next part of the read
                               continues from L (element as a free circle)
  background                   a read spanning a control point far from the element
                               (expected spanning count for a single-copy locus)

usage: junction_reads.py <reads_vs_integrated.paf> <L> <R> <out.tsv> [control_pos]
"""
import sys
from collections import defaultdict

paf, L, R, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
CONTROL = int(sys.argv[5]) if len(sys.argv) > 5 else 2_500_000
ANCHOR = 2000          # bp of alignment required on each side of a border
WIN = 3000             # how close a segment end must be to a border
QGAP = 3000            # allowed gap/overlap between consecutive read segments
MINQ = 20              # mapping quality for a segment to count

segs = defaultdict(list)
with open(paf) as fh:
    for line in fh:
        f = line.split("\t")
        if int(f[11]) < MINQ:
            continue
        segs[f[0]].append(dict(qs=int(f[2]), qe=int(f[3]), strand=f[4], ts=int(f[7]), te=int(f[8])))


def spans(s, pos, left, right):
    return s["ts"] <= pos - left and s["te"] >= pos + right


def joined(a, b):
    """True if segment a's reference end continues into segment b's reference start along the read."""
    if a["strand"] != b["strand"]:
        return False
    if a["strand"] == "+":
        return abs(b["qs"] - a["qe"]) <= QGAP
    return abs(a["qs"] - b["qe"]) <= QGAP  # reverse strand: read order is flipped


counts = defaultdict(set)
for read, ss in segs.items():
    for s in ss:
        if spans(s, L, ANCHOR, ANCHOR):
            counts["integrated_L"].add(read)
        if spans(s, R, ANCHOR, ANCHOR):
            counts["integrated_R"].add(read)
        if spans(s, CONTROL, ANCHOR, ANCHOR):
            counts["background"].add(read)
    for a in ss:
        for b in ss:
            if a is b:
                continue
            a_end_at = lambda p: abs(a["te"] - p) <= WIN and a["te"] - a["ts"] >= ANCHOR
            b_start_at = lambda p: abs(b["ts"] - p) <= WIN and b["te"] - b["ts"] >= ANCHOR
            if a_end_at(L) and b_start_at(R) and joined(a, b):
                counts["empty_site"].add(read)
            if a_end_at(R) and b_start_at(L) and joined(a, b):
                counts["circle"].add(read)

order = ["integrated_L", "integrated_R", "empty_site", "circle", "background"]
with open(out, "w") as fo:
    fo.write("class\treads\n")
    for k in order:
        fo.write(f"{k}\t{len(counts[k])}\n")
for k in order:
    print(f"{k:13s} {len(counts[k]):5d}")
print(f"(L={L:,}, R={R:,}, control={CONTROL:,}; anchor {ANCHOR} bp, MAPQ>={MINQ})")
