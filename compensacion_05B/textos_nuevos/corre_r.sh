#!/bin/zsh
A=${0:A:h}; S=/private/tmp/claude-501/s/042050857586/scratchpad; P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python; cd $A
for z in tres/rot4 tres/uni4 tres/rot3 wiki/rot4; do c=${z:h}; b=${z:t}; mkdir -p $A/$c; shasum -a 256 -c CONGELADO_R.sha256 >/dev/null || exit 9; [ -e $A/$c/$b.json ] || CAL=$c SALIDA=$A/$c zsh $S/gpu_turno.sh $P -I $A/brazo_r.py $b > $A/$c/$b.log 2>&1 || { echo "FALLO $z"; tail -5 $A/$c/$b.log; exit 1; }; echo "hecho $z"; done
echo LISTO_R
