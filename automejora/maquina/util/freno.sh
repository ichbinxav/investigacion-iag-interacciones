#!/bin/zsh
# pausa SOLO las vidas de practica/v4 si la bateria baja al 3 % o el disco a 900 MB; las reanuda con 6 % y 1.600 MB. Recorta las salidas de consola de esta sesion que pasen de 300 MB (a las 11:16 una se copio a si misma y lleno el disco). Apunta cada 5 min.
P="practica/v4"; p=0; i=0
while pgrep -f "$P" >/dev/null; do b=$(pmset -g batt | grep -Eo '[0-9]+%' | tr -d %); d=$(df -m / | awk 'END{print $4}')
if (( (b <= 3 || d < 900) && !p )); then pkill -STOP -f "$P"; p=1; echo "$(date +%T) PAUSA bateria $b% disco $d MB"
elif (( p && b >= 6 && d > 1600 )); then pkill -CONT -f "$P"; p=0; echo "$(date +%T) SIGUE bateria $b% disco $d MB"; fi
for f in /private/tmp/claude-501/*/66fadc41-a0aa-4dfb-891b-ce341d66f423/tasks/*.output(N.Lm+300); do tail -c 20000 "$f" > "$f.cola" && cat "$f.cola" > "$f"; rm -f "$f.cola"; echo "$(date +%T) salida desbocada recortada: ${f:t}"; done
(( i++ % 15 )) || echo "$(date +%T) bateria $b% disco $d MB"; sleep 20; done; echo "$(date +%T) fin"
