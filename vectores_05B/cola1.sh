#!/bin/zsh
cd /private/tmp/claude-501/s/042050857586/scratchpad/vectores; PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
for x in "0 2" "4 2" "2 3" "0 3" "4 3" "1 2" "5 2" "3 2" "1 3" "5 3" "3 3"; do a=(${=x}); [ -e out/f1_$a[1]_$a[2].ok ] && continue
 while ! [ -e ../GPU_LIBRE_AGENTES ]; do sleep 15; done
 /usr/bin/time -l $PY -I fase1.py $a[1] $a[2] rep > out/f1_$a[1]_$a[2].log 2>&1 && touch out/f1_$a[1]_$a[2].ok; done
echo COLA_FIN >> out/cola.log
