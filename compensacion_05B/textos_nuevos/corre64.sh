#!/bin/zsh
# corre.sh : cada brazo pide su propio turno de GPU
A=${0:A:h}; S=/private/tmp/claude-501/s/042050857586/scratchpad; P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
cd $A && shasum -a 256 -c CONGELADO64.sha256 >/dev/null || exit 9
for z in wiki/comps3 wiki/comps4 tres/comps3 tres/comps4 wiki/comps2 wiki/compn2; do c=${z:h}; b=${z:t}; mkdir -p $A/$c; [ -e $A/$c/$b.json ] || CAL=$c SALIDA=$A/$c zsh $S/gpu_turno.sh $P -I $A/brazo64.py $b > $A/$c/$b.log 2>&1 || { echo "FALLO $z"; tail -5 $A/$c/$b.log; exit 1; }; echo "hecho $z"; done
echo LISTO64
