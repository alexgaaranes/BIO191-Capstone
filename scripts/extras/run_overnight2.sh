#!/usr/bin/env bash
# Replacement overnight chain (2026-12-02 ~08:35), started after the element structure check:
#   wait for the running Pipeline 2 -> P1b (Flye --nano-raw + Medaka) -> P2b (Polypolish)
#   -> preliminary QC (so a comparison exists by morning) -> P3 SPAdes -> P4 Unicycler -> final QC
# Same retry/logging behaviour as run_overnight.sh; one summary line per step in
# logs/overnight_status.tsv.
set -uo pipefail
cd "$(dirname "$0")/.."
S=scripts
STATUS=logs/overnight_status.tsv
[ -f "$STATUS" ] || printf 'time\tstep\tattempt\tthreads\texit\n' > "$STATUS"
note() { printf '%s\t%s\t%s\t%s\t%s\n' "$(date '+%F %T')" "$1" "$2" "$3" "$4" >> "$STATUS"; }

step() {  # step NAME SCRIPT THREADS...  -> one attempt per thread value until success
  local name=$1 script=$2; shift 2
  local i=0 rc=1
  for t in "$@"; do
    i=$((i + 1))
    THREADS=$t bash "$S/$script" > /dev/null 2>&1; rc=$?
    note "$name" "$i" "$t" "$rc"
    [ $rc -eq 0 ] && return 0
    sleep 30
  done
  return $rc
}

note runner2_started - - 0
while pgrep -f "scripts/03_p2_polypolish.sh" > /dev/null; do sleep 60; done
if [ -s results/p2_polypolish/p2_flye_polypolish.fasta ]; then note p2_polypolish 1 6 0
else note p2_polypolish 1 6 1; step p2_polypolish_retry 03_p2_polypolish.sh 4; fi

step p1b_flye_raw    02c_p1b_flye_raw.sh 6 4
step p2b_polypolish  03b_p2b_polypolish.sh 6 4
step qc_preliminary  06_assembly_qc.sh 6 4
step p3_spades       04_p3_spades.sh 6 4 3
step p4_unicycler    05_p4_unicycler.sh 6 4
step qc_final        06_assembly_qc.sh 6 4
note overnight_done - - 0
