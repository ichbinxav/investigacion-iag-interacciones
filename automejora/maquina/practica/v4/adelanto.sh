#!/bin/zsh
# adelanta el examen de practica con las vidas ya completas (la Memoria de la vida 5 la hace sigue.sh al acabar)
cd "$(dirname "$0")/../.."
util/cola.sh practica/v4 5 "1 2 3 4 6" "nueva memoria compresor inventora otra referencia" "cerca cadena indice decide"
util/cola.sh practica/v4 5 "5" "nueva compresor inventora otra referencia" "cerca cadena indice decide"
echo "$(date +%T) adelanto terminado"
