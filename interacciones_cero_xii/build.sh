set -eu
python generar.py
for v in xii ../interacciones_cero_xi/filtro;do
 g++ -I../interacciones_cero_xi -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC "$v.cpp" -o "${v##*/}.so"
done
