#!/bin/bash
set -euo pipefail
export WLSRC="${WLSRC:-$PWD/raw}" WLOUT="${WLOUT:-$PWD/packed}"
test ! -e "$WLOUT" || { echo "Use a fresh WLOUT for a new training run"; exit 1; }
export OPENBLAS_NUM_THREADS=5 OMP_NUM_THREADS=5
g++ -O3 -march=native -ffast-math -fopenmp -fPIC -shared kernel.cpp -o kernel.so
g++ -std=c++17 -O3 -march=native -fPIC -shared -fopenmp lattice.cc -o _lat.so
g++ -std=c++17 -O3 -march=native -fPIC -shared -fopenmp entropy.cc -o _ent.so
python -u prepare.py
python -u vocab.py
python -u init.py
python -u vocab.py head
python package.py --meta
WLSTOP=1 python -u blocks.py
export OMP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE
OPENBLAS_NUM_THREADS=6 WLSTOP=7 python -u runfast.py
python -u lean.py
OPENBLAS_NUM_THREADS=3 python -u matched.py
OPENBLAS_NUM_THREADS=3 python -u replay.py
python -u patch.py
python -u scoring.py past main extra check
python package.py
python temperature.py
OPENBLAS_NUM_THREADS=1 python certificate.py "$WLOUT"
python analyze.py --fresh
