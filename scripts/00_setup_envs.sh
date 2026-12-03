#!/usr/bin/env bash
# Create one micromamba environment per tool group (avoids dependency clashes).
# Usage: bash scripts/00_setup_envs.sh            # all envs
#        bash scripts/00_setup_envs.sh qc spades  # only some
set -uo pipefail
cd "$(dirname "$0")/.."

ENVS=("$@")
[ ${#ENVS[@]} -eq 0 ] && ENVS=(qc assembly medaka spades unicycler quast busco checkm2 annot plots structure)

status=0
for e in "${ENVS[@]}"; do
  if micromamba env list | awk '{print $1}' | grep -qx "bio191-$e"; then
    echo "== bio191-$e already exists, updating"
    micromamba update -y -n "bio191-$e" -f "envs/$e.yml" || status=1
  else
    echo "== creating bio191-$e"
    micromamba create -y -f "envs/$e.yml" || { echo "!! bio191-$e FAILED"; status=1; }
  fi
done
exit $status
