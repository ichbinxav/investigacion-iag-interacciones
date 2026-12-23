#!/bin/zsh
# Hace los repartos que falten (40 por aplicación), de uno en uno. Se puede cortar y volver a lanzar: no repite los ya guardados.
cd "${0:A:h}"; mkdir -p tmp
for a in documentos votos; do for s in {0..39}; do
  grep -q "\"app\": \"$a\", \"s\": $s," rep_$a.jsonl 2>/dev/null && continue
  ./turno.sh ./py.sh repartos.py $a $s $((s+1)) > tmp/uno.json 2> tmp/error.txt && tail -1 tmp/uno.json >> rep_$a.jsonl || { echo "falla $a $s"; tail -2 tmp/error.txt; }
done; done; wc -l rep_*.jsonl
