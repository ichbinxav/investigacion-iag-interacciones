#!/bin/zsh
# Pasa el examen UNA vez. Cola de trozos de 5 vidas, 5 procesos. Uso: examen_corre.sh [CARPETA_GEN modulo SALIDA vidas trozo]
cd "${0:A:h}"; PY=/Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python; G=${1:-examen}; MO=${2:-examen_ajeno}; SAL=${3:-resultados}; NV=${4:-60}; TZ=${5:-5}
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PY G SAL; C=conjunto:Conjunto; K=clasicos:Clasico; L=()
pon() { for ((a=0; a<$6; a+=TZ)); do L+=("$1|$2|$3|$4|$5|$a|$((a+TZ<$6?a+TZ:$6))|${7:-300}"); done }
RIC='{"modelo":"mixto","pasado":true,"rico":true}'; MIX='{"modelo":"mixto"}'
pon con agente $C '{}' $MO $NV; pon ric rivales $K "$RIC" $MO $NV; pon mix rivales $K "$MIX" $MO $NV; pon rsp rivales $K '{"modelo":"mixto","rico":true}' $MO $NV; pon cat rivales $K '{"modelo":"catalogo"}' $MO $NV; pon tab rivales $K '{"modelo":"tablas"}' $MO $NV; pon azar rivales basicos:Azar '{}' $MO $NV; pon ora rivales basicos:Oraculo '{}' $MO $NV
for x in memoria comprueba inventa elige reserva; do pon sin_$x agente $C "{\"$x\":false}" $MO $NV; done
pon con100 agente $C '{}' $MO $NV 100; pon ric100 rivales $K "$RIC" $MO $NV 100; pon mix100 rivales $K "$MIX" $MO $NV 100
if [[ $G == examen ]]; then pon conraras agente $C '{}' excepciones 10; pon ricraras rivales $K "$RIC" excepciones 10; pon mixraras rivales $K "$MIX" excepciones 10; fi
pon bos rivales $K '{"modelo":"bosque","rico":true}' $MO $NV
uno() { local f=("${(@s:|:)1}"); $PY -W ignore -I comun/correr.py $f[2] $f[3] "$f[4]" $G $f[5] $f[6] $f[7] "$SAL/$f[1]__$(printf %02d $f[6]).jsonl" $f[8] || echo "FALLO $1"; }
n=0; for t in $L; do uno $t & ((++n >= 5)) && { while (( ${#jobstates} >= 5 )); do sleep 0.3; done }; done; wait; echo TERMINADO ${#L} trozos
