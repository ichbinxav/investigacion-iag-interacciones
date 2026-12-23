#!/bin/zsh
cd "${0:h}"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1
exec ../../turno.sh /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python "$@"
