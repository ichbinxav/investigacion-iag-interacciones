#!/bin/zsh
cd "${0:A:h}"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
../../turno.sh /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python cierre.py & p=$!
( for k in {1..54}; do sleep 10; [[ -s cierre.txt ]] && exit; kill -0 $p 2>/dev/null || exit; done; kill $p; echo "sin turno en 9 min" ) &
w=$!; wait $p; echo salida $?
