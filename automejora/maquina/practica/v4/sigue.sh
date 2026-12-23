#!/bin/zsh
# acaba la vida que mato el disco lleno (se reanuda sola) y pasa despues el examen de practica entero. Se puede relanzar.
cd "$(dirname "$0")/../.."
util/vidas.sh practica/v4 1 "5" "memoria"
util/cola.sh practica/v4 8 "1 2 3 4 5 6" "nueva memoria compresor inventora otra referencia" "cerca cadena indice decide"
util/cola.sh practica/v4 8 "1 2 3 4 5 6" "agente" "cerca"
echo "$(date +%T) examen de practica terminado"
