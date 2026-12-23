set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python transfer.py "$1"
for it in 70:pkg25 70:straight 70:safe 70:random 70:utf 1000:mix 1000:straight 1000:ref; do
 n=${it%:*};tag=${it#*:}
 if test -s "${n}_${tag}_transfer.json";then continue;fi
 python -u external.py "$1" "$n" "$tag" || echo "$it FAILED $?"
done
