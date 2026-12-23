# WeightLab 7 · Reproducción del ensayo estricto

Trabajo privado. Usar copias de los archivos locales de confianza y un entorno vacío. La entrega de investigación contiene código fuente, huellas, ventanas tokenizadas, tablas y resultados. Los otros dos ZIP son opcionales para la comprobación matemática. Las tasas de despliegue excluyen el código común del lector, los informes y los conjuntos de prueba.

## 1. Comprobar la prueba con un equipo sin GPU

Linux x86-64, CPU de referencia Intel Xeon Platinum 8573C con AVX2 y FMA, Python 3.12.16, g++ 14.2.0 y OpenMP. El verificador necesita NumPy y el compilador, sin pesos, internet ni optimizador. No usar Python con optimización que suprima assert. Ejecución en el directorio extraído. Las mediciones vuelven a escribir archivos de resultados. Verificar primero las huellas.

```bash
sha256sum -c SHA256SUMS
python -m pip install -r py/requirements.txt
python test7.py
cd py
source ./env
python replay7.py
python negative7.py
python check7.py
python audit7.py
python stats7.py
python spectral7.py
```

El comando replay7.py reconstruye los planos desde witness7.npz, comprueba órdenes y márgenes en C++ sin resolver problemas de optimización. negative7.py debe detectar una alteración intencionada y terminar correctamente. check7.py comprueba instancias sintéticas. Para buscar una prueba nueva desde las masas guardadas, ejecutar mkcert7.py y después replay7.py en una copia. La solución de programación lineal puede variar según la versión. Los certificados ya incluidos se verifican de forma independiente de ella. Los cálculos de sensibilidad opcionales son los siguientes.

```bash
python dominance.py pkg25_joint
python tangent7.py pkg25_joint
python tree7.py pkg25_joint
python combo7.py
python prune7.py c124 pkg25
```

Los últimos dos informes de coma flotante pueden arrojar brechas de signo negativo de unas unidades de redondeo en la última cifra. El resultado utilizado en el informe proviene de certificate.cc y replay7.py. La carpeta anteriores contiene el contexto de la versión 6 y los resúmenes históricos, sin sus dependencias pesadas. Los enlaces a sus anexos se entienden en su entrega original.

## 2. Pythia

Extraer WeightLab_7_Pythia.zip sobre la raíz de la investigación, conservando el subdirectorio py. El ZIP contiene los pesos de partida y las referencias de 70M. Las correcciones del ZIP de investigación se superponen a esos bytes para facilitar las ablaciones. portable7.py materializa y vuelve a leer los ZIP de despliegue con los parámetros sustituidos en su posición, sin parches en tiempo de inferencia. Necesita un directorio de salida vacío. Los cuatro ZIP internos comparten nombres de pesos, por lo que se extraen por separado.

```bash
cd py
source ./env
bash setup.sh
python portable7.py ./deploy
python validate7.py 1000 fresh7 mix:base mix:joint
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python inference7.py direct
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python inference7.py dense
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python inference7.py verify
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python roll7.py dense
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python roll7.py direct
python roll7.py verify
```

Desde py, también se puede extraer deploy/70_pkg25_jointmenu.zip en py y ejecutar python model.py 70 w7:fresh7 para medir sólo la perplejidad de ese fichero, sin la prueba LAMBADA. El original y la referencia 1B se regeneran mediante los comandos siguientes. Para evitar reemplazar una base local al repetir billion.py build, usar un segundo directorio de trabajo. Los archivos generados desde cero pueden tener distintas huellas al cambiar hardware, bibliotecas y entorno. Los datos se sirven públicamente mediante las direcciones siguientes.

```bash
cd py
source ./env
bash setup.sh
curl -fsSL https://huggingface.co/EleutherAI/pythia-70m/resolve/main/model.safetensors -o 70.safetensors
curl -fsSL https://huggingface.co/EleutherAI/pythia-1b/resolve/main/model.safetensors -o 1000.safetensors
grep -E ' (70.safetensors|tokenizer.json)$' inputs.sha256 | sha256sum -c -
sha256sum -c 1b.sha256
python check_link.py
python joint7.py 70 pkg25 joint diag biasgrid tied
python head7.py pkg25 joint
python joint7.py 1000 mix joint diag bias
python validate7.py 70 dev pkg25:base pkg25:jointmenu pkg25:jointnorm pkg25:jointls
python billion.py build
python validate7.py 1000 fresh7 ref:base mix:base mix:joint fp:base
```

En la entrega se han conservado los flujos locales de partida. Para la reconstrucción completa de los Pkg históricos desde FP16 usar la cadena de WeightLab 6 indicada en su README, incluida la selección de vocabulario de portable.py. La presente investigación no exige rehacerla para verificar las mejoras de la versión 7.

La reproducción de la prueba secundaria LAMBADA necesita el texto público original. fresh7.py lo descarga si es necesario. Las 512 etiquetas y sus contextos no se redistribuyen. La comprobación de WikiText-2 y el muestreo se realizan así desde la raíz.

```bash
(cd big && python fetch.py data)
cd py
source ./env
ln -s ../big/corpus/wikitext-test.txt wikitext-test.txt
python fresh7.py
python validate7.py 70 fresh7 safe:base pkg25:base pkg25:joint pkg25:jointmenu fp:base pkg3:base
```

## 3. Qwen2.5-1.5B

Extraer WeightLab_7_Qwen_1_5B.zip en la misma raíz que el código. Para la prueba rápida sólo se necesitan big/fit.e8, el archivo de tamaño, el código y test7.npy. El lector controla la huella SHA-256, comprueba la suma de parámetros y decodifica matrices locales. El modelo tiene pesos compartidos. El formato QE81 sirve para este lector y no se abre directamente con Transformers.

```bash
cd big
source ../py/env
python score7.py . fit
```

Para regenerar todos los flujos usar una copia separada, con varios GB de espacio y red. La primera vía descarga el checkpoint completo en flujo y la segunda obtiene rangos en orden de ejecución. Las huellas de los rangos de la segunda aparecen en round1.log, round3.log y round4.log. El modelo observado en Hugging Face tenía revisión 8faed761d45a263340a0528343f099c05c9a4323. run.sh y range7.py consultan main. Verificar la huella de origen a961db72e75d52b18e6b0c9d379e51a26973b233385e0e127fdda7d648aec796 o sustituir main por la revisión si se actualiza. Conservar los JSON originales en otra carpeta antes de ejecutar.

```bash
cd big
source ../py/env
bash run.sh ./rebuild
python score7.py ./rebuild ref wl7
python refit7.py ./rebuild
python score7.py ./rebuild fit
```

refit7.py reanuda el cálculo mediante cache/progress.npz y el flujo parcial del mismo directorio. Usar un directorio nuevo para empezar de cero. El lote inicial de seis ventanas pertenece a validación. Los cuatro lotes de prueba siguientes se usan sólo para el original BF16 y no entran en la cuantización. Las ventanas son independientes en el mecanismo de atención. El proceso sufrió interrupciones de memoria. Se redujo el tamaño de lote, se reutilizaron capas terminadas y se verificó la lectura completa de las 28 capas. Los tiempos de round4.log sólo miden el último tramo de la compresión. El tiempo de score3.log corresponde a la evaluación completa del candidato. La verificación del estado de trabajo y la generación de los resúmenes se pueden repetir después desde py con audit7.py y stats7.py.

## 4. Estado y continuación

La estimación de consumo se limita a tiempos de pared y memoria del proceso. No se asignaron GPU, no se midieron vatios ni se facturó infraestructura. El lector incremental de Pythia admite el formato estudiado. Los captadores BF16 de Qwen y el empaquetador de Pythia pueden servir para comparar otras precisiones con el mismo tokenizador. Para escalar, ejecutar en un sistema con más memoria, comprobar primero RoPE, arquitectura y vector de logits contra la implementación oficial y adaptar el formato a cada checkpoint. No hay una ejecución de 7B disponible aquí. Los comparadores industriales y las pruebas de capacidades siguen pendientes.
