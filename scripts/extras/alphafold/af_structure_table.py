#!/usr/bin/env python3
"""Join model confidence with Foldseek hits into the report table and figure (AlphaFold extension).

Best hit per protein (across PDB and AFDB/Swiss-Prot): among hits with Foldseek probability
>= 0.5, the one covering most of OUR protein (highest query TM-score). Foldseek probability alone
saturates at 1.0 even for a small shared domain, so the query TM-score decides.
Evidence level for a putative function:
  supported     model mean pLDDT >= 70, probability >= 0.9 and query TM-score >= 0.5 (same fold)
  tentative     model mean pLDDT >= 50, probability >= 0.5 and query TM-score >= 0.3 (partial/domain)
  no match      anything weaker: the fold is new to these databases, or the model is unreliable
A structural match suggests a function; it does not prove one. The putative function itself is
written by hand from the hit description (column `putative_function`, left blank here).

usage: af_structure_table.py <model_confidence.tsv> <foldseek_hits.tsv> <out_table.tsv> <out_fig.png>
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

conf_p, hits_p, out_tsv, out_png = sys.argv[1:5]
conf = pd.read_csv(conf_p, sep="\t", dtype={"ptm": str})
try:
    hits = pd.read_csv(hits_p, sep="\t")
except (FileNotFoundError, pd.errors.EmptyDataError):
    hits = pd.DataFrame(columns=["query", "target", "theader", "fident", "prob", "evalue", "qtmscore",
                                 "ttmscore", "qcov", "tcov", "database"])
hits["query"] = hits["query"].astype(str).str.replace(r"\.pdb$", "", regex=True)
good = hits[hits["prob"] >= 0.5] if len(hits) else hits
best = (good.sort_values(["query", "qtmscore", "prob"], ascending=[True, False, False])
            .groupby("query").head(1).set_index("query"))

rows = []
for _, c in conf.iterrows():
    h = best.loc[c["locus"]] if c["locus"] in best.index else None
    plddt = c["mean_plddt"]
    if h is None or pd.isna(plddt):
        level = "no match" if not pd.isna(plddt) else "not predicted"
    elif plddt >= 70 and h["prob"] >= 0.9 and h["qtmscore"] >= 0.5:
        level = "supported"
    elif plddt >= 50 and h["qtmscore"] >= 0.3:
        level = "tentative"
    else:
        level = "no match"
    rows.append({
        "locus": c["locus"], "tier": c["tier"], "length_aa": c["length_aa"],
        "bakta_product": c["bakta_product"], "model_source": c["model_source"],
        "mean_plddt": plddt, "ptm": c["ptm"],
        "best_hit_db": "" if h is None else h["database"],
        "best_hit": "" if h is None else h["target"],
        "best_hit_description": "" if h is None else str(h.get("theader", ""))[:120],
        "hit_prob": "" if h is None else round(h["prob"], 2),
        "query_tm": "" if h is None else round(h["qtmscore"], 2),
        "seq_identity": "" if h is None else round(h["fident"], 2),
        "query_cov": "" if h is None else round(h["qcov"], 2),
        "evidence": level, "putative_function": "",
    })
tab = pd.DataFrame(rows)
tab.to_csv(out_tsv, sep="\t", index=False)
print(tab["evidence"].value_counts().to_string())
print("Wrote", out_tsv)

# Figure: mean pLDDT per target (lollipop), tier as colour + marker; AlphaFold confidence cut-offs.
d = tab.dropna(subset=["mean_plddt"]).sort_values("mean_plddt")
if d.empty:
    sys.exit(0)
style = {"A": ("#257de0", "o", "Mobile element (tier A)"), "B": ("#f47230", "s", "Rest of genome (tier B)")}
fig, ax = plt.subplots(figsize=(7.5, 0.22 * len(d) + 1.6))
y = range(len(d))
for t, (col, mk, lab) in style.items():
    s = [(i, r) for i, (_, r) in enumerate(d.iterrows()) if r["tier"] == t]
    if not s:
        continue
    ys = [i for i, _ in s]; xs = [r["mean_plddt"] for _, r in s]
    ax.hlines(ys, 0, xs, color=col, lw=2)
    ax.scatter(xs, ys, color=col, marker=mk, s=40, zorder=3, label=lab, edgecolor="white", linewidth=1)
for x, lab in [(50, "≥50 low"), (70, "≥70 confident"), (90, "≥90 very high")]:
    ax.axvline(x, color="#c2c2c2", lw=0.8, ls="--", zorder=0)
    ax.text(x + 0.5, len(d) - 0.3, lab, fontsize=7.5, color="#5b6b68", va="bottom")
src_mark = {"ColabFold": "", "AFDB homolog": " *"}
ax.set_yticks(list(y))
ax.set_yticklabels([f"{r['locus']}{src_mark.get(r['model_source'], '')}" for _, r in d.iterrows()], fontsize=7.5)
ax.set_xlim(0, 100); ax.set_ylim(-0.7, len(d) + 0.6)
ax.set_xlabel("Mean pLDDT (model confidence, 0-100)")
note = "\n* AlphaFold DB model of a ≥90% identical homolog (no ColabFold model yet)" if (d["model_source"] == "AFDB homolog").any() else ""
ax.set_title("Predicted structure confidence per target protein" + note, fontsize=9.5, loc="left")
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color("#c2c2c2")
ax.legend(frameon=False, fontsize=8, loc="lower right")
fig.tight_layout()
fig.savefig(out_png, dpi=200)
print("Wrote", out_png)
