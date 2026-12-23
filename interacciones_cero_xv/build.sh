set -eu
python generar.py
g++ -I../interacciones_cero_xi -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC xv.cpp -o xv.so
