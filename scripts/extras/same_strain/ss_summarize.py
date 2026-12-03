#!/usr/bin/env python3
"""Summarise the same-strain comparison (extension; see ss_compare.sh).

1. Key QUAST metrics per assembly against the published Bu-D11 genome, plus skani ANI.
2. Where each contig of the final assembly lands in the published genome, from minimap2 PAF:
   the target replicon(s), how much of the contig aligns, identity, and how many separate
   places it aligns to (a repeat such as a transposon aligns to several).

usage: ss_summarize.py <outdir> <comparison.tsv> <placement.tsv>
"""
import sys
from collections import defaultdict
from pathlib import Path

out, comp_p, place_p = Path(sys.argv[1]), sys.argv[2], sys.argv[3]

# ---- 1. QUAST + skani -------------------------------------------------------
rows = [l.rstrip("\n").split("\t") for l in (out / "quast" / "report.tsv").read_text().splitlines()]
labels = rows[0][1:]
keep = ["# contigs", "Total length", "Reference length", "NGA50", "Genome fraction (%)",
        "Duplication ratio", "# misassemblies", "# local misassemblies", "# mismatches per 100 kbp",
        "# indels per 100 kbp", "# unaligned length", "Largest alignment"]
q = {r[0]: r[1:] for r in rows[1:]}
table = [["metric"] + labels]
for k in keep:
    if k in q:
        table.append([k] + q[k])

ani = {}
for line in (out / "skani_vs_published.tsv").read_text().splitlines()[1:]:
    f = line.split("\t")
    if len(f) > 4:
        name = Path(f[1]).stem
        ani[name] = f[2]
table.append(["ANI vs published (%)"] + [ani.get(l, "") for l in labels])
Path(comp_p).write_text("\n".join("\t".join(r) for r in table) + "\n")
print("\n".join("\t".join(r) for r in table))

# ---- 2. contig placement ----------------------------------------------------
hits = defaultdict(list)
qlen = {}
for line in (out / "final_vs_published.paf").read_text().splitlines():
    f = line.split("\t")
    qn, ql, qs, qe = f[0], int(f[1]), int(f[2]), int(f[3])
    tn, ts, te, match, block, mapq = f[5], int(f[7]), int(f[8]), int(f[9]), int(f[10]), int(f[11])
    if block < 1000:          # ignore short incidental hits
        continue
    qlen[qn] = ql
    hits[qn].append((qs, qe, tn, ts, te, match, block, mapq))


def union_len(iv):
    tot, cur_s, cur_e = 0, None, None
    for s, e in sorted(iv):
        if cur_e is None or s > cur_e:
            if cur_e is not None:
                tot += cur_e - cur_s
            cur_s, cur_e = s, e
        else:
            cur_e = max(cur_e, e)
    return tot + ((cur_e - cur_s) if cur_e is not None else 0)


head = ["contig", "length_bp", "aligned_pct", "identity_pct", "published_replicons",
        "places_aligned_ge90pct", "largest_block_bp", "published_span_of_largest_block"]
place = [head]
for qn in sorted(hits, key=lambda n: -qlen[n]):
    h = hits[qn]
    aligned = union_len([(a[0], a[1]) for a in h])
    ident = 100 * sum(a[5] for a in h) / sum(a[6] for a in h)
    reps = sorted({a[2] for a in h})
    # "places": separate target loci where >=90% of the contig aligns in one block
    places = sum(1 for a in h if (a[1] - a[0]) >= 0.9 * qlen[qn])
    big = max(h, key=lambda a: a[1] - a[0])
    place.append([qn, f"{qlen[qn]}", f"{100 * aligned / qlen[qn]:.2f}", f"{ident:.3f}", ",".join(reps),
                  str(places), f"{big[1] - big[0]}", f"{big[2]}:{big[3]}-{big[4]}"])
Path(place_p).write_text("\n".join("\t".join(r) for r in place) + "\n")
print()
print("\n".join("\t".join(r) for r in place))
