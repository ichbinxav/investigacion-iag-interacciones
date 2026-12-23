#!/bin/bash
set -eu
mkdir -p temporal resultados
for base in seleccion tc19; do
 g++ -std=c++17 -O3 -march=native -ffast-math -fopenmp -fPIC -shared "$base.cpp" -o "temporal/$base.so"
done
g++ -std=c++17 -O3 -march=native -fopenmp -fPIC -shared gemm.cpp -o temporal/gemm.so
