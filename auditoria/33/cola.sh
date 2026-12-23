P=$1; R=$2; PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for c in "2 6" "2 8" "3 6" "3 8"; do while nice -n 19 $PY -W ignore -I -B entrena.py "$R" $P ${=c} 25 40; do :; done; done
echo FIN
