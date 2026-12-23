#!/bin/zsh
# uso: ./corre.sh a (desarrollo) | a2 (examen) | b | c
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
exec perl -e 'alarm 30; exec @ARGV' /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python prueba_$1.py
