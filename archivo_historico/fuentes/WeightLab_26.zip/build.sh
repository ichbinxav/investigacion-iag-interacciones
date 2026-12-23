#!/bin/bash
set -euo pipefail
g++ -O3 -shared -fPIC rans.cpp -o rans.so
for m in gptq flex; do
 g++ -O3 -march=native -ffast-math -fopenmp -fPIC -shared "$m.cpp" -o "_$m.so"
done
g++ -std=c++17 -O3 -march=native -fPIC -shared -fopenmp lattice.cc -o _lat.so
g++ -O3 -std=c++17 -shared -fPIC entropy.cc -o _ent.so
