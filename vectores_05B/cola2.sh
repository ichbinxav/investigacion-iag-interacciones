#!/bin/zsh
cd /private/tmp/claude-501/s/042050857586/scratchpad/vectores; PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
while pgrep -f "I fase2.py" >/dev/null; do sleep 5; done
for a in original codec_b2 codec_b3 rej64_b2 rej64_b3 rej256_b2 rej256_b3 mixto_b2 mixto_b3 aqlm_b2; do
 while ! [ -e ../GPU_LIBRE_AGENTES ]; do sleep 15; done
 /usr/bin/time -l $PY -I fase2.py $a dev 152 512 > out/ex_$a.log 2>&1; echo "$a $? $(date +%H:%M:%S)" >> out/cola2.log; done
echo COLA2_FIN >> out/cola2.log
