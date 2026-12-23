#!/bin/zsh
# Dos carriles a la vez (alternan CPU y GPU), dentro de un solo turno de la cola.
A=${0:A:h}; P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python; cd $A; mkdir -p resultados
shasum -a 256 -c CONGELADO.sha256 >/dev/null || exit 9
corre(){ for b in "$@"; do $P -I brazo_x.py $b > resultados/$b.log 2>&1 || { echo "FALLO $b"; tail -5 resultados/$b.log; return 1; }; echo "hecho $b $(date +%H:%M)"; done; }
corre exl3_3 comps3 & a=$!; corre exl3_4 comps4 & b=$!; wait $a; ra=$?; wait $b; rb=$?
[ $ra = 0 ] && [ $rb = 0 ] && corre rot4 || exit 1
echo LISTO_X
