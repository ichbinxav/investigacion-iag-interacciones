# WeightLab 6 · Reproducción del estudio privado

Trabajar en una copia. Los comandos de medición vuelven a escribir los JSON en el directorio correspondiente. Solo cargar estos archivos de confianza. Linux x86-64 AVX2/FMA, g++ con C++17, OpenMP, Python 3.12. La referencia de ejecución es una CPU Intel Xeon Platinum 8573C con NumPy y SciPy. La fluctuación de BLAS, compilador y agrupación de ventanas puede modificar decisiones discretas. Los datos no prueban equivalencia con todos los runtimes comerciales.

## Revisar sin descargar modelos

Desde la raíz del ZIP de investigación, en un entorno limpio, antes de modificar resultados.

```bash
sha256sum -c SHA256SUMS
python -m pip install -r py/requirements.txt
python check6.py
OPENBLAS_NUM_THREADS=1 python check_hull.py
OPENBLAS_NUM_THREADS=1 python stats.py
(cd py && python hull.py 1.24 1.49 1.71)
```

El directorio py/menus contiene costes, masas y contribuciones en las 1.536 posiciones de calibración. Las pérdidas no son textos. Los vectores *_hold.npy y *_confirm.npy tienen cuatro columnas con pérdida por predicción, acierto, frecuencia de entrenamiento de la etiqueta y confianza máxima. Las últimas 512 y 1.024 filas respectivamente son los finales del ejercicio externo. Las ventanas de WikiText-2 contienen 128 predicciones. La métrica principal es el cociente de perplejidades, calculado exponenciando la diferencia de medias de pérdidas en nats. El remuestreo de stats.py usa ventanas emparejadas y semilla 20261220. La tabla de Smol también aporta una sensibilidad agrupando ventanas contiguas. Los tiempos se midieron con otras tareas concurrentes.

## Lectura de los archivos de pesos

Descomprimir los dos archivos opcionales de pesos sobre la misma estructura. Las licencias y el tokenizador repetidos son idénticos. Comprobar las huellas en los manifiestos de cada entrega. El modelo de 1B necesita su archivo de pesos de WeightLab_6_1B.zip, los otros cuatro están en WeightLab_6_modelos.zip. El formato es experimental y no se abre como un checkpoint de Transformers.

```bash
cd py
bash setup.sh
source ./env
python model.py 70 c124:hold level3:hold
python billion.py mix
python joint.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python bench5.py
cd ../big
python experiment.py q test
cd ../smol
python experiment_s.py comp test
```

Las variantes pkg25 y pkg3 se entregan en la investigación como archivos ZIP de extensión .bundle. Cada uno contiene configuración, pesos y tokenizador LZMA. Se pueden extraer los .bin en py y ejecutar python model.py 70 pkg25:hold pkg3:hold. La prueba separada de lectura de todos los modelos no exige descargar originales. El lote completo puede necesitar más RAM que la versión por fragmentos.

## Regenerar Pythia

Los controles congelados 70_safe.bin, 70_v4c.bin y 70_a3.bin se entregan con la investigación. Para reconstruir las variantes se necesita además el modelo original de la misma huella. Los dos Pythia usan el mismo tokenizador. Los scripts de preparación y los insumos pequeños se incluyen. Obtener WikiText mediante big/fetch.py data. Se requiere acceso de red para los originales y para el ejercicio basado en LAMBADA. La mezcla de datos de texto en WikiText no garantiza independencia por documento.

```bash
set -e
(cd big && python fetch.py data)
cd py
bash setup.sh
source ./env
curl -fLsS https://huggingface.co/EleutherAI/pythia-70m/resolve/main/model.safetensors -o 70.safetensors
grep -E ' (70.safetensors|tokenizer.json)$' inputs.sha256 | sha256sum -c -
ln -sf ../big/corpus/wikitext-test.txt wikitext-test.txt
python hold.py
python source6.py
python bank.py
# Apartar los menús entregados para regenerarlos a partir del modelo
mv menus menus_archivados
mkdir menus
python select6.py 1.24 1.49 1.71
python tilt.py 1.24 1.49 1.71
python three.py
python hull.py 1.24 1.49 1.71
python eval6.py safe v4c fp a3 c124 r124
python ablate.py
ln -sf 70_c124.bin 70_bridge.bin
python bridge.py
python portable.py
python repeat6.py
python joint.py
curl -fLsS https://huggingface.co/EleutherAI/pythia-1b/resolve/main/model.safetensors -o 1000.safetensors
sed 's@/tmp/1b.safetensors@1000.safetensors@' 1b.sha256 | sha256sum -c -
python billion.py build mix ref fp
python crossover.py
```

Se cargan por separado las tablas de entrada y salida de Pythia. En el cruce 1B se utiliza la permutación de las tablas elegidas para ese ensayo. Model.hidden aplica RoPE en el primer cuarto de cada cabeza y el residual paralelo de GPT-NeoX. Los pesos fuente F16 se ejecutan en FP32. Los archivos .npy de frecuencias y las ventanas originales proceden de las rondas anteriores. prior.py y data.py admiten los parquet locales de inputs.sha256. El índice comprimido variable se reserva antes de decidir los bloques y se comprueba de nuevo en el archivo real. En bridge.log, la línea del nombre de parche da el coste total y la línea bridge muestra únicamente la parte base. La corrección de proyección r124 reescribe los mismos bytes.

## Regenerar Qwen y SmolLM2

La carpeta smol aporta su propio protocolo. Para Qwen, ejecutar los siguientes comandos en big. Los lectores difieren en el tamaño de bloque de embeddings. El lector FB de holdq.py usa 8.192 filas para la referencia de 4 bits. El nuevo lector MixRead usa 2.048 y cuatro direcciones protegidas. La lectura del encabezado usa la clase correspondiente a cada archivo, no hay detección automática de formato.

```bash
set -e
python fetch.py q data
python prep.py q
python experiment.py q make test
python codec.py q wl4 make test
python legacy4.py q fb make test
python holdq.py q corpus/wikitext-test.txt mix fb wl4
cd ../smol
python fetch.py s data
python prep.py s
bash both.sh
cd ..
python stats.py
```

Los archivos BF16 y los controles históricos de ambos modelos conservan sus métricas congeladas de 8.160 etiquetas. En Qwen se leyó además el binario de control en 4.080 posiciones nuevas. Para recrear BF16 se puede ejecutar python model.py q dentro de big. La tasa de Qwen y Smol incluye tokenizador y configuración. Las comparaciones a 4 bits usan implementaciones locales de la familia E8 con realimentación. No se presenta la evaluación como una competición contra todas las librerías externas.

## Custodia y alcance

No se ha divulgado el código ni presentado una patente. Las referencias de terceros mantienen sus términos. Los archivos de resultados incluyen variantes que perdieron. Los nombres de métodos se refieren a esta investigación, no a productos oficiales. Los informes de anterioridades y teoría son auxiliares, el informe WeightLab_6.md contiene las conclusiones experimentales. El ahorro de archivo no implica ahorro de RAM de producción ni de energía.

Después de generar Pythia-1B se puede ejecutar python feedback1.py dentro de py. Graba una copia del modelo mix con nuevos sesgos en 1000_feedback.bin y comprueba su longitud. Requiere el modelo original para la calibración. La prueba es posterior al intercambio y exploratoria. El paquete de pesos 1B entrega mix, la versión anterior al ajuste.

Las fuentes de las correcciones heredadas de WeightLab 5 se integran en joint.py, direct.cc y bridge.py. Se recuperaron también los resultados previos de las pruebas de corrección funcional. Los nuevos sesgos se ajustan sobre los estados de C124. Los tiempos de bench5.py están afectados por la carga concurrente. La versión de control de 4 bits para Qwen se reconstruye usando el códec legado legacy4.py desde big, según los comandos anteriores. Los tres archivos .e8 no deben intercambiarse entre lectores sin comprobar el tipo de bloque.

**Aplicar la corrección 1B sin el original.** En el directorio py con 1000_mix.bin de la entrega ejecutar python patch1.py y después python billion.py feedback. El primer programa comprueba las huellas SHA-256 antes y después y exige que el destino no exista. El parche de transporte feedback.bias sustituye 16 vectores existentes. Para inferencia solo hace falta el nuevo archivo del mismo tamaño. No sumar al coste de un único modelo dos copias alternativas. Usar una copia de trabajo si se desea preservar los JSON originales. No ejecutar con python -O, que desactiva verificaciones de integridad.
