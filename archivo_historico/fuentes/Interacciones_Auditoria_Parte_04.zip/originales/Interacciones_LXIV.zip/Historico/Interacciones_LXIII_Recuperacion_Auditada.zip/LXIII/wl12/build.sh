#!/usr/bin/env bash
set -eu
g++ -O3 -std=c++17 -march=native -fopenmp -fPIC -shared lattice.cc -o _lat.so
g++ -O3 -std=c++17 -fPIC -shared entropy.cc -o _ent.so
g++ -O3 -march=native -ffast-math -fopenmp -fPIC -shared stream.cpp -o stream.so
