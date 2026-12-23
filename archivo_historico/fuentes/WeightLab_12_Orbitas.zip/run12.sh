#!/usr/bin/env bash
# Launch ONLY from a fresh extraction. Never erase the archived measurements.
set -euo pipefail
cd "$(dirname "$0")"
if test -e basepath || test -e bank || test -e saved12 ; then
  echo 'Use a new unmodified extraction for a run.' >&2
  exit 2
fi
sha256sum --quiet -c SHA256SUMS
mkdir saved12
for f in ranges12.tsv features12.npz bytes12.json plans12.json manifest12.json scores12.npz results12.json law12.json bound12.json contrast12.json factorial12.npz factorial12.json delta12.bin cv12.json cv12.npz more12.json windows12.csv comparacion12.csv; do
  if test -f "$f"; then mv "$f" saved12/;fi
done
mktemp -d "$PWD/data.XXXXXXXX" >basepath
source setup.sh
bash build.sh
python prepare12.py
sha256sum --quiet -c protocolo12.sha256
python -u get12.py >transfer.log 2>&1
python attest12.py
test "$(wc -l <ranges12.tsv)" -eq 264
python -u env12.py >vocab.log
python -u fit12.py >fit.log
bash continue12.sh
bash additional.sh
python effective12.py
python joint12.py
python certify12.py
python verify_radius12.py
STRIPS=1 python replayF12.py
STRIPS=1 python replay12.py
python replay_check12.py
python contrast12.py
python wide12.py
python wide_stats.py
python transferlaw.py
python transferstats.py
python validate12.py
