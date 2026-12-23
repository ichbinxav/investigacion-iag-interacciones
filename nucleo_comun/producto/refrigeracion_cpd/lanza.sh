#!/bin/zsh
# Espera turno (9 min como mucho) y calcula (30 s como mucho). Deja resultados.jsonl
cd "${0:A:h}"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
perl -e 'alarm 540; exec @ARGV' ../../turno.sh perl -e 'alarm 30; exec @ARGV' /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python prueba.py
