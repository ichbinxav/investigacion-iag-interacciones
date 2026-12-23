set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p ../wl
unzip -oq WeightLab_20.zip -d ../wl
(cd ../wl && python audit20.py)
(cd ../wl && PYTHONPATH=. python -c "exec(open('../LX/get.py').read().split('if __name__')[0]);list(map(check,tasks))")
g++ -O3 -march=native -shared -fPIC -fopenmp gemm.cpp -o gemm.so
python head.py
python adaptive.py
python federation.py
if [ ! -f ../hp4.parquet ]; then
 curl -fsSL 'https://huggingface.co/datasets/hotpotqa/hotpot_qa/resolve/main/distractor/validation-00000-of-00001.parquet?download=1' -o ../hp4.parquet
fi
python hp.py
python heldout.py
python sql.py
python sql_min.py
python stats.py
python validate_weights.py
python check.py
