#!/bin/zsh
# tanda.sh a b : semillas [a,b) en tramos de 100 s, reanudable
cd "${0:A:h}"; export OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
for i in {1..60}; do /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -I corre.py examen/e_$1.jsonl $1 $2 100 >> examen/log_$1 2>&1; [ $? -eq 3 ] || break; done
