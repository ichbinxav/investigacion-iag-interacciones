Q=$1; shift; P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=$Q/numba
perl -e 'alarm 59; exec @ARGV' $P -I $Q/planrival.py $Q "$1" $2 $3 0 2 & perl -e 'alarm 59; exec @ARGV' $P -I $Q/planrival.py $Q "$1" $2 $3 1 2 & wait; wc -l $Q/rp_*
