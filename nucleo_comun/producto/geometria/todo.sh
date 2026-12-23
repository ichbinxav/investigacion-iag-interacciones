#!/bin/zsh
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
[[ -s juego.txt ]] || ./juego > juego.txt
/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python imagenes.py && ./lee < img.txt > lee.txt
