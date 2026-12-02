#!/usr/bin/env bash
# Build the editable Word version of the report from report/report.md (figures embedded).
# Open the .docx in Word or Google Docs, finish the [TO FILL] / [PENDING] parts, then export to PDF.
#   bash scripts/build_report.sh
set -euo pipefail
source "$(dirname "$0")/config.sh"
SRC="$PROJECT/report/report.md"
OUT="$PROJECT/report/BIO191_capstone_report_draft.docx"
need "$SRC"

log "pandoc: report.md -> Word (figures embedded, table of contents)"
run report pandoc "$SRC" --from markdown --to docx --toc --toc-depth=2 \
    --resource-path="$PROJECT/report" -o "$OUT"
ls -la "$OUT"
log "Report draft: report/BIO191_capstone_report_draft.docx"
