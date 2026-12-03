#!/usr/bin/env bash
# AlphaFold extension, step 3 (optional): collect models, search them with Foldseek, make the table + figure.
# Run after af_prepare.sh and af_foldseek_dbs.sh. Put the unzipped ColabFold results in
# results/structure/colabfold_output/ first; targets without a ColabFold model fall back to the
# AFDB homolog model (marked in the table and figure), so this also runs before ColabFold.
#   bash scripts/extras/alphafold/af_analyze.sh
set -euo pipefail
source "$(dirname "$0")/../../config.sh"
OUT="$RES/structure"; HERE="$(dirname "$0")"; FS_DB="$DB/foldseek"
mkdir -p "$TABLES/structure"
need "$OUT/targets.tsv" "$FS_DB/pdb.dbtype" "$FS_DB/afsp.dbtype"

log "AlphaFold ext: collect one model per target (ColabFold first, else AFDB homolog) and score pLDDT"
run structure python "$HERE/af_collect_models.py" "$OUT/targets.tsv" "$OUT/afdb_lookup.tsv" "$OUT/colabfold_output" "$OUT"

FMT="query,target,theader,fident,prob,evalue,qtmscore,ttmscore,qcov,tcov"
for db in pdb afsp; do
  log "AlphaFold ext: Foldseek search of the models against $db"
  rm -rf "$OUT/tmp_foldseek"
  run structure foldseek easy-search "$OUT/models" "$FS_DB/$db" "$OUT/foldseek_$db.tsv" "$OUT/tmp_foldseek" \
      --format-mode 4 --format-output "$FMT" -e 0.01 --threads "$THREADS" --split-memory-limit 3G
done
rm -rf "$OUT/tmp_foldseek"
{ printf '%s\tdatabase\n' "$(head -1 "$OUT/foldseek_pdb.tsv")"
  for db in pdb afsp; do tail -n +2 "$OUT/foldseek_$db.tsv" | awk -v d="$db" 'BEGIN{OFS="\t"}{print $0, (d=="afsp"?"AFDB/Swiss-Prot":"PDB")}'; done
} | sed '1s/,/\t/g' > "$OUT/foldseek_hits.tsv"

log "AlphaFold ext: evidence table and pLDDT figure"
run structure python "$HERE/af_structure_table.py" "$OUT/model_confidence.tsv" "$OUT/foldseek_hits.tsv" \
    "$TABLES/structure/structure_predictions.tsv" "$FIG/structure_plddt.png"
log "Done: report/tables/structure/structure_predictions.tsv, figures/structure_plddt.png"
