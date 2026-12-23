cd /private/tmp/claude-501/s/042050857586/scratchpad/vectores; PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
while kill -0 91594 2>/dev/null; do sleep 10; done
espera(){ while ! [ -e ../GPU_LIBRE_AGENTES ]; do sleep 15; done; }
espera; $PY -I diagnostico.py original cal 4000 64 cpu 0 nada > out/diag_orig.log 2>&1
for x in "0 2" "2 2" "4 2" "5 2" "0 3" "2 3" "4 3" "5 3"; do espera; /usr/bin/time -l $PY -I fase1.py ${=x} ajuste > out/aj_${x/ /_}.log 2>&1; done; echo COLA4_FIN > out/cola4.log
