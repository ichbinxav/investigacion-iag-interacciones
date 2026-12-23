P=$1; R=$2; PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for c in "2 2" "2 3" "0 2" "0 3" "4 2" "4 3" "5 2" "5 3"; do for k in {1..12}; do nice -n 19 $PY -W ignore -I -B mide.py "$R" $P ${=c} 28; r=$?; [ $r -eq 0 ] || break; done; echo "$c salida $r"; done
echo FIN
