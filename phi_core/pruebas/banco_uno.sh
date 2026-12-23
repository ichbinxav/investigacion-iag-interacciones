#!/bin/zsh
# una medida del banco comun: banco_uno.sh carpeta extra|- n tipo semilla
e=$2; [ "$e" = - ] && e=""; f="$1/${3}_$4_$5.json"; [ -s "$f" ] && exit 0
EXTRA="$e" N=$3 nice -n 12 /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -W ignore -I -B junta_prueba.py $4 $5 > "$f.tmp" 2> "$f.err" && tail -1 "$f.tmp" > "$f"; rm -f "$f.tmp"; [ -s "$f.err" ] || rm -f "$f.err"
