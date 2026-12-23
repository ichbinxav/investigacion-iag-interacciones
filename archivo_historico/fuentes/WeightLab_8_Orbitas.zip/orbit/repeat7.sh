set -eu
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python -u confirm7.py "$1" plain
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -u confirm7.py "$1" pooled four fourpooled
python hold_stats.py
