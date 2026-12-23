set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
bash setup.sh
python extract.py
python variants.py >fit.log
python measure.py >meas.txt
python stats.py >scores.txt
python ablate.py >ab.txt
python paired.py >paired.txt
python cancel.py >cancel.txt
