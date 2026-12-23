#!/bin/zsh
# examen de practica en trozos cortos. Uso: cola.sh carpeta procesos "vidas" "maquinas" "tipos"    (se salta lo ya hecho)
cd "$(dirname "$0")/.."; D=$1; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1; PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
for q in ${=5}; do for v in ${=3}; do for i in 0 4 8; do for m in ${=4}; do
  f="$D/ex_${v}_${m}_${q}_$i.jsonl"; [[ -f $f ]] || echo "$v $m $q $i $((i+4)) $D"
done; done; done; done | xargs -P $2 -L 1 nice -n 10 $PY -W ignore -I -B examina.py
