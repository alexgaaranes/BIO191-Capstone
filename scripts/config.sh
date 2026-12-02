#!/usr/bin/env bash
# Shared settings for every pipeline script. Edit here, not in the scripts.
# Sourced by the other scripts; never run this file directly.

# ---- Project paths --------------------------------------------------------
PROJECT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RAW="$PROJECT/data/raw"            # symlinks to "ont and illumina reads (from FIC)/"
CLEAN="$PROJECT/data/clean"        # filtered / trimmed reads (made by 01_read_qc.sh)
RES="$PROJECT/results"
DB="$PROJECT/databases"            # BUSCO, CheckM2, AMRFinder, reference downloads
FIG="$PROJECT/figures"
TABLES="$PROJECT/report/tables"
LOGS="$PROJECT/logs"

SAMPLE="VH59KT_2"                  # sample VH59KT_2_sample_2_Bud11

# ---- Inputs (full depth: NO subsampling) -----------------------------------
ILL_R1="$RAW/illumina_R1.fastq.gz"
ILL_R2="$RAW/illumina_R2.fastq.gz"
ONT_RAW="$RAW/ont.fastq.gz"

TRIM_R1="$CLEAN/trim_R1.fastq.gz"
TRIM_R2="$CLEAN/trim_R2.fastq.gz"
ONT_FILT="$CLEAN/ont_filtered.fastq.gz"

# ---- Compute (8 GB laptop, WSL capped at 6 GB + 24 GB swap) ----------------
THREADS="${THREADS:-6}"            # override per run: THREADS=4 bash scripts/...; lower if WSL is unresponsive
MEM_GB="${MEM_GB:-5}"              # hard cap passed to SPAdes / Unicycler (GB); overridable the same way

# ---- Tool settings adapted from BIO191_assembly_pipelines.html -------------
FLYE_MODE="${FLYE_MODE:---nano-hq}"              # reads are R10.4.1, Dorado SUP v4.3.0 (~Q21);
                                   # the handout's --nano-raw is for old Q12 reads
FILTLONG_MIN_LEN=1000
FILTLONG_KEEP_PCT=95
FASTP_MIN_LEN=50
MEDAKA_BATCH=50                    # smaller batches = less RAM (default 100)
RUN_PYPOLCA=0                      # 1 = extra "going further" polish after Polypolish

# ---- Filled in AFTER MiGA identifies the organism (see GUIDE.md, Part 6) ----
REF_ACCESSION="GCF_015910705.1"   # R. solanacearum type strain NCPPB 325 (ANI 96.17%); species from PubMLST rMLST + skani
REF="$DB/reference/ref.fna"        # written by 07_get_reference.sh
BUSCO_LINEAGE="burkholderiaceae_odb12"   # Ralstonia = Burkholderiaceae; auto-lineage misplaced it (Verrucomicrobiota)
AMR_ORGANISM=""                    # AMRFinder --organism, only if supported (amrfinder -l)

# ---- Chosen after the QC comparison (GUIDE.md, Part 5) ---------------------
# One of: p1_flye_medaka  p2_flye_polypolish  p3_spades  p4_unicycler
FINAL_PIPELINE="p2_flye_polypolish"   # chosen 2026-12-02 after the QC comparison

mkdir -p "$CLEAN" "$RES" "$DB" "$FIG" "$TABLES" "$LOGS"

# ---- Step logging (for the guide and the report's Methods) ----------------
# Every script that sources this file gets:
#   logs/<script>_<timestamp>.log  full console output (stdout + stderr)
#   logs/RUN_JOURNAL.md            human-readable record: step, exact command,
#                                  env, start time, duration, exit status
SCRIPT_NAME="$(basename "${0%.sh}")"
STAMP="$(date '+%Y%m%d_%H%M%S')"
SCRIPT_LOG="$LOGS/${SCRIPT_NAME}_${STAMP}.log"
JOURNAL="$LOGS/RUN_JOURNAL.md"
[ -f "$JOURNAL" ] || printf '# Run journal - %s\n\nWritten automatically by scripts/config.sh. One section per script run.\n' "$SAMPLE" > "$JOURNAL"
if [ -z "${BIO191_LOGGING:-}" ]; then
  export BIO191_LOGGING=1
  exec > >(tee -a "$SCRIPT_LOG") 2>&1
  printf '\n## %s - %s\n\n- Host: %s, %s CPUs, %s RAM visible to WSL\n- Settings: THREADS=%s MEM_GB=%s FLYE_MODE=%s\n- Console log: `%s`\n\n' \
    "$SCRIPT_NAME" "$(date '+%F %T')" "$(hostname)" "$(nproc)" "$(free -h | awk '/Mem:/{print $2}')" \
    "$THREADS" "$MEM_GB" "$FLYE_MODE" "${SCRIPT_LOG#$PROJECT/}" >> "$JOURNAL"
  trap 'rc=$?; printf -- "- **Script finished %s with exit %s**\n" "$(date "+%F %T")" "$rc" >> "$JOURNAL"' EXIT
fi

# ---- Helpers ---------------------------------------------------------------
# log MSG          -> timestamped step header on screen + a step line in the journal
log() {
  printf '\n[%s] %s\n' "$(date '+%F %T')" "$*"
  printf -- '- [%s] **%s**\n' "$(date '+%T')" "$*" >> "$JOURNAL"
}
# run ENV CMD...   -> run CMD inside micromamba env bio191-ENV; the exact command,
#                     duration and exit status are written to the journal
run() {
  local env="$1"; shift
  local t0=$SECONDS rc=0 cmd
  cmd="$(printf '%q ' "$@")"; cmd="${cmd% }"; cmd="${cmd//$PROJECT\//}"
  printf '  - `[%s]` `%s`\n' "bio191-$env" "$cmd" >> "$JOURNAL"
  micromamba run -n "bio191-$env" "$@" || rc=$?
  local d=$(( SECONDS - t0 ))
  printf '    - exit %s, %dh %02dm %02ds\n' "$rc" $((d/3600)) $((d%3600/60)) $((d%60)) >> "$JOURNAL"
  return $rc
}
need() { for f in "$@"; do [ -s "$f" ] || { echo "Missing input: $f" >&2; exit 1; }; done; }
