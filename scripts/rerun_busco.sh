#!/usr/bin/env bash
# Re-run BUSCO for some assemblies only (e.g. after a transient download error), then rebuild
# the comparison table and heatmap. Uses the copies made by 06_assembly_qc.sh.
#   bash scripts/rerun_busco.sh p1_flye_medaka [p3_spades ...]
set -euo pipefail
source "$(dirname "$0")/config.sh"
OUT="$RES/qc_compare"
[ $# -gt 0 ] || { echo "usage: $0 <assembly label>..."; exit 1; }
LIN=(--auto-lineage-prok); [ -n "$BUSCO_LINEAGE" ] && LIN=(-l "$BUSCO_LINEAGE")

for label in "$@"; do
  need "$OUT/assemblies/$label.fasta"
  log "BUSCO re-run for $label (${BUSCO_LINEAGE:-auto-lineage-prok})"
  run busco busco -i "$OUT/assemblies/$label.fasta" -m genome "${LIN[@]}" -o "$label" --out_path "$OUT/busco" \
      -c "$THREADS" --download_path "$DB/busco_downloads" -f
done

log "Comparison table + heatmap"
run plots python "$PROJECT/scripts/compare_assemblies.py" "$OUT" "$TABLES/assembly_comparison.tsv" "$FIG/assembly_qc_heatmap.png"
