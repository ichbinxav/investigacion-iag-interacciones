#!/bin/zsh
cd "${0:A:h}"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
exec ../../turno.sh perl -e 'alarm 30; exec @ARGV' /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python pruebas.py "$1"
