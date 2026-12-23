#!/bin/zsh
# mis dos pruebas primero; no corta al que ya tiene la GPU y al acabar devuelve el turno a los agentes
S=/private/tmp/claude-501/s/042050857586/scratchpad; P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
rm -f $S/GPU_LIBRE_AGENTES
trap 'touch $S/GPU_LIBRE_AGENTES' EXIT INT TERM
until mkdir $S/gpu.turno 2>/dev/null; do sleep 3; done
trap 'rm -f $S/gpu.turno/pid; rmdir $S/gpu.turno 2>/dev/null; touch $S/GPU_LIBRE_AGENTES' EXIT INT TERM
echo $$ > $S/gpu.turno/pid; echo "empieza desarrollo $(date +%H:%M:%S)"
$P -I wl28_salida/desarrollo.py wl28_salida/calib_estados.npy - ~/Downloads/WeightLab_27_Qwen_GPTQ_Salida.zip && $P -I wl28_salida/ver.py > wl28_salida/desarrollo.txt; echo "fin desarrollo $? $(date +%H:%M:%S)"
cd combinado_05B; zsh corre.sh > registro.log 2>&1; r=$?; echo "fin combinada $r $(date +%H:%M:%S)"
shasum -a 256 -c SHA256SUMS | grep -v ': OK'; tail -25 registro.log; [ $r -eq 0 ] && $P -I analisis.py | tee analisis.txt; exit $r
