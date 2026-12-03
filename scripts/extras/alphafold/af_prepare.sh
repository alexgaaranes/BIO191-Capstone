#!/usr/bin/env bash
# AlphaFold extension, step 1 (optional): choose target proteins and fetch existing AFDB models.
# Output: results/structure/targets.{tsv,faa}, colabfold_input/*.fasta, afdb_lookup.tsv, afdb_models/
#   bash scripts/extras/alphafold/af_prepare.sh            # 25 genome-wide targets (tier B)
#   N_TIER_B=40 bash scripts/extras/alphafold/af_prepare.sh
set -euo pipefail
source "$(dirname "$0")/../../config.sh"
BAKTA="$RES/annotation/bakta_web"; OUT="$RES/structure"; HERE="$(dirname "$0")"
need "$BAKTA/$SAMPLE.tsv" "$BAKTA/$SAMPLE.faa"
log "AlphaFold ext: select target proteins (tier A = mobile element, tier B = longest hypotheticals)"
run structure python "$HERE/af_select_targets.py" "$BAKTA/$SAMPLE.tsv" "$BAKTA/$SAMPLE.faa" "$OUT" "${N_TIER_B:-25}" 100 1000
log "AlphaFold ext: look up AlphaFold DB models of UniRef100/UniRef90 cluster members"
run structure python "$HERE/af_fetch_afdb.py" "$OUT/targets.tsv" "$OUT/targets.faa" "$OUT"
log "Next: run ColabFold on results/structure/colabfold_input/ (GUIDE.md, Optional extras > AlphaFold)"
