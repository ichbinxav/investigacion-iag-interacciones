#!/usr/bin/env bash
set -euo pipefail
wl=$(realpath "$1")
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat ../interacciones_cero_iii/parte_0[0-3] > "$tmp/salida.ic03"
export IC03="$tmp/salida.ic03"
(cd ../interacciones_cero_xiv && bash build.sh)
(cd ../interacciones_cero_xv && bash build.sh)
(cd ../interacciones_cero_xvi && bash build.sh)
(cd ../interacciones_cero_xvii && g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC motor.cpp -o libmotor.so)
for m in planos temporal gemv dinamico fino rotacion; do
  src=$m.cpp
  [[ $m == rotacion ]] && src=motor.cpp
  g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC "$src" -o "lib$m.so"
done
cp librotacion.so libmotor.so
g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC coordenadas.cpp -o libcoords.so
python adversarial.py
python prueba_final.py "$wl"
python prueba_temporal.py "$wl"
python prueba_minbytes.py "$wl"
python generacion.py "$wl"
# The exploratory controls can be rerun optionally:
# python diagnostico.py "$wl"; python prueba_coordenadas.py "$wl"; python prueba.py "$wl"
# python prueba_dinamico.py "$wl"; python prueba_fino.py "$wl"; python rapido.py "$wl"
# python piloto_planos.py "$wl"; python generacion_v1.py "$wl"; python prueba_temporal_v1.py "$wl"
