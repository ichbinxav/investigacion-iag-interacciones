set -eu -o pipefail
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=65536
curl -fsSL --max-time 1500 'https://huggingface.co/Qwen/Qwen2.5-1.5B/resolve/main/model.safetensors' | python -u stream7.py "$1"
