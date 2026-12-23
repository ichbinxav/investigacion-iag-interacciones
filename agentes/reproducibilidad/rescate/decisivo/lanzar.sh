#!/bin/zsh
# Lanza una ejecucion del banco para un brazo. Uso:
#   ./lanzar.sh <nombre_ejecucion> <transformacion> <archivo_ventanas>
set -e
D=/private/tmp/claude-501/s/042050857586/scratchpad/decisivo
PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
MODELO=/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model
$PY -I $D/correr.py $D $D/lib evaluar \
  --modelo "$MODELO" \
  --ventanas "$3" \
  --salida "$D/ejecuciones/$1" \
  --transformacion "$2" \
  --dispositivo mps --dtype bfloat16 --attn eager \
  --ledger "$D/ejecuciones/ledger_particiones.json"
