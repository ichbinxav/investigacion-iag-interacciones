#!/bin/zsh
# Ejecuta run_model.py (codigo de la campana, sin modificar) con salida en MI directorio.
PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python
CAMP=/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a
RUN=$CAMP/outputs/Benchmarks/Mac_Qwen/WeightLab_barrido/run_model.py
BASE=/private/tmp/claude-501/s/042050857586/scratchpad/cuatro_bits
stage=$1; bits=$2; mask=$3; extra=$4
if [ "$bits" = "16" ]; then tag=bf16; else tag="b${bits}-m$(printf %02d $mask)"; fi
d=$BASE/$stage/$tag
mkdir -p $d
if [ -f $d/result.json ]; then echo "YA EXISTE $stage/$tag"; exit 0; fi
free=$(df -k /private/tmp | tail -1 | awk '{print int($4/1024)}')
if [ $free -lt 800 ]; then echo "ABORTA: disco libre ${free} MB < 800 MB"; exit 9; fi
echo "=== $stage/$tag  (disco libre ${free} MB)  $(date +%H:%M:%S)"
$PY -I $RUN --stage $stage --model $CAMP/work/mac_campaign/model --data $CAMP/work/mac_campaign/data \
    --bits $bits --mask $mask --out $d $extra > $d/run.log 2>&1
rc=$?
echo "   rc=$rc  $(date +%H:%M:%S)"
[ $rc -ne 0 ] && tail -5 $d/run.log
exit $rc
