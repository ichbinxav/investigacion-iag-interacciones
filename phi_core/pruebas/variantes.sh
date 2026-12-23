#!/bin/zsh
# mide los arreglos dudosos del revisor con los lenguajes de verdad, en mundos de practica. Se puede relanzar: se salta lo hecho.
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for a in - fia vigila constante fia,vigila,constante; do for t in lineal tabla oculto fisica funcion azar cambia pequeno mixta episodio; do for k in 4 5 6; do echo "$a $t $k"; done; done; done | xargs -P 8 -L 1 ./variantes_uno.sh
