#!/bin/zsh
# banco comun de practica (10 tipos x semillas 10-12 x 100 y 300 observaciones). Uso: banco.sh carpeta_de_salida [candidatos separados por comas] [procesos]
# Se salta lo hecho: si se corta, relanzar. Leer con banco_lee.py base carpeta
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1; mkdir -p "$1"
for n in 300 100; do for t in lineal tabla oculto fisica funcion azar cambia pequeno mixta episodio; do for k in 10 11 12; do echo "$1 ${2:--} $n $t $k"; done; done; done | xargs -P ${3:-2} -L 1 ./banco_uno.sh
