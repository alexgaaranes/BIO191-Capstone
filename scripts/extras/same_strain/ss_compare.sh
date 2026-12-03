#!/usr/bin/env bash
# Extension (optional): compare every assembly with the PUBLISHED genome of this same strain,
# Ralstonia solanacearum Bu-D11 (GCA_058934665.1, NCBI "Complete Genome", 2 replicons).
# Against a different strain (the type strain NCPPB 325, ANI 96.17%), QUAST's mismatches and
# genome fraction mostly measure strain differences. Against the same strain they measure the
# assemblies themselves, so this gives the "correctness" part of the 3Cs its real meaning.
#   bash scripts/extras/same_strain/ss_compare.sh
# Output: results/extras/same_strain/  and  report/tables/extras/same_strain_*.tsv
set -euo pipefail
source "$(dirname "$0")/../../config.sh"
HERE="$(dirname "$0")"
ACC="${SAME_STRAIN_ACC:-GCA_058934665.1}"
D="$DB/reference_same_strain"; OUT="$RES/extras/same_strain"; TAB="$TABLES/extras"
REF_SS="$D/bud11_published.fna"
mkdir -p "$D" "$OUT" "$TAB"

if [ ! -s "$REF_SS" ]; then
  log "Same-strain ext: download the published Bu-D11 genome ($ACC)"
  run quast datasets download genome accession "$ACC" --include genome --filename "$D/ref.zip"
  rm -rf "$D/ncbi" && unzip -q -o "$D/ref.zip" -d "$D/ncbi"
  cat "$D"/ncbi/ncbi_dataset/data/"$ACC"*/*_genomic.fna > "$REF_SS"
  echo "$ACC" > "$D/ACCESSION.txt"
fi
grep '>' "$REF_SS"

declare -A ASM=(
  [p1_flye_medaka]="$RES/p1_flye/p1_flye_medaka.fasta"
  [p2_flye_polypolish]="$RES/p2_polypolish/p2_flye_polypolish.fasta"
  [p3_spades]="$RES/p3_spades/p3_spades.fasta"
  [p4_unicycler]="$RES/p4_unicycler/p4_unicycler.fasta"
)
KEYS=(p1_flye_medaka p2_flye_polypolish p3_spades p4_unicycler)
FILES=(); for k in "${KEYS[@]}"; do need "${ASM[$k]}"; FILES+=("${ASM[$k]}"); done
LABEL_CSV="$(IFS=,; echo "${KEYS[*]}")"

log "Same-strain ext: QUAST of the four core assemblies vs the published Bu-D11 genome"
run quast quast.py "${FILES[@]}" -l "$LABEL_CSV" -r "$REF_SS" -o "$OUT/quast" --threads "$THREADS"

log "Same-strain ext: skani ANI of each assembly vs the published genome"
run quast skani dist -r "$REF_SS" -q "${FILES[@]}" -t "$THREADS" > "$OUT/skani_vs_published.tsv"

log "Same-strain ext: where each final contig sits in the published genome (minimap2 asm5)"
run quast minimap2 -x asm5 -t "$THREADS" "$REF_SS" "$RES/final/${SAMPLE}_final.fasta" > "$OUT/final_vs_published.paf"

log "Same-strain ext: summary tables"
run plots python "$HERE/ss_summarize.py" "$OUT" "$TAB/same_strain_comparison.tsv" "$TAB/same_strain_contig_placement.tsv"
log "Done: report/tables/extras/same_strain_comparison.tsv, same_strain_contig_placement.tsv"
