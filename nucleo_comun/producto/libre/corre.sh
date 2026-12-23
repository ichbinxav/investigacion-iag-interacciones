#!/bin/zsh
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd "${0:A:h}"
../../turno.sh /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python prueba.py > salida.txt 2>&1
