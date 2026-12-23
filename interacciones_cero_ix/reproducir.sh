#!/usr/bin/env bash
set -euo pipefail
wl=$(realpath "$1")
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat ../interacciones_cero_iii/parte_0[0-3] > "$tmp/salida.ic03"
export IC03="$tmp/salida.ic03"
g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC core.cpp -o core.so
python factors.py
python test.py "$wl"
python controls.py "$wl"
