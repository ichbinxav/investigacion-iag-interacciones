#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${IX_ACCOUNT:?Set IX_ACCOUNT to your project authorized for Interacciones}"
: "${IX_MODEL:?Set IX_MODEL to local Qwen2.5-7B-Instruct BF16 model path}"
: "${IX_PYTHON:?Set IX_PYTHON to local Python executable}"
[[ -x "$IX_PYTHON" && -d "$IX_MODEL" ]] || { echo 'Missing local environment or weights'; exit 1; }
mkdir -p logs
# Three jobs, sequential via Slurm dependency. Maximum allocated GPU-hours 1.5.
dep=()
for m in full A B; do
 job=$(sbatch --parsable --account="$IX_ACCOUNT" --time=00:30:00 --output="logs/pilot-$m-%j.out" "${dep[@]}" gpu_job.sh "$m" 64 pilot)
 id=${job%%;*};[[ "$id" =~ ^[0-9]+$ ]]
 echo "$m $id"
 dep=(--dependency="afterok:$id")
done
