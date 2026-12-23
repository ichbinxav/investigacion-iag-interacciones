set -eu
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=65536
(
 cd prev
 bash setup.sh
 test -f 70.safetensors || curl -fLsS https://huggingface.co/EleutherAI/pythia-70m/resolve/main/model.safetensors -o 70.safetensors
 grep ' 70.safetensors$' checksums.txt | sha256sum -c -
 python pack.py 70 g4 nf
 python budget.py 70 opt g4 0
 python model.py 70 g4:test g4:extra opt:test opt:extra
 python four.py
 python mix4.py
 python ref.py
 python safe.py
 python temperature.py
)
python fetch.py data q
python prep.py q
python codec.py q wl4 make test
python slices.py
python large.py
python analysis4.py
