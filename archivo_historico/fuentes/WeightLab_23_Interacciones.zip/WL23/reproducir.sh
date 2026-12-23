#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
g++ -O3 -fopenmp -fPIC -shared codec.cpp -o libwl22.so
python3 verificar.py data
for i in experimento replica control compact; do python3 "$i.py" data > "$i.replay.log"; done
python3 verificar.py data
python3 audit.py data
