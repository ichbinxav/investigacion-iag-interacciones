#!/bin/bash
set -eu
g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC batch.cpp -o batch.so
