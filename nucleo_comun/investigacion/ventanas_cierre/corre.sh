#!/bin/zsh
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
$P $1.py > $1.sal.txt 2>&1
