#!/usr/bin/env bash
# Write every tool version to report/tables/tool_versions.tsv (for the report's Methods).
set -uo pipefail
source "$(dirname "$0")/config.sh"
OUTF="$TABLES/tool_versions.tsv"
printf 'environment\ttool\tversion\n' > "$OUTF"
v() { local env=$1 tool=$2; shift 2
  local ver; ver="$(micromamba run -n "bio191-$env" "$@" 2>&1 | grep -m1 -oE '[0-9]+\.[0-9]+(\.[0-9]+)?[a-z0-9.-]*' || true)"
  printf 'bio191-%s\t%s\t%s\n' "$env" "$tool" "${ver:-not installed}" >> "$OUTF"; }
v qc NanoPlot NanoPlot --version;        v qc Filtlong filtlong --version
v qc FastQC fastqc --version;            v qc fastp fastp --version
v qc SeqKit seqkit version
v assembly Flye flye --version;          v assembly BWA bash -c 'bwa 2>&1 | grep Version'
v assembly samtools samtools --version;  v assembly Polypolish polypolish --version
v assembly Pypolca pypolca --version;    v assembly Bandage Bandage --version
v medaka Medaka medaka --version;        v spades SPAdes spades.py --version
v unicycler Unicycler unicycler --version
v quast QUAST quast.py --version;        v quast skani skani --version
v quast ncbi-datasets datasets --version
v busco BUSCO busco --version;           v checkm2 CheckM2 checkm2 --version
v annot AMRFinderPlus amrfinder --version; v annot ABRicate abricate --version
v annot mlst mlst --version
v plots pyCirclize python -c 'import pycirclize; print(pycirclize.__version__)'
column -t -s $'\t' "$OUTF"
echo "Web tools (record by hand in GUIDE.md / report): Bakta web + DB version, BV-BRC RASTk, MiGA TypeMat release."
