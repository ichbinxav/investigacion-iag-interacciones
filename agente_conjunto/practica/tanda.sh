#!/bin/zsh
# tanda.sh ETIQUETA carpeta modulo:Clase JSON gen desde hasta procesos  -> guarda en $SAL/ETIQUETA_*.jsonl
PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python; SAL=${SAL:-/private/tmp/claude-501/s/112153617384/scratchpad/dev}
D=$6; H=$7; N=$8; T=$(( (H-D+N-1)/N ))
pids=(); for ((q=0;q<N;q++)); do a=$((D+q*T)); b=$((a+T)); ((b>H)) && b=$H; ((a<b)) && OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 $PY -I comun/correr.py $2 $3 "$4" practica $5 $a $b $SAL/$1_$5_$q.jsonl ${9:-300} & pids+=($!); done; for q in $pids; do wait $q || echo "FALLO proceso $q"; done
