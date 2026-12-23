#!/bin/zsh
# Uso: zsh gpu_turno.sh programa args...   Espera turno POR ORDEN DE LLEGADA, ejecuta UN trabajo de GPU y suelta el turno.
D=/private/tmp/claude-501/s/042050857586/scratchpad
N=$D/gpu.cola/$(date +%s)-$$; echo $$ > $N; trap 'rm -f $N' EXIT INT TERM
sleep 20   # deja entrar a quien ya esperaba con la version anterior
while true; do
  for f in $D/gpu.cola/*(N); do kill -0 "$(cat $f 2>/dev/null)" 2>/dev/null || rm -f $f; done
  P=($D/gpu.cola/*(N))
  if [ -e $D/GPU_LIBRE_AGENTES ] && [ "$P[1]" = "$N" ] && ! pgrep -f 'ython.* -I [^ ]*(eval[u]a|combinad[o]).py' >/dev/null; then
    if mkdir $D/gpu.turno 2>/dev/null; then echo $$ > $D/gpu.turno/pid; break; fi
    p=$(cat $D/gpu.turno/pid 2>/dev/null); if [ -n "$p" ] && ! kill -0 $p 2>/dev/null; then rm -f $D/gpu.turno/pid; rmdir $D/gpu.turno 2>/dev/null; continue; fi
  fi
  sleep 5
done
rm -f $N; trap 'rm -f $D/gpu.turno/pid; rmdir $D/gpu.turno 2>/dev/null' EXIT INT TERM
echo "[turno] empieza $(date +%H:%M:%S)"; "$@"; r=$?; echo "[turno] acaba $(date +%H:%M:%S) codigo $r"; exit $r
