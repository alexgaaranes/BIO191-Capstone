#!/usr/bin/env bash
# Pipeline 1 - Long reads only: Filtlong -> Flye (--nano-hq) -> Medaka.
# The handout marks Medaka "optional / own data only". Our reads record their basecaller
# (dna_r10.4.1_e8.2_400bps_sup@v4.3.0), so Medaka can pick a matching model.
set -euo pipefail
source "$(dirname "$0")/config.sh"
need "$ONT_FILT"
OUT="$RES/p1_flye"; mkdir -p "$OUT"

if [ ! -s "$OUT/flye/assembly.fasta" ]; then
  log "Flye $FLYE_MODE"
  run assembly flye $FLYE_MODE "$ONT_FILT" --out-dir "$OUT/flye" --threads "$THREADS"
fi
cat "$OUT/flye/assembly_info.txt"

log "Bandage image of the Flye graph"
QT_QPA_PLATFORM=offscreen run assembly Bandage image "$OUT/flye/assembly_graph.gfa" "$FIG/p1_flye_graph.png" \
  || echo "Bandage image failed (no display). Open the .gfa in Bandage on Windows instead."

log "Medaka long-read polishing (--bacteria model)"
run medaka medaka_consensus -i "$ONT_FILT" -d "$OUT/flye/assembly.fasta" -o "$OUT/medaka" \
    --bacteria -t "$THREADS" -b "$MEDAKA_BATCH"

cp "$OUT/medaka/consensus.fasta" "$OUT/p1_flye_medaka.fasta"
log "Pipeline 1 final assembly: $OUT/p1_flye_medaka.fasta (unpolished draft kept at flye/assembly.fasta)"
