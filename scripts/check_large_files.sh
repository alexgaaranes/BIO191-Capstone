#!/usr/bin/env bash
# Refuse to commit large files. Runs automatically as the pre-commit hook
# (.githooks/pre-commit, enabled with: git config core.hooksPath .githooks).
# Manual use:  bash scripts/check_large_files.sh            # checks staged files
#              LIMIT_MB=20 bash scripts/check_large_files.sh
# GitHub warns at 50 MB and rejects files over 100 MB; a Pages site should stay well under 1 GB.
set -uo pipefail
LIMIT_MB="${LIMIT_MB:-25}"
limit=$((LIMIT_MB * 1024 * 1024))
bad=0; total=0
while IFS= read -r -d '' f; do
  [ -f "$f" ] || continue
  size=$(stat -c %s "$f")
  total=$((total + size))
  if [ "$size" -gt "$limit" ]; then
    printf 'TOO LARGE (%5.1f MB > %s MB): %s\n' "$(awk -v s=$size 'BEGIN{print s/1048576}')" "$LIMIT_MB" "$f"
    bad=1
  fi
  case "$f" in
    *.fastq|*.fq|*.fastq.gz|*.fq.gz|*.sam|*.bam|*.pod5|*.fast5)
      echo "RAW DATA FILE: $f"; bad=1 ;;
  esac
done < <(git diff --cached --name-only --diff-filter=AM -z)

if [ "$bad" -ne 0 ]; then
  echo "Commit blocked. Unstage with: git restore --staged <file>, and add a .gitignore rule."
  echo "(To override once on purpose: git commit --no-verify)"
  exit 1
fi
printf 'Large-file check OK (%.1f MB staged).\n' "$(awk -v s=$total 'BEGIN{print s/1048576}')"
