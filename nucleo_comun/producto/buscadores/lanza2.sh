#!/bin/zsh
# tope de 28 s de CPU por conjunto
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -t 28; echo "turno $(date +%T)"
exec /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python rivales2.py $1
