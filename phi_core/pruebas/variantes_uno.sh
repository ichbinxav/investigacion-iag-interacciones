#!/bin/zsh
# una medida: variantes_uno.sh arreglo|- tipo semilla
a=$1; [ "$a" = - ] && a=""; f="variantes/${a//,/+}_$2_$3.json"; [ -s "$f" ] && exit 0
ARREGLO="$a" nice -n 8 /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -W ignore -I -B junta_prueba.py $2 $3 > "$f.tmp" 2> "$f.err" && tail -1 "$f.tmp" > "$f"; rm -f "$f.tmp"; [ -s "$f.err" ] || rm -f "$f.err"
