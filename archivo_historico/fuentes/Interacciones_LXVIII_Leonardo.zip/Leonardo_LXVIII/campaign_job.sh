#!/usr/bin/env bash
#SBATCH --job-name=ix68-array
#SBATCH --partition=boost_usr_prod
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:1
#SBATCH --time=02:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
: "${IX_PYTHON:?Verified CUDA Python executable required}"
: "${IX_MANIFEST:?Task manifest path required}"
[[ -x "$IX_PYTHON" ]]
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-8}"
IFS=$'\t' read -r model method variant limit out compressor rate < <(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" "$IX_MANIFEST")
[[ -d "$model" && -n "$method" && -n "$out" ]]
nvidia-smi
"$IX_PYTHON" -c 'import torch; assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))'
# For total-board power/energy telemetry, sample when supported. This describes the
# whole allocated GPU; excludes facility overhead. Keep output per task, never assume energy value.
mkdir -p "$out"
telemetry="$out/telemetry-$variant-${SLURM_JOB_ID}.csv"
gpu="${SLURM_JOB_GPUS:-}"
if [[ "$gpu" =~ ^([0-9]+|GPU-[0-9a-fA-F-]+)$ ]]; then
 nvidia-smi -i "$gpu" --query-gpu=timestamp,uuid,power.draw,memory.used,utilization.gpu --format=csv -l 1 > "$telemetry" 2>/dev/null &
 sampler=$!
 trap 'kill "$sampler" 2>/dev/null || true' EXIT
else
 echo 'GPU physical ID unavailable; telemetry skipped.'
fi
if [[ "$method" == compute ]]; then
 "$IX_PYTHON" -u compute_gpu.py --out "$out"
elif [[ "$method" == profile ]]; then
 "$IX_PYTHON" -u profile_gpu.py --model "$model" --limit "$limit" --out "$out"
else
 extra=()
 if [[ "$compressor" == quant:* ]]; then extra+=(--quantize "${compressor#quant:}"); elif [[ "$compressor" != '-' ]]; then extra+=(--compressor "$compressor" --rate "$rate"); fi
 if [[ "$method" == llmlingua2 ]]; then
  export TIKTOKEN_CACHE_DIR="$(dirname "$compressor")/tiktoken_cache"
  [[ -d "$TIKTOKEN_CACHE_DIR" ]]
 fi
 if [[ "$method" == provence ]]; then
  "$IX_PYTHON" check_provence.py "$compressor"
  export NLTK_DATA="$(dirname "$compressor")/nltk_data"
  [[ -d "$NLTK_DATA" ]]
  extra+=(--reviewed-provence)
 fi
 "$IX_PYTHON" -u evaluate.py run --model "$model" --method "$method" --variant "$variant" --limit "$limit" --out "$out" --batch "${IX_BATCH:-8}" "${extra[@]}"
fi
