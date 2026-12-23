#!/bin/zsh
# Cada brazo pide su propio turno de GPU: entre brazo y brazo pueden entrar los demas agentes.
C=/private/tmp/claude-501/s/042050857586/scratchpad/compensacion; P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python; cd $C; mkdir -p logs
for b in "$@"; do [ -e resultados/$b.json ] || EXAMEN=1 zsh $C/../gpu_turno.sh $P -I $C/brazo.py $b > logs/$b.log 2>&1 || { echo "FALLO $b"; tail -5 logs/$b.log; break; }; grep -E "ensayo|FIN" logs/$b.log; done
