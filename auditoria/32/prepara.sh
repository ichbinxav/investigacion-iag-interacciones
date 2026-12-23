#!/bin/zsh
# Rehace las rutas perdidas al reiniciar. Uso: zsh prepara.sh RAIZ CARPETA_TEMPORAL ; luego AUD32=CARPETA_TEMPORAL python -I -B programa.py RAIZ ...
set -e; R=$1; T=$2; C=$R/compensacion_05B; Q=$R/agentes/reproducibilidad/rescate
mkdir -p $T/x/lib $T/cabeza/lib $T/codec
cp $C/lib/{comp.py,libmotor.so,modelo.py} $C/estados64/{comp64.py,gptqf.py,libmotor64.so,tablas64.npz} $R/auditoria/32/repaso.py $T/x/lib/
cp $Q/cabeza/lib/{codec.py,libwl22.so} $T/cabeza/lib/; cp $Q/codec/weights.py $T/codec/
sed -i '' "s#^sys.path.insert(0,'/private.*#sys.path.insert(0,'$T/codec')#" $T/x/lib/modelo.py; sed -i '' 's/HILOS=3/HILOS=1/' $T/x/lib/comp.py
