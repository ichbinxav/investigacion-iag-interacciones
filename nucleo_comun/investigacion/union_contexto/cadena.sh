#!/bin/zsh
# cada turno espera como mucho 9 minutos; si no llega, se prueba una vez más y se sigue
cd "${0:A:h}"
for t in "R0:1 R0:2 R0:3" "R2:0 R2:1 R2:2" "R2:3 R1:0 R1:1" "R1:2 R1:3"; do
  for v in 1 2; do perl -e 'alarm 540; exec @ARGV' ./corre.sh varios.py ${=t} && break; echo "sin turno: $t"; done
done
echo CADENA FIN
