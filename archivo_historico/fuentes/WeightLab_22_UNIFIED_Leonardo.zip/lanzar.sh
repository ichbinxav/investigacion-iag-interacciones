#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
command -v sbatch >/dev/null || { echo 'Ejecutar en Leonardo, no en el Mac.'; exit 1; }
: "${WL_ACCOUNT:?export WL_ACCOUNT=proyecto autorizado}"
export WL_MODELS="${WL_MODELS:-${WORK:-$HOME}/ix68_models}"
export WL_DATA="${WL_DATA:-${WORK:-$HOME}/wl22_data}"
export WL_OUT="${WL_OUT:-${WORK:-$HOME}/wl22_results}"
export WL_PYTHON="${WL_PYTHON:-$(command -v python3)}"
export WL_PARALLEL="${WL_PARALLEL:-8}"
for s in cal dev test; do test -s "$WL_DATA/$s.jsonl" || { echo "Falta $WL_DATA/$s.jsonl";exit 1; };done
"$WL_PYTHON" -c 'import torch,transformers,accelerate,safetensors,numpy,scipy;assert torch.version.cuda;print(torch.__version__)'
g++ -std=c++17 -O3 -march=x86-64 -fopenmp -fPIC -shared codec.cpp -o libwl22.so
mkdir -p logs "$WL_OUT"
[[ ! -e logs/recibo ]] || { cat logs/recibo;echo 'Ya enviado, no duplicar.';exit 1; }
"$WL_PYTHON" plan22.py
read -r p d t < <("$WL_PYTHON" -c 'import json;p=len(json.load(open("pilot.json")));d=len(json.load(open("dev.json")));print(p,d,19*p)')
export WL_STAGE=pilot
pid=$(sbatch --parsable --account="$WL_ACCOUNT" --array="0-$((p-1))%$WL_PARALLEL" --time=01:30:00 --output=logs/pilot-%A_%a.log job22.sh);pid=${pid%%;*};[[ $pid =~ ^[0-9]+$ ]]
echo "PILOT $pid" | tee logs/recibo
export WL_STAGE=dev
did=$(sbatch --parsable --account="$WL_ACCOUNT" --dependency="afterok:$pid" --kill-on-invalid-dep=yes --array="0-$((d-1))%$WL_PARALLEL" --output=logs/dev-%A_%a.log job22.sh);did=${did%%;*};[[ $did =~ ^[0-9]+$ ]]
echo "DEV $did ($d tareas)" | tee -a logs/recibo
export WL_STAGE=test
tid=$(sbatch --parsable --account="$WL_ACCOUNT" --dependency="afterany:$did" --array="0-$((t-1))%$WL_PARALLEL" --output=logs/test-%A_%a.log job22.sh);tid=${tid%%;*};[[ $tid =~ ^[0-9]+$ ]]
echo "TEST $tid (hasta $t tareas)" | tee -a logs/recibo
squeue -u "$(id -un)"
