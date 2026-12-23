#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c SHA256SUMS --quiet
sha256sum --quiet -c amendment12.sha256
sha256sum -c wide12.sha256 --quiet
python proof12.py
python test_fisher.py
python toy12.py
python validate12.py
python law12.py
python bound12.py
python contrast12.py
python wide_stats.py
sha256sum --quiet -c transferlaw.sha256
python transferstats.py
python statistics12.py
sha256sum --quiet -c effective12.sha256
python effective12.py
python joint12.py
python certify12.py
python verify_radius12.py
python replay_check12.py
python more12.py
python validate12.py
