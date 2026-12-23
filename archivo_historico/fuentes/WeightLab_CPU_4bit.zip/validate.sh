set -e
export OPENBLAS_NUM_THREADS=1
for i in {0..5};do python prep.py $i;done
for i in fp K 0 1 2;do python ppl.py $i;done
