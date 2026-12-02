#!/usr/bin/env bash
# Part 5 - Assembly QC for every pipeline: QUAST (contiguity/correctness), BUSCO (completeness),
# CheckM2 (completeness + contamination, reference-free), then the comparison table + heatmap.
# Run it twice: first without a reference, then again after 07_get_reference.sh (QUAST -r).
# Default: the four core pipelines only. INCLUDE_EXTRAS=1 also adds the optional extras
# (P1 unpolished draft, P1b --nano-raw, P1c/P2c integrated chromosome; see scripts/extras/).
set -euo pipefail
source "$(dirname "$0")/config.sh"
OUT="$RES/qc_compare"; mkdir -p "$OUT" "$OUT/assemblies"
rm -f "$OUT"/assemblies/*.fasta   # CheckM2 reads the whole folder: start clean each run

declare -A ASM=(
  [p1_flye_medaka]="$RES/p1_flye/p1_flye_medaka.fasta"
  [p2_flye_polypolish]="$RES/p2_polypolish/p2_flye_polypolish.fasta"
  [p3_spades]="$RES/p3_spades/p3_spades.fasta"
  [p4_unicycler]="$RES/p4_unicycler/p4_unicycler.fasta"
  [p1_flye_draft]="$RES/p1_flye/flye/assembly.fasta"
  [p1b_flye_raw_medaka]="$RES/extras/p1b_flye_raw/p1b_flye_raw_medaka.fasta"
  [p1c_integrated_medaka]="$RES/extras/p1c_integrated/p1c_integrated_medaka.fasta"
  [p2c_integrated_polypolish]="$RES/extras/p2c_polypolish_integrated/p2c_integrated_polypolish.fasta"
)
KEYS=(p1_flye_medaka p2_flye_polypolish p3_spades p4_unicycler)
[ "${INCLUDE_EXTRAS:-0}" = "1" ] && KEYS+=(p1_flye_draft p1b_flye_raw_medaka p1c_integrated_medaka p2c_integrated_polypolish)
FILES=(); LABELS=()
for k in "${KEYS[@]}"; do
  if [ -s "${ASM[$k]}" ]; then
    cp "${ASM[$k]}" "$OUT/assemblies/$k.fasta"; FILES+=("$OUT/assemblies/$k.fasta"); LABELS+=("$k")
  else
    echo "Skipping $k (not assembled yet: ${ASM[$k]})"
  fi
done
[ ${#FILES[@]} -gt 0 ] || { echo "No assemblies found."; exit 1; }
LABEL_CSV="$(IFS=,; echo "${LABELS[*]}")"

FAILED=()   # each tool runs even if another fails; failures are listed (and set the exit code) at the end

log "QUAST on ${#FILES[@]} assemblies"
QREF=(); [ -s "$REF" ] && QREF=(-r "$REF") && echo "Using reference $REF"
run quast quast.py "${FILES[@]}" -l "$LABEL_CSV" "${QREF[@]}" -o "$OUT/quast" --threads "$THREADS" || FAILED+=(QUAST)

log "BUSCO (${BUSCO_LINEAGE:-auto-lineage-prok})"
LIN=(--auto-lineage-prok); [ -n "$BUSCO_LINEAGE" ] && LIN=(-l "$BUSCO_LINEAGE")
for i in "${!FILES[@]}"; do
  run busco busco -i "${FILES[$i]}" -m genome "${LIN[@]}" -o "${LABELS[$i]}" --out_path "$OUT/busco" \
      -c "$THREADS" --download_path "$DB/busco_downloads" -f || FAILED+=("BUSCO:${LABELS[$i]}")
done

log "CheckM2 (database downloaded once into databases/checkm2)"
CK_DB="$(find "$DB/checkm2" -name '*.dmnd' 2>/dev/null | head -1 || true)"
if [ -z "$CK_DB" ]; then
  run checkm2 checkm2 database --download --path "$DB/checkm2" || FAILED+=(CheckM2-download)
  CK_DB="$(find "$DB/checkm2" -name '*.dmnd' 2>/dev/null | head -1 || true)"
fi
if [ -n "$CK_DB" ]; then
  run checkm2 checkm2 predict -i "$OUT/assemblies" -x fasta -o "$OUT/checkm2" \
      --threads "$THREADS" --database_path "$CK_DB" --force || FAILED+=(CheckM2)
fi

if [ -s "$REF" ]; then
  log "skani ANI of each assembly vs the reference"
  run quast skani dist -r "$REF" -q "${FILES[@]}" -t "$THREADS" > "$OUT/skani_vs_ref.tsv" || FAILED+=(skani)
fi

log "Comparison table + heatmap"
run plots python "$PROJECT/scripts/compare_assemblies.py" "$OUT" "$TABLES/assembly_comparison.tsv" "$FIG/assembly_qc_heatmap.png" || FAILED+=(comparison)

if [ ${#FAILED[@]} -gt 0 ]; then log "Finished with failures: ${FAILED[*]}"; exit 1; fi
log "All QC tools finished"
