set -eu
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=3
python3 check_overlap.py
if [ "${1:-}" = retrain ];then python3 spectral.py;fi
python3 evaluate.py
python3 summarize.py
python3 ada46.py patch_9.mat ../Public/summary.npz
for k in 144 189 378; do python3 stagger.py patch_9.mat ../Public/summary.npz "$k";done
python3 farfield.py
python3 photons_extra.py
python3 secom46.py
