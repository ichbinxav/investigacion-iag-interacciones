#!/usr/bin/env bash
# Run in a copy of the experiment with NumPy and SciPy installed.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
GPTQ_TMP=$(mktemp -d "${TMPDIR:-/tmp}/gptq.XXXXXXXX")
export GPTQ_TMP
trap 'rm -rf -- "$GPTQ_TMP"' EXIT
g++ -O3 -march=native -fPIC -shared unpack.cpp -o "$GPTQ_TMP/unpack.so"
if [[ "${1:-}" == --test ]]; then
    python -B infer.py --test
    exit 0
fi
python -B data.py > download.log &
downloader=$!
if ! python -B infer.py | tee inference.log; then
    touch "$GPTQ_TMP/stop"
    wait "$downloader" || true
    exit 1
fi
wait "$downloader"
python -B audit.py > summary.json
