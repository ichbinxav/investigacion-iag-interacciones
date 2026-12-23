#!/usr/bin/env bash
set -euo pipefail
wl=$(realpath "$1")
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat ../interacciones_cero_iii/parte_0[0-3] > "$tmp/salida.ic03"
export IC03="$tmp/salida.ic03"
for m in motor nativo compacto flujo persistente; do
  g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC "$m.cpp" -o "lib$m.so"
done
(cd ../interacciones_cero_xviii; for m in planos temporal; do
  g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC "$m.cpp" -o "lib$m.so"
done)
python adversarial.py
python prueba_certificado.py
python final.py "$wl"
unzip -q ../archivo_historico/originales/Interacciones_XI.zip estaciones.npz -d "$tmp"
python ../interacciones_cero_iii/topk.py "$tmp"
if [[ ${2:-} == --exploratorio ]]; then
  for p in prueba prueba_nativo prueba_compacto prueba_flujo cabecera_diag; do python "$p.py" "$wl"; done
fi
