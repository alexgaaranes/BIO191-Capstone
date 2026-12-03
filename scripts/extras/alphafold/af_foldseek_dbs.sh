#!/usr/bin/env bash
# Download the Foldseek structure databases used to search the predicted models (one-off, ~few GB).
#   PDB                    experimentally solved structures (best for naming a function)
#   Alphafold/Swiss-Prot   AlphaFold models of reviewed UniProt proteins (curated functions)
#   bash scripts/extras/alphafold/af_foldseek_dbs.sh
set -euo pipefail
source "$(dirname "$0")/../../config.sh"
FS_DB="$DB/foldseek"
mkdir -p "$FS_DB"
for pair in "PDB:pdb" "Alphafold/Swiss-Prot:afsp"; do
  name="${pair%%:*}"; out="${pair##*:}"
  if [ -s "$FS_DB/$out.dbtype" ]; then log "Foldseek DB $name already present"; continue; fi
  log "Download Foldseek DB: $name"
  run structure foldseek databases "$name" "$FS_DB/$out" "$FS_DB/tmp_$out" --threads "$THREADS"
  rm -rf "$FS_DB/tmp_$out"
done
du -sh "$FS_DB"
