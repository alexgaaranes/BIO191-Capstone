#!/usr/bin/env bash
# Part 8 - Handout Step 5 (resistance, virulence, typing) on the Bakta *web* output.
# First download the Bakta web results into results/annotation/bakta_web/ (GUIDE.md, Part 7a).
set -euo pipefail
source "$(dirname "$0")/config.sh"
B="$RES/annotation/bakta_web"
FAA="$(ls "$B"/*.faa | head -1)"; FNA="$(ls "$B"/*.fna | head -1)"; GFF="$(ls "$B"/*.gff3 | head -1)"
need "$FAA" "$FNA" "$GFF"
OUT="$RES/annotation/gene_searches"; mkdir -p "$OUT"

log "AMRFinderPlus database update"
run annot amrfinder -u
ORG=(); [ -n "$AMR_ORGANISM" ] && ORG=(--organism "$AMR_ORGANISM")
log "AMRFinderPlus (--plus${AMR_ORGANISM:+, organism $AMR_ORGANISM})"
run annot amrfinder -p "$FAA" -n "$FNA" -g "$GFF" --annotation_format bakta "${ORG[@]}" --plus \
    --threads "$THREADS" -o "$OUT/amrfinder.tsv"

log "ABRicate: VFDB (virulence) and CARD (resistance, cross-check)"
run annot bash -c "abricate --db vfdb '$FNA' > '$OUT/vfdb.tsv'"
run annot bash -c "abricate --db card '$FNA' > '$OUT/card.tsv'"

log "mlst (detects the scheme automatically; '-' means no scheme for this species)"
run annot bash -c "mlst '$FNA' > '$OUT/mlst.tsv'"
cat "$OUT/mlst.tsv"
log "Done: results/annotation/gene_searches/"
