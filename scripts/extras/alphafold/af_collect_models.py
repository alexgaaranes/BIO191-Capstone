#!/usr/bin/env python3
"""Gather one structure model per target and score its confidence (AlphaFold extension, optional).

For each target the model is taken from, in order of preference:
  1. our ColabFold prediction  (<colabfold_dir>/<locus>*_rank_001*.pdb + matching scores json)
  2. the AlphaFold DB model of a >=90% identical homolog  (af_fetch_afdb.py)
Mean pLDDT is computed from the model's per-residue pLDDT (stored in the B-factor column of
AlphaFold / ColabFold PDB files); pTM is read from the ColabFold scores file when present.

usage: af_collect_models.py <targets.tsv> <afdb_lookup.tsv> <colabfold_dir> <outdir>
writes: <outdir>/models/<locus>.pdb, <outdir>/model_confidence.tsv, <outdir>/plddt_per_residue.tsv
"""
import json
import shutil
import sys
from pathlib import Path

targets, afdb, cfdir, outdir = (Path(a) for a in sys.argv[1:5])
models = outdir / "models"
if models.exists():
    shutil.rmtree(models)
models.mkdir(parents=True)


def table(p):
    lines = [l.split("\t") for l in p.read_text().splitlines() if l]
    return [dict(zip(lines[0], r)) for r in lines[1:]]


def plddt_from_pdb(pdb):
    """Per-residue pLDDT: B-factor of each CA atom."""
    vals = []
    for line in pdb.read_text().splitlines():
        if line.startswith("ATOM") and line[12:16].strip() == "CA":
            vals.append(float(line[60:66]))
    return vals


afdb_rows = {r["locus"]: r for r in table(afdb)} if afdb.exists() else {}
conf, per_res = [], ["locus\tresidue\tplddt"]
for t in table(targets):
    locus = t["locus"]
    src, ptm, note = "", "", ""
    pdbs = sorted(cfdir.glob(f"{locus}*_rank_001*.pdb")) if cfdir.exists() else []
    if pdbs:
        src_pdb, src = pdbs[0], "ColabFold"
        scores = sorted(cfdir.glob(f"{locus}*_scores_rank_001*.json"))
        if scores:
            ptm = f"{json.loads(scores[0].read_text()).get('ptm', '')}"
        note = src_pdb.name
    elif afdb_rows.get(locus, {}).get("afdb_id"):
        a = afdb_rows[locus]
        src_pdb, src = outdir / a["model_file"], "AFDB homolog"
        note = f"{a['afdb_id']} ({a['identity_pct']}% identity, {a['query_coverage_pct']}% coverage)"
    else:
        conf.append([locus, t["tier"], t["length_aa"], t["product"], "not yet predicted", "", "", "", "run ColabFold"])
        continue
    vals = plddt_from_pdb(src_pdb)
    shutil.copy(src_pdb, models / f"{locus}.pdb")
    mean = sum(vals) / len(vals)
    frac70 = 100 * sum(v >= 70 for v in vals) / len(vals)
    band = "very high" if mean >= 90 else "confident" if mean >= 70 else "low" if mean >= 50 else "very low"
    conf.append([locus, t["tier"], t["length_aa"], t["product"], src, f"{mean:.1f}", f"{frac70:.0f}",
                 ptm and f"{float(ptm):.2f}", f"{band}; {note}"])
    per_res += [f"{locus}\t{i}\t{v:.1f}" for i, v in enumerate(vals, 1)]

head = ["locus", "tier", "length_aa", "bakta_product", "model_source", "mean_plddt",
        "pct_residues_plddt_ge70", "ptm", "confidence_note"]
(outdir / "model_confidence.tsv").write_text("\n".join("\t".join(map(str, r)) for r in [head] + conf) + "\n")
(outdir / "plddt_per_residue.tsv").write_text("\n".join(per_res) + "\n")
n = {s: sum(r[4] == s for r in conf) for s in ("ColabFold", "AFDB homolog", "not yet predicted")}
print(f"Models: ColabFold {n['ColabFold']}, AFDB homolog {n['AFDB homolog']}, missing {n['not yet predicted']}")
print("Wrote", outdir / "model_confidence.tsv")
