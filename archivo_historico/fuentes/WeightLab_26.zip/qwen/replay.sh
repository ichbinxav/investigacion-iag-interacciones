#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
export WL26_ROOT="${WL26_ROOT:-$PWD/weights}"
g++ -O3 -march=native -ffast-math -fopenmp -fPIC -shared three.cpp -o three.so
g++ -O3 -std=c++17 -fopenmp -fPIC -shared codec.cpp -o libwl22.so
python -u replay.py
