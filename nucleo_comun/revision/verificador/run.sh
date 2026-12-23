#!/bin/zsh
# uso: run.sh guion args…  (turno + un hilo + sin .pyc), con el directorio de trabajo en esta carpeta
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
exec ../../turno.sh nice /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -W ignore "$@"
