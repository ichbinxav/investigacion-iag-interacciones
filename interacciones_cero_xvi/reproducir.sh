#!/usr/bin/env bash
set -euo pipefail
wl=$(realpath "$1")
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat ../interacciones_cero_iii/parte_0[0-3] > "$tmp/salida.ic03"
export IC03="$tmp/salida.ic03"
(cd ../interacciones_cero_xiv && bash build.sh)
(cd ../interacciones_cero_xv && bash build.sh)
bash build.sh
for p in adversarial limites medir contraste pares adversarial_b limites_b;do python "$p.py" "$wl";done
