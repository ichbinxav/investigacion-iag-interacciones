# WeightLab · Ensayo de cancelación
El resultado principal se encuentra en report.txt. El candidato exploratorio con menor perplejidad en hold es improved/70_negative.bin, 21 955 254 bytes, 2,493972 bits por peso. Aumenta la perplejidad un 6,20 % frente al mejor control local de 4 bits. El límite solicitado era 2 %. Su mejora frente a C124 antes de la corrección es 0,335 %. La misma orientación no sirve para V4C. Leer METODO.md antes de interpretar el signo y la elección de modelos.

Resumen con NumPy en el directorio extraído
```
python report.py
```
Repetición de las pruebas principales sobre pesos guardados en Linux x86-64 AVX2/FMA, GCC con OpenMP, Python 3.12, numpy 2.3.5, scipy 1.17.0, zstandard 0.25.0. Ejecutar sobre una copia de confianza con espacio para temporales. Las salidas se sobrescriben.
```
bash check.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python baseline.py
(cd improved && PYTHONPATH=.. python gate.py && PYTHONPATH=.. python negative.py)
python report.py
```
En ausencia de ext.npy la versión entregada de negative.py solo repite hold. Para abrir el candidato desde improved/ tras compilar en el directorio padre
```
PYTHONPATH=.. python -c "from apply6 import *; print(Chosen('negative').eval(np.load('hold.npy')[:2]))"
```
El lector de improved/ usa rango dos y el lector de la raíz rango tres. No intercambiarlos. La operación de control revela si se leen bien los pesos. No mide velocidad de generación.

Las pruebas complementarias de ajuste desde cero requieren model.safetensors de EleutherAI/pythia-70m con SHA256 ebfa4e2f18696ebd83716a0d39fe2c025f2ff8483f72a83ca59c475692fc9d15 bajo el nombre 70.safetensors. Para LAMBADA se necesitan tokenizer.json de Pythia y los scripts getext.py y extprep.py del paquete. El texto y los identificadores de LAMBADA se excluyen. Para regenerar los ensayos complementarios tras compilar, preparar dicho tokenizador y modelo y usar una copia separada.
```
python extprep.py
python hidden.py
python fit6.py
python screen.py
python final6.py
python sign.py
python rowfit.py
python roweval.py
cp ext.npy 70.safetensors improved/
(cd improved && export PYTHONPATH=.. && python fit6.py && python -c "from apply6 import *;write('joint',1)" && python negative.py && python excheck.py)
```
Los 256 casos externos miden únicamente la última palabra de un token con los 32 tokens anteriores como contexto. No son comparables en valor absoluto a WikiText-2.
