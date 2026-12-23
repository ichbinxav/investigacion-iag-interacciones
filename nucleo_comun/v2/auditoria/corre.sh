#!/bin/zsh
# uso: corre.sh programa.py argumentos…   (detrás de turno.sh, un hilo, sin escribir .pyc)
A="${0:A:h}"; NC="${A:h:h}"; cd "$NC"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
exec "$NC/turno.sh" nice -n 5 /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -W ignore -B "$A/$1" "${@:2}"
