#!/bin/zsh
# uso: ./corre.sh programa.py [argumentos]
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMBA_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
exec /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -I -B "$@"
