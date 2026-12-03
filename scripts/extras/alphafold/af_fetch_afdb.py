#!/usr/bin/env python3
"""Look up existing AlphaFold DB models for the structure targets (AlphaFold extension, optional).

For each target with a UniProt accession from Bakta's UniRef100 (identical) or UniRef90 (>=90%
identical cluster member) cross-reference, ask the AlphaFold Protein Structure Database API for
a model, download it, and align the AFDB sequence to ours to report the real identity and
coverage. These homolog models are a free first look; our own ColabFold models are still the
main result, because a >=90% homolog can differ in loops, termini or domains.

usage: af_fetch_afdb.py <targets.tsv> <targets.faa> <outdir>
writes: <outdir>/afdb_models/<locus>__<accession>.pdb, <outdir>/afdb_lookup.tsv
"""
import sys
import time
from pathlib import Path

import requests
from Bio import Align

API = "https://alphafold.ebi.ac.uk/api/prediction/{}"
targets, faa, outdir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
models = outdir / "afdb_models"
models.mkdir(parents=True, exist_ok=True)

seqs, name = {}, None
for line in faa.read_text().splitlines():
    if line.startswith(">"):
        name = line[1:].split()[0]; seqs[name] = ""
    elif name:
        seqs[name] += line.strip()

aligner = Align.PairwiseAligner(mode="global", open_gap_score=-10, extend_gap_score=-0.5)
aligner.substitution_matrix = Align.substitution_matrices.load("BLOSUM62")
aligner.end_gap_score = 0  # do not penalise one sequence being longer at the ends


def identity(a, b):
    aln = aligner.align(a, b)[0]
    pairs = same = 0
    for (s1, e1), (s2, e2) in zip(*aln.aligned):
        for i, j in zip(range(s1, e1), range(s2, e2)):
            pairs += 1; same += a[i] == b[j]
    return 100 * same / max(pairs, 1), 100 * pairs / len(a)


rows = [l.split("\t") for l in targets.read_text().splitlines()]
head, rows = rows[0], rows[1:]
ix = {k: i for i, k in enumerate(head)}
out = ["\t".join(["locus", "tier", "query_aa", "uniref_level", "accession", "afdb_id",
                  "afdb_mean_plddt", "afdb_aa", "identity_pct", "query_coverage_pct", "model_file"])]
for r in rows:
    locus = r[ix["locus"]]
    acc, level = (r[ix["uniref100"]], "100") if r[ix["uniref100"]] else (r[ix["uniref90"]], "90")
    rec = [locus, r[ix["tier"]], r[ix["length_aa"]], level if acc else "", acc]
    if not acc:
        out.append("\t".join(rec + ["", "", "", "", "", "no UniProt cross-reference"])); continue
    resp = None
    try:
        resp = requests.get(API.format(acc), timeout=30)
        entry = resp.json()[0] if resp.status_code == 200 and resp.json() else None
    except (requests.RequestException, ValueError):
        entry = None
    if not entry:
        out.append("\t".join(rec + ["", "", "", "", "", f"no AFDB entry (HTTP {resp.status_code if resp is not None else 'error'})"]))
        continue
    pdb = models / f"{locus}__{acc}.pdb"
    if not pdb.exists():
        pdb.write_bytes(requests.get(entry["pdbUrl"], timeout=60).content)
    ident, cov = identity(seqs[locus], entry["uniprotSequence"])
    out.append("\t".join(rec + [entry["entryId"], f"{entry.get('globalMetricValue', '')}",
                                str(len(entry["uniprotSequence"])), f"{ident:.1f}", f"{cov:.1f}",
                                str(pdb.relative_to(outdir))]))
    print(f"{locus}: {entry['entryId']}  pLDDT {entry.get('globalMetricValue')}  id {ident:.1f}%  cov {cov:.1f}%")
    time.sleep(0.3)  # be polite to the API

(outdir / "afdb_lookup.tsv").write_text("\n".join(out) + "\n")
found = sum(1 for l in out[1:] if l.split("\t")[5])
print(f"AFDB models found for {found} of {len(rows)} targets -> {outdir / 'afdb_lookup.tsv'}")
