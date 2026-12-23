#!/bin/zsh
./escalada 24 > escalada.txt
OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python oscila.py > oscila.txt 2>&1
