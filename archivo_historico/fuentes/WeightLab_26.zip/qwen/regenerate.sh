#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
export WL26_ROOT="${WL26_ROOT:-$PWD/weights}"
g++ -O3 -march=native -ffast-math -fopenmp -fPIC -shared three.cpp -o three.so
g++ -O3 -std=c++17 -fopenmp -fPIC -shared codec.cpp -o libwl22.so
g++ -O3 -march=native -ffast-math -fopenmp -fPIC -shared fast.cpp -o fast.so
python fetch.py
python -c 'from block import inputs,np;np.save("inputs.npy",inputs())'
python -u block.py
python -u stream.py
python report.py
python -u tablemix.py
python -u prepack.py
python -u evalmix.py
