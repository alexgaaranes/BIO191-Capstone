#!/usr/bin/env python3
"""Summarise the Bakta (web) annotation for the report.

Writes to <tables_dir>:
  feature_summary.tsv          feature counts per replicon (CDS, tRNA, rRNA, ncRNA, CRISPR, ...)
  functional_annotation.tsv    one row per CDS with gene, product, EC, GO, COG, KEGG, ... columns
  cog_category_counts.tsv      CDS per COG functional category (if Bakta reported COG categories)
  rast_feature_summary.tsv     the same feature counts from the BV-BRC/RASTk GFF, if present

usage: summarize_annotation.py <bakta_web_dir> <tables_dir> [rastk_dir]
"""
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

bakta_dir, tables = Path(sys.argv[1]), Path(sys.argv[2])
rast_dir = Path(sys.argv[3]) if len(sys.argv) > 3 else None
tables.mkdir(parents=True, exist_ok=True)

COG_NAMES = {
    "J": "Translation, ribosomal structure and biogenesis", "A": "RNA processing and modification",
    "K": "Transcription", "L": "Replication, recombination and repair",
    "B": "Chromatin structure and dynamics", "D": "Cell cycle control, cell division, chromosome partitioning",
    "Y": "Nuclear structure", "V": "Defense mechanisms", "T": "Signal transduction mechanisms",
    "M": "Cell wall/membrane/envelope biogenesis", "N": "Cell motility", "Z": "Cytoskeleton",
    "W": "Extracellular structures", "U": "Intracellular trafficking, secretion, and vesicular transport",
    "O": "Posttranslational modification, protein turnover, chaperones", "X": "Mobilome: prophages, transposons",
    "C": "Energy production and conversion", "G": "Carbohydrate transport and metabolism",
    "E": "Amino acid transport and metabolism", "F": "Nucleotide transport and metabolism",
    "H": "Coenzyme transport and metabolism", "I": "Lipid transport and metabolism",
    "P": "Inorganic ion transport and metabolism", "Q": "Secondary metabolites biosynthesis, transport and catabolism",
    "R": "General function prediction only", "S": "Function unknown",
}


def gff_feature_counts(gff: Path) -> pd.DataFrame:
    rows = []
    for line in gff.read_text().splitlines():
        if line.startswith("##FASTA"):
            break
        if line.startswith("#") or not line.strip():
            continue
        f = line.split("\t")
        if len(f) >= 9 and f[2] not in ("region", "source", "gene"):
            rows.append((f[0], f[2]))
    df = pd.DataFrame(rows, columns=["replicon", "feature"])
    out = df.groupby(["feature", "replicon"]).size().unstack(fill_value=0)
    out["Total"] = out.sum(axis=1)
    return out.sort_values("Total", ascending=False)


# --- Bakta feature summary -------------------------------------------------------
gff = next(bakta_dir.glob("*.gff3"), None)
tsv = next((p for p in bakta_dir.glob("*.tsv") if not p.name.endswith((".hypotheticals.tsv", ".inference.tsv"))), None)
if gff is None or tsv is None:
    sys.exit(f"Bakta .gff3/.tsv not found in {bakta_dir}")
fs = gff_feature_counts(gff)
fs.to_csv(tables / "feature_summary.tsv", sep="\t")
print("Feature summary (Bakta):\n", fs.to_string(), "\n")

# --- Functional annotation table ------------------------------------------------
lines = [l for l in tsv.read_text().splitlines() if not l.startswith("#") or l.startswith("#Sequence Id")]
header = lines[0].lstrip("#").split("\t")
ann = pd.DataFrame([l.split("\t") for l in lines[1:]], columns=header)
cds = ann[ann["Type"] == "cds"].copy()


def xref(series, prefix, pattern=None):
    def pick(s):
        vals = [x.strip()[len(prefix) + 1:] for x in str(s).split(",") if x.strip().startswith(prefix + ":")]
        if pattern:
            vals = [v for v in vals if re.fullmatch(pattern, v)]
        return ";".join(dict.fromkeys(vals))
    return series.map(pick)


x = cds["DbXrefs"] if "DbXrefs" in cds else pd.Series("", index=cds.index)
cds["EC"] = xref(x, "EC")
cds["GO"] = xref(x, "GO").map(lambda s: ";".join("GO:" + g for g in s.split(";")) if s else "")
cds["COG_ID"] = xref(x, "COG", r"COG\d{4}")
cds["COG_category"] = xref(x, "COG", r"[A-Z]{1,4}")
cds["KEGG"] = xref(x, "KEGG")
cds["Pfam"] = xref(x, "PFAM")
cds["hypothetical"] = cds["Product"].str.contains("hypothetical", case=False, na=False)
keep = ["Sequence Id", "Locus Tag", "Start", "Stop", "Strand", "Gene", "Product",
        "EC", "GO", "COG_ID", "COG_category", "KEGG", "Pfam", "hypothetical"]
cds[[k for k in keep if k in cds]].to_csv(tables / "functional_annotation.tsv", sep="\t", index=False)

n = len(cds)
stats = {
    "CDS": n,
    "with gene name": (cds["Gene"].str.len() > 0).sum(),
    "hypothetical protein": cds["hypothetical"].sum(),
    "with EC number": (cds["EC"] != "").sum(),
    "with GO term": (cds["GO"] != "").sum(),
    "with COG": (cds["COG_ID"] != "").sum(),
    "with KEGG": (cds["KEGG"] != "").sum(),
}
pd.Series(stats, name="count").to_frame().assign(percent=lambda d: (100 * d["count"] / n).round(1)) \
    .to_csv(tables / "functional_annotation_stats.tsv", sep="\t")
print("Functional annotation coverage:")
for k, v in stats.items():
    print(f"  {k:22s} {v:6d}  ({100 * v / n:.1f}%)")

# --- COG category counts -----------------------------------------------------------
cnt = Counter()
for cats in cds["COG_category"]:
    for letter in set("".join(cats.split(";"))):
        cnt[letter] += 1
if cnt:
    cog = pd.DataFrame([(k, COG_NAMES.get(k, "?"), v) for k, v in cnt.most_common()],
                       columns=["COG", "Category", "CDS"])
    cog.to_csv(tables / "cog_category_counts.tsv", sep="\t", index=False)
    print("\nCOG categories:\n", cog.to_string(index=False))
else:
    print("\nNo COG categories in the Bakta DbXrefs (light DB?). Use the eggNOG-mapper option in GUIDE.md.")

# --- RASTk (BV-BRC) comparison ---------------------------------------------------------
if rast_dir and rast_dir.exists():
    rg = next(iter(sorted(rast_dir.glob("*.gff"))), None)
    if rg:
        r = gff_feature_counts(rg)
        r.to_csv(tables / "rast_feature_summary.tsv", sep="\t")
        print("\nFeature summary (RASTk):\n", r.to_string())
