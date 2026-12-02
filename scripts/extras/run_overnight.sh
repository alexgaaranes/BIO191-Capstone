#!/usr/bin/env bash
# Unattended overnight chain (2026-12-02), run with nohup so it survives a closed session:
#   wait for Pipeline 1 -> element structure check -> P2 -> P3 (SPAdes) -> P4 (Unicycler) -> QC
# Each step is attempted even if an earlier one failed (QC uses whatever assemblies exist).
# Heavy assemblers are retried with fewer threads after a failure (usually out-of-memory).
# Every step logs itself to logs/RUN_JOURNAL.md; this script adds a one-line summary per step
# to logs/overnight_status.tsv.
set -uo pipefail
cd "$(dirname "$0")/.."
S=scripts
STATUS=logs/overnight_status.tsv
[ -f "$STATUS" ] || printf 'time\tstep\tattempt\tthreads\texit\n' > "$STATUS"
note() { printf '%s\t%s\t%s\t%s\t%s\n' "$(date '+%F %T')" "$1" "$2" "$3" "$4" >> "$STATUS"; }

step() {  # step NAME SCRIPT [THREADS...]  -> tries once per thread value until success
  local name=$1 script=$2; shift 2
  local tries=("$@"); [ ${#tries[@]} -eq 0 ] && tries=(6)
  local i=0 rc=1
  for t in "${tries[@]}"; do
    i=$((i + 1))
    THREADS=$t bash "$S/$script" > /dev/null 2>&1; rc=$?
    note "$name" "$i" "$t" "$rc"
    [ $rc -eq 0 ] && return 0
    sleep 30   # let memory settle before a retry
  done
  return $rc
}

# 1. Wait for Pipeline 1 (Medaka) if it is still running
while pgrep -f "scripts/02_p1_flye_medaka.sh" > /dev/null; do sleep 60; done
if [ -s results/p1_flye/p1_flye_medaka.fasta ]; then note p1_flye_medaka 1 6 0; else note p1_flye_medaka 1 6 1; fi

step structure_check 02b_structure_check.sh 6
step p2_polypolish   03_p2_polypolish.sh 6 4
step p3_spades       04_p3_spades.sh 6 4 3
step p4_unicycler    05_p4_unicycler.sh 6 4
step qc_compare      06_assembly_qc.sh 6 4
note overnight_done - - 0
