#!/bin/zsh
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
$P teoremas.py > teoremas.txt 2>&1; $P prueba.py > salida.txt 2>&1
