#!/usr/bin/env bash
# Part 1 - Read QC, filtering and trimming (handout: Pipeline 1 Step 1, Pipeline 3 Step 1).
# Shared by all four pipelines. NO subsampling: the full read sets are used.
set -euo pipefail
source "$(dirname "$0")/config.sh"
need "$ILL_R1" "$ILL_R2" "$ONT_RAW"
OUT="$RES/01_read_qc"; mkdir -p "$OUT"

log "NanoPlot on raw nanopore reads"
run qc NanoPlot --fastq "$ONT_RAW" --outdir "$OUT/nanoplot_raw" --threads "$THREADS"

log "Filtlong: drop reads < ${FILTLONG_MIN_LEN} bp and keep the best ${FILTLONG_KEEP_PCT}% of bases"
run qc bash -c "filtlong --min_length $FILTLONG_MIN_LEN --keep_percent $FILTLONG_KEEP_PCT '$ONT_RAW' | pigz -p $THREADS > '$ONT_FILT'"

log "NanoPlot on filtered nanopore reads"
run qc NanoPlot --fastq "$ONT_FILT" --outdir "$OUT/nanoplot_filtered" --threads "$THREADS"

log "FastQC on raw Illumina reads"
mkdir -p "$OUT/fastqc_raw"
run qc fastqc -t "$THREADS" "$ILL_R1" "$ILL_R2" --outdir "$OUT/fastqc_raw"

log "fastp: adapter + quality trimming"
mkdir -p "$OUT/fastp"
run qc fastp -i "$ILL_R1" -I "$ILL_R2" -o "$TRIM_R1" -O "$TRIM_R2" \
    --detect_adapter_for_pe --length_required "$FASTP_MIN_LEN" --thread "$THREADS" \
    -h "$OUT/fastp/fastp.html" -j "$OUT/fastp/fastp.json"

log "FastQC on trimmed Illumina reads"
mkdir -p "$OUT/fastqc_trimmed"
run qc fastqc -t "$THREADS" "$TRIM_R1" "$TRIM_R2" --outdir "$OUT/fastqc_trimmed"

log "Read statistics table"
run qc seqkit stats -a -T -j "$THREADS" "$ONT_RAW" "$ONT_FILT" "$ILL_R1" "$ILL_R2" "$TRIM_R1" "$TRIM_R2" \
    > "$TABLES/read_stats.tsv"
cat "$TABLES/read_stats.tsv"
log "Done. Depth = total bases / genome size (~5.6 Mb)."
