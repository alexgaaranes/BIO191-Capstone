#!/usr/bin/env bash
# Pipeline 1c - Medaka on the first run's Flye assembly (Flye 2.9.6 --nano-raw, same filtered reads),
# the only assembly with the element INTEGRATED in a single closed 3,257,901 bp chromosome.
# Read evidence (02b_structure_check.sh) shows the integrated form is the majority structure;
# Flye 2.9.7 (P1 --nano-hq and P1b --nano-raw) instead split it at the element.
set -euo pipefail
source "$(dirname "$0")/../config.sh"
DRAFT_SRC="$PROJECT/archive/first_run/flye/assembly.fasta"
need "$ONT_FILT" "$DRAFT_SRC"
OUT="$RES/extras/p1c_integrated"; mkdir -p "$OUT"
cp "$DRAFT_SRC" "$OUT/draft_first_run_flye.fasta"
cp "$PROJECT/archive/first_run/flye/assembly_info.txt" "$OUT/draft_first_run_assembly_info.txt"

log "Medaka long-read polishing of the first-run integrated assembly (--bacteria model)"
run medaka medaka_consensus -i "$ONT_FILT" -d "$OUT/draft_first_run_flye.fasta" -o "$OUT/medaka" \
    --bacteria -t "$THREADS" -b "$MEDAKA_BATCH"

cp "$OUT/medaka/consensus.fasta" "$OUT/p1c_integrated_medaka.fasta"
log "Pipeline 1c final assembly: $OUT/p1c_integrated_medaka.fasta"
