#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4} OPENBLAS_NUM_THREADS=1
bash build.sh
if [[ "${1:-}" == rebuild ]]; then
 python run25.py
 (cd p && python all.py build)
fi
python refine.py
(cd p && python all.py plain joint && python bridge.py)
python qcontrols.py
(cd p && python compare.py && python stats.py && python bias25.py && python paired.py)
python remote_codec.py
