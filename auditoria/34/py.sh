#!/bin/zsh
# un hilo, prioridad minima, tope de 38 s
exec perl -e 'alarm 38; exec @ARGV' nice -n 19 env OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -W ignore -I -B "$@"
