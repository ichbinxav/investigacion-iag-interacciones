#!/bin/zsh
cd /private/tmp/claude-501/s/042050857586/scratchpad/rondas; P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
until grep -qE "CADENA_FIN|codigo [1-9]$" <(tail -3 cadena.log | grep -v "codigo 75"); do sleep 15; done
grep -q CADENA_FIN cadena.log || { echo "Error: la cadena no termino bien"; exit 1; }
$P -I congelar.py || exit 2
shasum -a 256 brazos.json examen.py | tee -a CONGELADO.txt; date '+repartos congelados %F %T' | tee -a CONGELADO.txt
zsh lanzar.sh examen.py || exit 3
echo EXAMEN_FIN
