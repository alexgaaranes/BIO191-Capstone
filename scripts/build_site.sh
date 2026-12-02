#!/usr/bin/env bash
# Copy the latest figures and tables into docs/ (the GitHub Pages folder).
# GitHub Pages only serves files inside docs/, so the page cannot link to figures/ directly.
# Run after any step that changes figures/ or report/tables/, then commit docs/.
#   bash scripts/build_site.sh
# Read-only on everything outside docs/; safe to run while pipelines are running.
set -euo pipefail
cd "$(dirname "$0")/.."
D=docs
mkdir -p "$D/assets/figures/extras" "$D/data/extras"

copied=0
for f in figures/*.png figures/*.svg figures/extras/*.png figures/extras/*.svg; do
  [ -f "$f" ] || continue
  dest="$D/assets/figures/${f#figures/}"
  if ! cmp -s "$f" "$dest" 2>/dev/null; then cp "$f" "$dest"; echo "figure  $f"; copied=$((copied + 1)); fi
done
for f in report/tables/*.tsv report/tables/extras/*.tsv; do
  [ -f "$f" ] || continue
  dest="$D/data/${f#report/tables/}"
  tmp="$(mktemp)"; sed "s|$PWD/||g" "$f" > "$tmp"   # strip this PC's absolute paths from public copies
  if ! cmp -s "$tmp" "$dest" 2>/dev/null; then mv "$tmp" "$dest"; echo "table   $f"; copied=$((copied + 1)); else rm -f "$tmp"; fi
done
echo "Updated $copied file(s) in $D/. Edit $D/index.html for new text, then commit $D/."
