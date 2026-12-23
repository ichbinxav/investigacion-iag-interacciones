#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unzip -q ../archivo_historico/originales/Interacciones_IX.zip -d "$tmp/IX"
unzip -q ../archivo_historico/originales/Interacciones_XI.zip -d "$tmp/XI"
python3 topk.py "$tmp/XI"
python3 sensores.py "$tmp/IX"
python3 continuidad.py "$tmp/IX"
if [[ ${1:-} == --sin-pesos ]];then exit 0;fi
python3 - <<'PY'
import numpy as np
if not np._core._multiarray_umath.__cpu_features__.get('AVX512VNNI'):
    raise SystemExit('Se necesita AVX512VNNI para los kernels de esta versión.')
PY
cat ../interacciones_cero_ii/wl7_0[0-9] > "$tmp/WL7.zip"
(cd "$tmp" && echo 'da61a7306a9c05e1d19698cb79ca961969788faf18b697b36ec554ff1aaca9b6  WL7.zip' | sha256sum -c - && unzip -q WL7.zip && bash setup.sh)
cat parte_0[0-3] > salida.ic03
check_ic03(){
 echo '044d2ba76f324538c370c874bb73a3cffaa0c798c83f51fd2931b7a872532701  salida.ic03' | sha256sum -c -
}
check_ic03
for name in kernel compact preciso;do
 g++ -O3 -march=native -ffp-contract=off -std=c++17 -shared -fPIC "$name.cpp" -o "$name.so"
done
python3 neto.py "$tmp"
python3 medir.py "$tmp"
python3 compacto.py "$tmp"
check_ic03
python3 preciso.py "$tmp"
python3 auditar.py "$tmp" 16000
python3 auditar.py "$tmp" 4000000
