#!/usr/bin/env bash
# Launch a full campaign after the three-model GPU smoke check.
set -euo pipefail
cd "$(dirname "$0")"
: "${IX_ACCOUNT:?Authorized Leonardo project account}"
: "${IX_PYTHON:?Verified CUDA-enabled Python executable}"
: "${IX_MODELS:?Directory containing local model snapshots}"
[[ -x "$IX_PYTHON" && -d "$IX_MODELS" ]]
if [[ -d "$IX_MODELS/provence-reranker-debertav3-v1" ]]; then
 "$IX_PYTHON" check_provence.py "$IX_MODELS/provence-reranker-debertav3-v1"
fi
mkdir -p logs
stamp=$(date +%Y%m%d-%H%M%S)
smoke="$PWD/smoke-$stamp.tsv"
full="$PWD/campaign-$stamp.tsv"
"$IX_PYTHON" campaign.py "$IX_MODELS" --stage pilot --models three --smoke --output "$smoke"
"$IX_PYTHON" campaign.py "$IX_MODELS" --stage full --models three --competitors --profile --extra --output "$full"
N=$(wc -l < "$full")
export IX_MANIFEST="$smoke"
sid=$(sbatch --parsable --account="$IX_ACCOUNT" --array=0-2%3 --time=00:30:00 --output="logs/smoke-%A_%a.out" campaign_job.sh)
sid=${sid%%;*};[[ "$sid" =~ ^[0-9]+$ ]]
export IX_MANIFEST="$full"
PARALLEL="${IX_PARALLEL:-8}"
WALL="${IX_WALL:-02:00:00}"
jid=$(sbatch --parsable --account="$IX_ACCOUNT" --dependency="afterok:$sid" --array="0-$((N-1))%$PARALLEL" --time="$WALL" --output="logs/campaign-%A_%a.out" campaign_job.sh)
printf 'Smoke array: %s\nFull array: %s\nFull tasks: %s\nManifest: %s\n' "$sid" "$jid" "$N" "$full" | tee "logs/submission-$stamp.txt"
