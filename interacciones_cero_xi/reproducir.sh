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
python adversarial.py
python universal.py
python exacto/verificar.py
python bench.py "$wl"
python generation.py "$wl"
python frontera.py "$wl"
python geo/filtro.py "$wl"
python series/trial.py
(cd dependencias && for p in ensayos electricidad ventanas minimax hiper;do python "$p.py";done)
