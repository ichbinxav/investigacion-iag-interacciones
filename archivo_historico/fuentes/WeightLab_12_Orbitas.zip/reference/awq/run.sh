#!/usr/bin/env bash
# Run in a copy of the experiment with NumPy and SciPy installed.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=1
AWQ_TMP=$(mktemp -d "${TMPDIR:-/tmp}/awq.XXXXXXXX")
export AWQ_TMP
trap 'rm -rf -- "$AWQ_TMP"' EXIT
g++ -O3 -march=native -fPIC -shared unpack.cpp -o "$AWQ_TMP/unpack.so"
if [[ "${1:-}" == --test ]]; then
    python -B infer.py --test
    exit 0
fi
python -B data.py > download.log &
downloader=$!
if ! python -B infer.py | tee inference.log; then
    touch "$AWQ_TMP/stop"
    wait "$downloader" || true
    exit 1
fi
wait "$downloader"
python -B audit.py > summary.json
