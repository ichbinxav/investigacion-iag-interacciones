set -eu
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD"
for task in 'comp 0.30' 'ctrl 0'; do
    set -- $task
    python experiment_s.py "$1" "$2" make
    python experiment_s.py "$1" "$2" test
done
python paired_s.py ctrl comp
