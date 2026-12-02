#!/usr/bin/env bash
# Finish the four required pipelines unattended (P1 and P2 are already done):
#   P3 SPAdes -> P4 Unicycler -> QC comparison of the four core assemblies.
# Run detached:  setsid nohup bash scripts/run_core.sh > logs/run_core.log 2>&1 < /dev/null &
# Heavy steps retry with fewer threads after a failure (usually out of memory).
# Each script logs itself to logs/RUN_JOURNAL.md; one summary line per attempt goes to
# logs/overnight_status.tsv. Optional extras live in scripts/extras/ and are not run here.
set -uo pipefail
cd "$(dirname "$0")/.."
STATUS=logs/overnight_status.tsv
[ -f "$STATUS" ] || printf 'time\tstep\tattempt\tthreads\texit\n' > "$STATUS"
note() { printf '%s\t%s\t%s\t%s\t%s\n' "$(date '+%F %T')" "$1" "$2" "$3" "$4" >> "$STATUS"; }

step() {  # step NAME SCRIPT THREADS...  -> one attempt per thread value until success
  local name=$1 script=$2; shift 2
  local i=0 rc=1
  for t in "$@"; do
    i=$((i + 1))
    THREADS=$t bash "scripts/$script" > /dev/null 2>&1; rc=$?
    note "$name" "$i" "$t" "$rc"
    [ $rc -eq 0 ] && return 0
    sleep 30
  done
  return $rc
}

note core_runner_started - - 0
step p3_spades    04_p3_spades.sh 6 4 3
step p4_unicycler 05_p4_unicycler.sh 6 4
step qc_core      06_assembly_qc.sh 6 4
note core_done - - 0
