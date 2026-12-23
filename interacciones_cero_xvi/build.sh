set -eu
python generar.py
g++ -I../interacciones_cero_xi -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC xvi.cpp -o xvi.so
python inversa.py
g++ -I../interacciones_cero_xi -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC inversa.cpp -o inversa.so
