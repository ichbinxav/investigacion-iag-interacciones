set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
bash setup.sh
python reader.py
python sealed.py
python verify7.py
python allstats.py
