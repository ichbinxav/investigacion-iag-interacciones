#!/bin/bash
set -eu
g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC filtro.cpp -o filtro.so
g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC ../interacciones_cero_ix/core.cpp -o core.so
