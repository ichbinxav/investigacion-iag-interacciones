#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
orig=../archivo_historico
unzip -q "$orig/originales/Interacciones_IX.zip" -d "$tmp/IX"
python3 - "$orig" "$tmp" <<'PY'
from pathlib import Path
import sys,hashlib,zipfile
root,d=map(Path,sys.argv[1:])
z=d/'WeightLab_23_Interacciones.zip'
with z.open('xb') as f:
    for p in sorted((root/'recuperacion').glob('wl23_[0-9][0-9]')):
        f.write(p.read_bytes())
assert hashlib.sha256(z.read_bytes()).hexdigest()=='7130d060e6d95fc2b67e6b83171fb38c6375bd698201e842299b1aaf4f2d1002'
zipfile.ZipFile(z).extractall(d)
PY
(cd "$tmp/WL23" && sha256sum -c MANIFEST.sha256 && g++ -O3 -fopenmp -fPIC -shared codec.cpp -o libwl22.so)
g++ -std=c++17 -O3 pix.cpp -o pix
python3 pruebas.py "$tmp/IX" "$tmp/WL23"
