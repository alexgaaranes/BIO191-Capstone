#!/usr/bin/env bash
# Pipeline 2 - Long-read-first hybrid: Flye (+Medaka, from Pipeline 1) -> BWA mem -a -> Polypolish.
# Order follows Wick et al. 2023: long-read assembly, long-read polish, then short-read polish.
set -euo pipefail
source "$(dirname "$0")/config.sh"
DRAFT="$RES/p1_flye/p1_flye_medaka.fasta"
need "$DRAFT" "$TRIM_R1" "$TRIM_R2"
OUT="$RES/p2_polypolish"; mkdir -p "$OUT"
cp "$DRAFT" "$OUT/draft.fasta"

log "BWA index + align each mate separately with -a (all alignments, needed by Polypolish)"
run assembly bwa index "$OUT/draft.fasta"
run assembly bash -c "bwa mem -t $THREADS -a '$OUT/draft.fasta' '$TRIM_R1' > '$OUT/aln_1.sam'"
run assembly bash -c "bwa mem -t $THREADS -a '$OUT/draft.fasta' '$TRIM_R2' > '$OUT/aln_2.sam'"

log "Polypolish filter + polish"
run assembly polypolish filter --in1 "$OUT/aln_1.sam" --in2 "$OUT/aln_2.sam" \
    --out1 "$OUT/filt_1.sam" --out2 "$OUT/filt_2.sam"
run assembly bash -c "polypolish polish '$OUT/draft.fasta' '$OUT/filt_1.sam' '$OUT/filt_2.sam' > '$OUT/polypolish.fasta'"
FINAL="$OUT/polypolish.fasta"

if [ "$RUN_PYPOLCA" = "1" ]; then
  log "Pypolca --careful (optional extra polish)"
  run assembly pypolca run --careful -a "$FINAL" -1 "$TRIM_R1" -2 "$TRIM_R2" -t "$THREADS" -o "$OUT/pypolca"
  FINAL="$OUT/pypolca/pypolca_corrected.fasta"
fi

cp "$FINAL" "$OUT/p2_flye_polypolish.fasta"
log "Removing the 4 large SAM files (~12 GB; re-creatable from this script)"
rm -f "$OUT"/aln_?.sam "$OUT"/filt_?.sam
log "Pipeline 2 final assembly: $OUT/p2_flye_polypolish.fasta"
