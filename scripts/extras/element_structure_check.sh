#!/usr/bin/env bash
# Pipeline 1 follow-up: is the 118.6 kb element (Flye --nano-hq contig_4) integrated in the
# chromosome, excised as a free circle, or both? Maps the filtered ONT reads to the first run's
# single 3,257,901 bp circle ("integrated" model) and counts reads per structure.
set -euo pipefail
source "$(dirname "$0")/../config.sh"
O="$RES/extras/structure_check"; mkdir -p "$O"
need "$ONT_FILT" "$PROJECT/archive/first_run/flye/assembly.fasta" "$RES/p1_flye/flye/assembly.fasta"

log "Integrated model = first-run contig_1; locate the element (Flye --nano-hq contig_4) in it"
run qc seqkit grep -p contig_1 "$PROJECT/archive/first_run/flye/assembly.fasta" -o "$O/integrated_ref.fasta"
run qc seqkit grep -p contig_4 "$RES/p1_flye/flye/assembly.fasta" -o "$O/element.fasta"
run medaka bash -c "minimap2 -c -x asm5 '$O/integrated_ref.fasta' '$O/element.fasta' > '$O/element_vs_integrated.paf'"
read -r L R < <(awk '$12>=20{print $8, $9; exit}' "$O/element_vs_integrated.paf")
echo "Element borders in the integrated model: L=$L R=$R"

log "Map filtered ONT reads to the integrated model (primary + supplementary alignments)"
run medaka bash -c "minimap2 -x map-ont --secondary=no -t $THREADS '$O/integrated_ref.fasta' '$ONT_FILT' > '$O/reads_vs_integrated.paf'"

log "Count reads per structure"
run plots python "$PROJECT/scripts/extras/junction_reads.py" "$O/reads_vs_integrated.paf" "$L" "$R" "$TABLES/extras/element_junction_reads.tsv"
rm -f "$O/reads_vs_integrated.paf"   # ~100 MB; re-creatable
log "Done: report/tables/extras/element_junction_reads.tsv"
