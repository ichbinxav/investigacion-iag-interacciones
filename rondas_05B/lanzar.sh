#!/bin/zsh
# Uso: lanzar.sh SCRIPT ARGS...  Repite trabajos de <15 min, cada uno con su propio turno, mientras el codigo sea 75.
P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python; W=/private/tmp/claude-501/s/042050857586/scratchpad/rondas
s=$1; shift
while true; do
  zsh /private/tmp/claude-501/s/042050857586/scratchpad/gpu_turno.sh /usr/bin/time -l $P -I $W/$s "$@"; r=$?
  [ $r -eq 75 ] || exit $r
  sleep 20
done
