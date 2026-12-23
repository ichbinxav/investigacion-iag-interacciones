#!/usr/bin/env bash
#SBATCH --job-name=interacciones68
#SBATCH --partition=boost_usr_prod
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:1
#SBATCH --time=00:30:00
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-$(dirname "$0")}"
: "${IX_PYTHON:?Set IX_PYTHON to the absolute path of a verified Python environment}"
: "${IX_MODEL:?Set IX_MODEL to the absolute path of local Qwen2.5-7B-Instruct BF16 weights}"
[[ -x "$IX_PYTHON" && -d "$IX_MODEL" ]]
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-8}"
nvidia-smi
"$IX_PYTHON" -c 'import torch,transformers; assert torch.cuda.is_available(); print(torch.__version__,transformers.__version__,torch.cuda.get_device_name(0))'
method="${1:-full}"
limit="${2:-64}"
out="${3:-pilot}"
shift "$(( $# < 3 ? $# : 3 ))"
if [[ "$method" == llmlingua2 ]]; then
  : "${IX_TIKTOKEN_CACHE:?Stage the tokenizer cache first, see README}"
  export TIKTOKEN_CACHE_DIR="$IX_TIKTOKEN_CACHE"
  [[ -d "$TIKTOKEN_CACHE_DIR" ]]
fi
"$IX_PYTHON" -u evaluate.py run --model "$IX_MODEL" --limit "$limit" --method "$method" --out "$out" --batch "${IX_BATCH:-8}" "$@"
"$IX_PYTHON" evaluate.py score --out "$out"
