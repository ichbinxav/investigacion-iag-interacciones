#!/bin/zsh
# espera los textos, congela y ejecuta en su turno de GPU
cd "$(dirname "$0")" || exit 1
P=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python; S=/private/tmp/claude-501/s/042050857586/scratchpad
TK=/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/tokenizer.json
while pgrep -f 'textos.py /Users' >/dev/null; do sleep 20; done
[ -s calib.zh.pkl ] || { echo "faltan textos de Wikipedia"; ls; exit 1; }
$P -I noticias.py $TK || { echo "faltan noticias"; exit 1; }
shasum -a 256 PROTOCOLO.md combinado.py analisis.py textos.py noticias.py *.pkl ../intercambios_05B/intercambio.py ../intercambios_05B/resultados.jsonl > SHA256SUMS; date > congelado.txt
zsh $S/gpu_turno.sh zsh corre.sh > registro.log 2>&1; r=$?
shasum -a 256 -c SHA256SUMS | grep -v ': OK'
tail -25 registro.log; [ $r -eq 0 ] && $P -I analisis.py | tee analisis.txt; exit $r
