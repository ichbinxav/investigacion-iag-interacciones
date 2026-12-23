#!/bin/zsh
cd "${0:A:h}"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
exec "../../turno.sh" nice -n 10 /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -W ignore "$@"
