#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
sha256sum -c protocol.sha256 frozen.sha256 hotpot.sha256 frontier.sha256 aps.sha256 replication.sha256 capped.sha256 replay.sha256 inputs.sha256
for step in select62 export sdk hotpot frozen frontier aps replay
do
 python "$step.py"
done
if [[ "${NEW_GENERATION:-0}" == 1 ]]; then
 ( . env.sh; LIMIT=100 "${GENPY:-python}" gen.py; LIMIT=20 "${GENPY:-python}" official.py; "${GENPY:-python}" capped.py; "${GENPY:-python}" replication.py )
fi
python report.py
python deviations.py
python economy.py
python calculator.py
python paired.py
python capped_score.py
python verify.py
