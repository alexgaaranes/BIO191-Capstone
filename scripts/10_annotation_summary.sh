#!/usr/bin/env bash
# Part 9 - Tables and figures from the web annotations (Bakta web, BV-BRC RASTk).
set -euo pipefail
source "$(dirname "$0")/config.sh"
B="$RES/annotation/bakta_web"
GBFF="$(ls "$B"/*.gbff 2>/dev/null | head -1 || true)"
need "$GBFF"

log "Feature summary, functional annotation table, COG counts (Bakta) + RASTk comparison"
run plots python "$PROJECT/scripts/summarize_annotation.py" "$B" "$TABLES" "$RES/annotation/rastk"

log "Circular genome map from the Bakta GenBank file"
run plots python "$PROJECT/scripts/genome_map.py" "$GBFF" "$FIG/genome_map.png"
log "Done: report/tables/ and figures/genome_map.png"
