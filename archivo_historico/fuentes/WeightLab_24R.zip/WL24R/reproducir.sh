#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-5} OPENBLAS_NUM_THREADS=1
g++ -O3 -std=c++17 -fopenmp exact.cpp -o exact
g++ -O3 -std=c++17 -fopenmp -fPIC -shared codec.cpp -o libwl22.so
python run.py > run.log
python experiment.py > multi.log
python wide_run.py > wide.log
python controles.py > controls.log
python verificar.py > audit.txt
cat controls.log audit.txt
