#!/usr/bin/env bash
# Rebuild a previously selected candidate, without a new comparison of the five.
set -euo pipefail
cd "$(dirname "$0")"
if test -e basepath || test -e bank || test -e model12; then
 echo "Use a fresh extraction." >&2;exit 1
fi
model=${1:-base}
case "$model" in F|C|S|P|G|base|CV) ;; *) echo 'Expected F, C, S, P, G, base or CV.' >&2;exit 2;; esac
sha256sum --quiet -c SHA256SUMS
mktemp -d "$PWD/data.XXXXXXXX" >basepath
source setup.sh
bash build.sh
python -u get12.py >transfer.log
python -u env12.py >vocab.log
python -u fit12.py >fit.log
python -c 'from metrics12 import format12; format12()'
case "$model" in
 base) python -c "from replay12 import export; print(export('model12'))" ;;
 CV) python correct12.py model12 ;;
 *) python eval12.py "$model" model12 ;;
esac
