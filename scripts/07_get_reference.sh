#!/usr/bin/env bash
# Part 6b - After MiGA (TypeMat) names the organism: download the closest type-strain genome
# so QUAST can measure misassemblies / indels / mismatches against it.
# Set REF_ACCESSION in config.sh first (or pass it: bash scripts/07_get_reference.sh GCF_xxx).
set -euo pipefail
source "$(dirname "$0")/config.sh"
ACC="${1:-$REF_ACCESSION}"
[ -n "$ACC" ] || { echo "Set REF_ACCESSION in scripts/config.sh or pass an accession."; exit 1; }
D="$DB/reference"; mkdir -p "$D"

log "Downloading reference $ACC from NCBI Datasets"
run quast datasets download genome accession "$ACC" --include genome --filename "$D/ref.zip"
rm -rf "$D/ncbi" && unzip -q -o "$D/ref.zip" -d "$D/ncbi"
cat "$D"/ncbi/ncbi_dataset/data/"$ACC"*/*_genomic.fna > "$REF"
grep '>' "$REF"
echo "$ACC" > "$D/ACCESSION.txt"
log "Reference ready at databases/reference/ref.fna. Now re-run: bash scripts/06_assembly_qc.sh"
echo "Caution: a type strain is a different strain. Treat indels/mismatches vs it as a relative"
echo "comparison between pipelines, not as absolute error rates (see GUIDE.md)."
