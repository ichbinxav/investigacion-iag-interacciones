#!/bin/zsh
cd "${0:A:h}"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
exec perl -e 'alarm 540; exec @ARGV' ../../turno.sh perl -e 'alarm 45; exec @ARGV' /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python comprueba.py
