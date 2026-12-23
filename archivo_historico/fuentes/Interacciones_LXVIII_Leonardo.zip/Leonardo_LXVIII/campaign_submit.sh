#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${IX_ACCOUNT:?Set the project account authorized for this research}"
: "${IX_PYTHON:?Set verified Python executable}"
: "${IX_MANIFEST:?Set the task manifest}"
[[ -f "$IX_MANIFEST" && -x "$IX_PYTHON" ]]
N=$(wc -l < "$IX_MANIFEST")
[[ "$N" -gt 0 ]]
PARALLEL="${IX_PARALLEL:-8}"
WALL="${IX_WALL:-02:00:00}"
mkdir -p logs
echo "Submitting $N tasks, at most $PARALLEL concurrently, 1 GPU and 8 CPU cores per task, wall limit $WALL."
sbatch --parsable --account="$IX_ACCOUNT" --array="0-$((N-1))%$PARALLEL" --time="$WALL" --output="logs/campaign-%A_%a.out" campaign_job.sh
