#!/bin/zsh
# Ejecuta los 16 pases sobre el conjunto congelado de test. Uso: ./todo.sh <ventanas.npz>
set -e
cd /private/tmp/claude-501/s/042050857586/scratchpad/decisivo
V="$1"
for par in \
  "control_r1:none" \
  "codec5:vocab:codec5" "kqeq5:vocab:kqeq5" "q5k:vocab:q5k" "q6k:vocab:q6k" \
  "codec4:vocab:codec4" "kqeq4:vocab:kqeq4" "q4k:vocab:q4k" "int4g128:vocab:int4g128" \
  "codec3:vocab:codec3" "kqeq3:vocab:kqeq3" "q3k:vocab:q3k" \
  "codec2:vocab:codec2" "kqeq2:vocab:kqeq2" "q2k:vocab:q2k" \
  "control_r2:none" ; do
  nombre="${par%%:*}"
  transf="${par#*:}"
  echo "=== $nombre ($transf) $(date +%H:%M:%S)"
  ./lanzar.sh "$nombre" "$transf" "$V" > "logs_$nombre.txt" 2>&1 || { echo "FALLO $nombre"; tail -20 "logs_$nombre.txt"; exit 1; }
  grep -o '"ppl_t1": [0-9.]*' "logs_$nombre.txt" | head -1
done
echo FIN > TODO_FIN
