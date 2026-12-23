#!/bin/bash
#SBATCH --job-name=WL25
#SBATCH --partition=boost_usr_prod
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --gres=gpu:1
#SBATCH --time=06:00:00
#SBATCH --array=0-4%2
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
: "${WL_MODEL:?}" "${WL_DATA:?}" "${WL_OUTPUT:?}" "${WL_PYTHON:?}"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-16}" OPENBLAS_NUM_THREADS=1
case "$SLURM_ARRAY_TASK_ID" in
 0) arg=(--reference);;
 1) arg=(--bits 4 --patterns 1 --pack);;
 2) arg=(--bits 2.5 --patterns 1 --pack);;
 3) arg=(--bits 2.5 --patterns 16 --pack);;
 4) arg=(--bits 2.5 --patterns 64 --pack);;
 *) exit 2;;
esac
out="$WL_OUTPUT/WL25_${SLURM_ARRAY_JOB_ID}_${SLURM_ARRAY_TASK_ID}"
mkdir "$out"
"$WL_PYTHON" remote25.py --model "$WL_MODEL" --data "$WL_DATA" --out "$out" --stage test "${arg[@]}"
