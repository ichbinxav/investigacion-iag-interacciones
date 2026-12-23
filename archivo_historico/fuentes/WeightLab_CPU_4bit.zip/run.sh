set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 EXTRA=1
for i in 0 1 2 3 4 5;do
 python trial.py $i > row$i || python trial.py $i > row$i
done
cat row[0-5] > full.txt
