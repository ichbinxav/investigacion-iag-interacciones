set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
bash setup.sh
python holdcheck.py
python gcheck.py
(cd improved && PYTHONPATH=.. python holdcheck.py)
python report.py
