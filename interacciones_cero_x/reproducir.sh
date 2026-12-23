#!/usr/bin/env bash
set -euo pipefail
wl=$(realpath "$1")
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat ../interacciones_cero_iii/parte_0[0-3] > "$tmp/salida.ic03"
export IC03="$tmp/salida.ic03"
bash build.sh
python exact.py
python graph.py
for a in bench complete reuse;do python "$a.py" "$wl";done
