#!/bin/zsh
# vidas en cola; si se corta, se relanza igual y sigue. Uso: vidas.sh carpeta procesos "vidas" "maquinas"
cd "$(dirname "$0")/.."; D=$1; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1; PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
for v in ${=3}; do for m in ${=4}; do echo "$v $m $(cat $D/n.txt) $D con"; done; done | xargs -P $2 -L 1 nice -n 10 $PY -W ignore -I -B vida.py
