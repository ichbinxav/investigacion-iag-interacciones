#!/bin/bash
# Monta en una carpeta temporal NUEVA lo que necesitan las pruebas. No toca el original. uso: preparar.sh CARPETA_NUEVA
set -euo pipefail
P="$(cd "$(dirname "$0")" && pwd)"; C=/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs
mkdir "$1"; cd "$1"; mkdir out mini mini/data r fix py70; cp "$P"/*.py "$P/../corregidos/cargador22.py" .
cp -R "$C/WeightLab_22_UNIFIED" "$C/Leonardo_Jobs" out/; cp -R out fixout
cp "$P"/../corregidos/{launch_control,dispatch22}.py fixout/WeightLab_22_UNIFIED/
cp out/WeightLab_22_UNIFIED/codec.py "$P/../corregidos/run_model.py" "$P/../corregidos/codec.cpp" fix/
for d in out/WeightLab_22_UNIFIED fix; do clang++ -std=c++17 -O3 -fPIC -shared $d/codec.cpp -o $d/libwl22.so 2>/dev/null; done
Z="$HOME/Downloads/WeightLab_Cancelacion.zip"; for f in safe_hold.npy improved/negative_hold.npy improved/holdmetrics.npy; do unzip -p "$Z" $f > py70/$(basename $f); done
echo "Listo. Orden: pythia63.py | prueba_codec.py out/WeightLab_22_UNIFIED | prueba_reintento.py out (y fixout) | entrena.py 33 0 (repetir hasta 'guardado') | dano_por_tensor.py mini/m0 | lote.py dev mini/m0 k1 orig:3:7 fix:3:7 | evalua.py mini/m0 r/k1/* | prueba_cargador.py r/k1/*"
