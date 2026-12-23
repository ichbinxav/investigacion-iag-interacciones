#!/bin/zsh
# uso: ./py.sh programa.py argumentos   (añade solo esta carpeta al camino de búsqueda)
cd "${0:A:h}"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1; exec nice -n 5 /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -W ignore "$@"
