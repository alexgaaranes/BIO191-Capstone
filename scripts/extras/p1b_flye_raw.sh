#!/usr/bin/env bash
# Pipeline 1b - variant of Pipeline 1 with the handout's literal Flye mode (--nano-raw).
# Added 2026-12-02: --nano-hq split the 3.26 Mb replicon at a 116.7 kb element that read evidence
# shows is integrated in most cells (02b_structure_check.sh); --nano-raw keeps the majority structure.
# The handout marks Medaka "optional / own data only". Our reads record their basecaller
# (dna_r10.4.1_e8.2_400bps_sup@v4.3.0), so Medaka can pick a matching model.
set -euo pipefail
export FLYE_MODE="--nano-raw"   # must be set before config.sh so the journal header records it
source "$(dirname "$0")/../config.sh"
need "$ONT_FILT"
OUT="$RES/extras/p1b_flye_raw"; mkdir -p "$OUT"

if [ ! -s "$OUT/flye/assembly.fasta" ]; then
  log "Flye $FLYE_MODE"
  run assembly flye $FLYE_MODE "$ONT_FILT" --out-dir "$OUT/flye" --threads "$THREADS"
fi
cat "$OUT/flye/assembly_info.txt"

log "Bandage image of the Flye graph"
QT_QPA_PLATFORM=offscreen run assembly Bandage image "$OUT/flye/assembly_graph.gfa" "$FIG/extras/p1b_flye_raw_graph.png" \
  || echo "Bandage image failed (no display). Open the .gfa in Bandage on Windows instead."

log "Medaka long-read polishing (--bacteria model)"
run medaka medaka_consensus -i "$ONT_FILT" -d "$OUT/flye/assembly.fasta" -o "$OUT/medaka" \
    --bacteria -t "$THREADS" -b "$MEDAKA_BATCH"

cp "$OUT/medaka/consensus.fasta" "$OUT/p1b_flye_raw_medaka.fasta"
log "Pipeline 1b final assembly: $OUT/p1b_flye_raw_medaka.fasta (unpolished draft kept at flye/assembly.fasta)"
