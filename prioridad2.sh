#!/bin/zsh
# uso: prioridad2.sh orden...   pasa delante en la cola de GPU sin cortar al que la tiene
S=/private/tmp/claude-501/s/042050857586/scratchpad
rm -f $S/GPU_LIBRE_AGENTES; trap 'touch $S/GPU_LIBRE_AGENTES' EXIT INT TERM
until mkdir $S/gpu.turno 2>/dev/null; do sleep 3; done
trap 'rm -f $S/gpu.turno/pid; rmdir $S/gpu.turno 2>/dev/null; touch $S/GPU_LIBRE_AGENTES' EXIT INT TERM
echo $$ > $S/gpu.turno/pid; echo "empieza $(date +%H:%M:%S)"; "$@"; r=$?; echo "acaba $r $(date +%H:%M:%S)"; exit $r
