#!/bin/sh
# Todo lo lento, en serie, 2 hilos
cd "$(dirname "$0")"; export OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2; PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
for m in q12 o0 up6; do for b in 3 4; do NF=64 $PY -I -W ignore matrices.py $b $m comps fila+2 mcg_circ; done; done
for m in o0 up6; do $PY -I -W ignore matrices.py 3 $m exl3; done
for m in q12 o0 up6; do $PY -I -W ignore matrices.py 4 $m exl3; done
