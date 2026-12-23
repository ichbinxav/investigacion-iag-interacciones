set -eu
export OPENBLAS_NUM_THREADS=2
g++ -O3 -shared -fPIC rans.cpp -o rans.so
mkdir -p /tmp/weightlab
if [ ! -f /tmp/weightlab/pythia.safetensors ]; then
curl -fLsS https://huggingface.co/EleutherAI/pythia-70m/resolve/main/model.safetensors -o /tmp/weightlab/pythia.safetensors
fi
echo 'ebfa4e2f18696ebd83716a0d39fe2c025f2ff8483f72a83ca59c475692fc9d15  /tmp/weightlab/pythia.safetensors' | sha256sum -c -
python - <<'PY'
from evaluate import *
run('fp',np.load('cal.npy'))
x=np.load('hidden.npy');np.save('basis.npy',np.linalg.eigh(x.T@x)[1][:,-4:].T.copy())
PY
python build.py pblend pnf pfour
python finaltest.py pblend pnf fp pfour
python stats.py
