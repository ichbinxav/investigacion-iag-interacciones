#!/bin/zsh
# un proceso, con turno. uso: ./corre.sh programa.py args
cd "${0:A:h}"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
exec ../../turno.sh /usr/bin/perl -e 'alarm 58; exec @ARGV' /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python "$@"
