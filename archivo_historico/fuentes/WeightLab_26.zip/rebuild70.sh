#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
bash build.sh
url=https://huggingface.co/EleutherAI/pythia-70m/resolve/main
test -s 70.safetensors || curl -fLsS "$url/model.safetensors" -o 70.safetensors
echo 'ebfa4e2f18696ebd83716a0d39fe2c025f2ff8483f72a83ca59c475692fc9d15  70.safetensors' | sha256sum -c
test -s tokenizer.json || curl -fLsS "$url/tokenizer.json" -o tokenizer.json
for i in baseline26 core26 tables26; do python -u "$i.py"; done
python -u frontier.py 4 2.5 3 3.5 2.75 3.25 3.35 3.4 3.45
for i in hybrid impact external add345 addext fresh addfresh extended balance stats26; do python -u "$i.py"; done
