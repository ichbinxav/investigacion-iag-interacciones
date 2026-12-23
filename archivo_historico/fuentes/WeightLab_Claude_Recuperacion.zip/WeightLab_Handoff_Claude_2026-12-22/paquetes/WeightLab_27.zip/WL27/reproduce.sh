#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
export WL27_CACHE="${WL27_CACHE:-$PWD/cache}"
g++ -O3 -march=native -fopenmp -fPIC -shared ../WL26/qwen/fast.cpp -o ../WL26/qwen/fast.so
g++ -O3 -std=c++17 -fopenmp -fPIC -shared ../WL26/qwen/codec.cpp -o ../WL26/qwen/libwl22.so
g++ -O3 -std=c++17 -fopenmp -fPIC -shared ../WL26/qwen/three.cpp -o ../WL26/qwen/three.so
g++ -O3 -march=native -fopenmp -fPIC -shared scalar_opt.cpp -o scalar_opt.so
g++ -O3 -march=native -fopenmp -fPIC -shared scalar_export.cpp -o scalar_export.so
case "${1:-audit}" in
  audit) python -u audit_official.py ;;
  bf16) python -u fast_compare.py ;;
  GPTQ-Int4|AWQ) python -u compare.py "$1" ;;
  head) python -u output_budget.py ;;
  head-opt) python -u output_opt.py ;;
  export) python -u export_output.py ;;
  export-gptq) python -u export_hybrid.py ;;
  exported-eval) python -u eval_export.py ;;
  hybrid-opt) python -u hybrid_opt.py ;;
  lexical) python -u lexical.py ;;
  *) exit 2 ;;
esac
