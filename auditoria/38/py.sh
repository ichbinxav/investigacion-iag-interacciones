#!/bin/sh
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
exec nice -n 19 perl -e 'alarm 39; exec @ARGV' /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -W ignore -I -B "$@"
