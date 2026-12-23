#!/bin/zsh
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -W ignore $1.py 2>&1 | tee $1.txt
