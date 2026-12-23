#!/bin/zsh
cd /private/tmp/claude-501/s/042050857586/scratchpad/rondas; shasum -a 256 -c SHA256SUMS || exit 9
[ -s mps/plan.json ] || zsh lanzar.sh preparar.py mps mps || exit 1
zsh lanzar.sh rondas.py todo || exit 2
echo CADENA_FIN
