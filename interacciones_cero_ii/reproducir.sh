#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unzip -q ../archivo_historico/originales/Interacciones_IX.zip -d "$tmp/IX"
cat wl7_0[0-9] > "$tmp/WL7.zip"
(cd "$tmp" && echo 'da61a7306a9c05e1d19698cb79ca961969788faf18b697b36ec554ff1aaca9b6  WL7.zip' | sha256sum -c - && unzip -q WL7.zip && bash setup.sh)
python3 datos.py "$tmp/IX"
python3 pesos.py "$tmp"
python3 control.py
