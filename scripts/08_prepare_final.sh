#!/usr/bin/env bash
# Part 6a - Copy the chosen assembly (FINAL_PIPELINE in config.sh) to results/final/ with
# web-friendly contig names, ready to upload to MiGA, Bakta web and BV-BRC (RASTk).
set -euo pipefail
source "$(dirname "$0")/config.sh"
[ -n "$FINAL_PIPELINE" ] || { echo "Set FINAL_PIPELINE in scripts/config.sh after reading the QC comparison."; exit 1; }
SRC="$RES/qc_compare/assemblies/$FINAL_PIPELINE.fasta"
need "$SRC"
OUT="$RES/final"; mkdir -p "$OUT"
DST="$OUT/${SAMPLE}_final.fasta"

log "Final assembly = $FINAL_PIPELINE; sorting by length (largest first) and renaming contigs to ${SAMPLE}_contig_N"
run qc bash -c "seqkit sort --by-length --reverse '$SRC' | seqkit replace -p '^(\\S+).*$' -r '${SAMPLE}_contig_{nr}' > '$DST'"
run qc seqkit fx2tab -n -l -g "$DST" | tee "$OUT/contigs.tsv"
run qc seqkit stats -a "$DST"
echo "$FINAL_PIPELINE" > "$OUT/SOURCE_PIPELINE.txt"
log "Upload this file to MiGA, Bakta web and BV-BRC: results/final/${SAMPLE}_final.fasta"
