#!/usr/bin/env python3
"""Choose proteins for structure prediction (AlphaFold extension, optional).

Targets come from the Bakta annotation of the final assembly:
  Tier A  every protein on the 118.6 kb mobile element (contig_3) whose function is unknown or
          vague: "hypothetical protein", DUF-family proteins, the type III effector, secreted /
          signal-peptide proteins.
  Tier B  the longest hypothetical proteins on the rest of the genome (default 25), length
          MIN_AA-MAX_AA. Very short ORFs rarely fold into a confident model; proteins over
          ~1,000 aa may not fit on a free Colab GPU.

For each target, the UniRef cross-references Bakta added tell us whether a model may already
exist in the AlphaFold Protein Structure Database (AFDB):
  UniRef100_<UniProt acc>  identical sequence in UniProt  -> AFDB model of the same protein
  UniRef90_<UniProt acc>   >=90% identical cluster member -> AFDB model of a close homolog
  (UniParc "UPI..." identifiers are not in UniProtKB, so AFDB has no model for them.)

usage: af_select_targets.py <bakta.tsv> <bakta.faa> <outdir> [n_tier_b] [min_aa] [max_aa]
writes: <outdir>/targets.tsv, <outdir>/targets.faa, <outdir>/colabfold_input/*.fasta
"""
import re
import sys
from pathlib import Path

ELEMENT_CONTIG = "contig_3"          # Bakta's name for VH59KT_2_contig_3, the 118.6 kb element
VAGUE = re.compile(r"hypothetical protein|DUF\d+|type III effector|secreted protein|signal peptide", re.I)

tsv, faa, outdir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
n_b = int(sys.argv[4]) if len(sys.argv) > 4 else 25
min_aa = int(sys.argv[5]) if len(sys.argv) > 5 else 100
max_aa = int(sys.argv[6]) if len(sys.argv) > 6 else 1000

seqs, name = {}, None
for line in faa.read_text().splitlines():
    if line.startswith(">"):
        name = line[1:].split()[0]
        seqs[name] = []
    elif name:
        seqs[name].append(line.strip())
seqs = {k: "".join(v).rstrip("*") for k, v in seqs.items()}


def uniprot_acc(xrefs, level):
    m = re.search(rf"UniRef:UniRef{level}_([A-Z0-9]+)", xrefs)
    return m.group(1) if m and not m.group(1).startswith("UPI") else ""


cds = []
for line in tsv.read_text().splitlines():
    if line.startswith("#"):
        continue
    f = line.split("\t")
    if len(f) < 8 or f[1] != "cds" or f[5] not in seqs:
        continue
    xrefs = f[8] if len(f) > 8 else ""
    cds.append(dict(locus=f[5], contig=f[0], start=int(f[2]), stop=int(f[3]), strand=f[4],
                    gene=f[6], product=f[7], length_aa=len(seqs[f[5]]),
                    uniref100=uniprot_acc(xrefs, 100), uniref90=uniprot_acc(xrefs, 90)))

tier_a = [c for c in cds if c["contig"] == ELEMENT_CONTIG and VAGUE.search(c["product"])]
for c in tier_a:
    c["tier"], c["reason"] = "A", "mobile element, unknown or vague function"
taken = {c["locus"] for c in tier_a}
pool = [c for c in cds if c["locus"] not in taken and c["product"] == "hypothetical protein"
        and min_aa <= c["length_aa"] <= max_aa]
tier_b = sorted(pool, key=lambda c: -c["length_aa"])[:n_b]
for c in tier_b:
    c["tier"], c["reason"] = "B", f"longest hypothetical proteins ({min_aa}-{max_aa} aa)"
targets = tier_a + tier_b

outdir.mkdir(parents=True, exist_ok=True)
cf = outdir / "colabfold_input"
cf.mkdir(exist_ok=True)
for old in cf.glob("*.fasta"):
    old.unlink()
cols = ["locus", "tier", "contig", "start", "stop", "strand", "length_aa", "gene", "product",
        "uniref100", "uniref90", "reason"]
with open(outdir / "targets.tsv", "w") as t, open(outdir / "targets.faa", "w") as fa:
    t.write("\t".join(cols) + "\n")
    for c in targets:
        t.write("\t".join(str(c[k]) for k in cols) + "\n")
        rec = f">{c['locus']}\n{seqs[c['locus']]}\n"
        fa.write(rec)
        (cf / f"{c['locus']}.fasta").write_text(rec)

print(f"Tier A (element): {len(tier_a)}  Tier B (genome-wide): {len(tier_b)}  total: {len(targets)}")
print(f"  with identical UniProt entry (UniRef100): {sum(bool(c['uniref100']) for c in targets)}")
print(f"  with >=90% UniProt cluster member (UniRef90 only): "
      f"{sum(bool(c['uniref90']) and not c['uniref100'] for c in targets)}")
print(f"  total residues: {sum(c['length_aa'] for c in targets):,}")
print("Wrote", outdir / "targets.tsv", outdir / "targets.faa", cf)
