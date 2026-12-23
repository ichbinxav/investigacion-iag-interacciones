#!/bin/zsh
S=/private/tmp/claude-501/s/042050857586/scratchpad; P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
zsh $S/gpu_turno.sh $P -I wl28_salida/desarrollo.py wl28_salida/calib_estados.npy - ~/Downloads/WeightLab_27_Qwen_GPTQ_Salida.zip && $P -I wl28_salida/ver.py
