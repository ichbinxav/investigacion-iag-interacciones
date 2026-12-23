#!/bin/zsh
# uso: ./turno.sh orden…   Dos plazas fijas. Empieza solo con plaza, menos de dos Python en esta carpeta, batería > 4 % y más de 1000 MB de disco.
T="${0:A:h}/tmp/turnos"; mkdir -p "$T"
while :; do
  if mkdir "$T/cerrojo" 2>/dev/null; then
    vivos=0; hueco=
    for i in 1 2; do p=$(cat "$T/$i" 2>/dev/null); if [[ -n $p ]] && kill -0 $p 2>/dev/null; then ((vivos++)); else hueco=$i; fi; done
    n=0; for p in $(pgrep -i python); do lsof -a -p $p -d cwd -Fn 2>/dev/null | grep -q nucleo_comun && ((n++)); done
    b=$(pmset -g batt | grep -o '[0-9]*%' | tr -d %); d=$(df -m /System/Volumes/Data | tail -1 | awk '{print $4}')
    if (( vivos < 2 && n < 2 && ${b:-100} > 4 && d > 1000 )); then echo $$ > "$T/$hueco"; rmdir "$T/cerrojo"; break; fi
    rmdir "$T/cerrojo"
  elif [[ -n $(find "$T/cerrojo" -maxdepth 0 -mmin +1 2>/dev/null) ]]; then rmdir "$T/cerrojo" 2>/dev/null; fi
  sleep $((8 + RANDOM % 8))
done
exec "$@"
