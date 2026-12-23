#!/bin/zsh
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
$PY -W ignore rapido.py > rapido.txt 2>&1; $PY -W ignore tercero.py > tercero.txt 2>&1
