#!/usr/bin/env bash
# Pipeline 3 - Short reads only: fastp -> SPAdes --isolate.
# Full-depth reads (~370x) on a 6 GB WSL: --memory caps SPAdes; the swap file absorbs peaks.
# If it is killed ("Killed" / exit 137), re-run with fewer threads, e.g.
#   THREADS=4 bash scripts/04_p3_spades.sh
# SPAdes restarts from its last finished stage (--restart-from last), which, unlike
# --continue, accepts the new -t / --memory values.
set -euo pipefail
source "$(dirname "$0")/config.sh"
need "$TRIM_R1" "$TRIM_R2"
OUT="$RES/p3_spades"; mkdir -p "$OUT"

if [ -f "$OUT/spades/params.txt" ] && [ ! -s "$OUT/spades/contigs.fasta" ]; then
  log "Resuming interrupted SPAdes run from its last finished stage (${THREADS} threads, ${MEM_GB} GB)"
  run spades spades.py --restart-from last -o "$OUT/spades" -t "$THREADS" --memory "$MEM_GB"
else
  log "SPAdes --isolate (memory cap ${MEM_GB} GB, ${THREADS} threads)"
  run spades spades.py --isolate -1 "$TRIM_R1" -2 "$TRIM_R2" -o "$OUT/spades" \
      -t "$THREADS" --memory "$MEM_GB"
fi

QT_QPA_PLATFORM=offscreen run assembly Bandage image "$OUT/spades/assembly_graph_with_scaffolds.gfa" "$FIG/p3_spades_graph.png" \
  || echo "Bandage image failed; open the .gfa in Bandage on Windows instead."

log "Keeping contigs >= 1 kb for QC/annotation (QUAST also reports all contigs)"
run qc seqkit seq -m 1000 "$OUT/spades/contigs.fasta" > "$OUT/p3_spades.fasta"
run qc seqkit stats -a "$OUT/spades/contigs.fasta" "$OUT/p3_spades.fasta"
log "Pipeline 3 final assembly: $OUT/p3_spades.fasta"
