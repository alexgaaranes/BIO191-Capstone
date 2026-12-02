#!/usr/bin/env bash
# Pipeline 4 - Short-read-first hybrid: Unicycler (SPAdes graph from Illumina, bridged with ONT).
set -euo pipefail
source "$(dirname "$0")/config.sh"
need "$TRIM_R1" "$TRIM_R2" "$ONT_FILT"
OUT="$RES/p4_unicycler"; mkdir -p "$OUT"

if [ -d "$OUT/unicycler" ] && [ ! -s "$OUT/unicycler/assembly.fasta" ]; then
  log "Removing an incomplete earlier Unicycler run (Unicycler cannot resume)"
  rm -rf "$OUT/unicycler"
fi
log "Unicycler hybrid (SPAdes memory cap ${MEM_GB} GB, ${THREADS} threads)"
run unicycler unicycler -1 "$TRIM_R1" -2 "$TRIM_R2" -l "$ONT_FILT" -o "$OUT/unicycler" \
    --threads "$THREADS" --spades_options "--memory $MEM_GB" --keep 1

grep '>' "$OUT/unicycler/assembly.fasta"
QT_QPA_PLATFORM=offscreen run assembly Bandage image "$OUT/unicycler/assembly.gfa" "$FIG/p4_unicycler_graph.png" \
  || echo "Bandage image failed; open the .gfa in Bandage on Windows instead."

cp "$OUT/unicycler/assembly.fasta" "$OUT/p4_unicycler.fasta"
log "Pipeline 4 final assembly: $OUT/p4_unicycler.fasta (circular=true marks closed replicons)"
