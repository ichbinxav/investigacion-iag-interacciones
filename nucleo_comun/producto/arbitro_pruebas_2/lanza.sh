#!/bin/zsh
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
ulimit -t 29; echo "turno $(date +%T)"
exec /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python "$@"
