#!/bin/zsh
cd "${0:A:h}"
for s in {0..39}; do ./py.sh mide11.py selector rep $s; done
for s in {0..19}; do ./py.sh mide11.py documentos rep $s; [[ $s -lt 12 ]] && ./py.sh mide11.py votos rep $s; done
echo FIN
