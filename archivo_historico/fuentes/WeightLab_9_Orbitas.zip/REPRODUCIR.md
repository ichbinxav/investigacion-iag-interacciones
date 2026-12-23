# WeightLab 9 · Órbitas
Rama privada del 20 de diciembre de 2026. **Los ZIP de pesos incluyen dos modelos autónomos y los registros necesarios para cambiar las proyecciones de salida de sus MLP.** Descomprimir por separado el paquete científico y los de pesos. Extraer Qwen05, Qwen15 y Variantes en la misma carpeta. Los tres archivos de texto comunes son idénticos. Usar ../pesos como ruta de los segundos en los ejemplos.

## Entorno

Linux x86-64, CPython 3.11 o posterior, g++ con AVX2, FMA y OpenMP. Ejecutar desde el directorio de este documento. Mantener un proceso a la vez si hay poca memoria. Para el análisis numérico bastan NumPy y los JSON. No se requieren credenciales. Cargar solo datos y ejecutables de confianza y verificar las huellas antes de la ejecución.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 BLAS9=1
export MALLOC_MMAP_THRESHOLD_=65536 MALLOC_ARENA_MAX=2
python -m pip install -r requirements.txt
sha256sum -c SHA256SUMS
python statistics9.py
(cd ../pesos && sha256sum -c SHA256SUMS_*)
python deploy.py verify ../pesos/Qwen05-utf.qo test.npy
python deploy.py verify ../pesos/Qwen15-utf.qo test7.npy
```

Hacer la comprobación de huellas antes de modificar resultados si se pretende conservar el original. La compilación de las bibliotecas nativas es automática. Para evitarla en ejecuciones sucesivas se pueden preparar las bibliotecas una vez.

```bash
g++ -std=c++17 -O3 -march=native -shared -fPIC -fopenmp lattice.cc -o _lat.so
g++ -std=c++17 -O3 -shared -fPIC entropy.cc -o _ent.so
```

## Verificar la perplejidad sin redes externas

El lector de deploy.py procesa una ventana a la vez y comprueba la huella del modelo y del conjunto de entradas antes de reutilizar resultados. Crear carpetas distintas por prueba. Las alternativas comparten información de forma que no hay que descargar el modelo BF16. Para cada modelo de salida el archivo .qo se basta a sí mismo junto con este software.

```bash
python variant.py ../pesos s limited ../small_pick.qo
python variant.py ../pesos s poolutf ../small_all.qo
python variant.py ../pesos b pickutf ../big_pick.qo
python variant.py ../pesos b poolutf ../big_all.qo
python deploy.py eval ../pesos/Qwen05-utf.qo test.npy ../scores/s_compact
python deploy.py eval ../small_pick.qo test.npy ../scores/s_limited
python deploy.py eval ../small_all.qo test.npy ../scores/s_all
python deploy.py eval ../pesos/Qwen15-utf.qo test7.npy ../scores/b_utf
python deploy.py eval ../big_pick.qo test7.npy ../scores/b_pick
python deploy.py eval ../big_all.qo test7.npy ../scores/b_all
```

También se puede crear el control sin protección para cada tamaño usando la variante base y el control con capas seleccionadas pero sin protección con pick. Por cada bloque, el programa evalúa las proyecciones corrientes directamente a partir del flujo comprimido. Para las MLP modificadas utiliza una banda de la proyección down cada vez. Las demás matrices se decodifican por proyección, con multiplicación FP32. El modo verify compara el producto de las bandas y el producto denso sobre una secuencia corta. No se ha implementado un kernel de GPU ni una generación autorregresiva con caché KV en esta rama.

El ensayo principal usa batch.py, que trata en paralelo las ventanas independientes sin atención entre ventanas y guarda el estado cada cuatro bloques. En 1.5B se reordenan de forma equivalente las filas de gate y up en el cálculo de las bandas con fastlayer. Las sumas en distinto orden y la BLAS pueden variar ligeramente. En esta revisión se endureció la comprobación de las entradas en los archivos temporales. Las cachés de trabajo antiguas no deben mezclarse con una nueva ejecución. El flujo de deploy.py está pensado para replicar los resultados sin esas cachés. El contador real del archivo determina los bits en todos los casos.

## Reconstruir la investigación

Los datos fuente comprimidos originales corresponden a big/q/mix.e8 de WeightLab_6_modelos.zip y big/fit.e8 de WeightLab_7_Qwen_1_5B.zip. Los SHA‑256 respectivos son 38783ad1a8df2f68be576821361ccbdc5e092f212a84b20cff2171de674f0d5b y aecf7cfbceb0e425818727e5b117e06a8fb78f9dd7203d6c4c3914327ff728c6. Los resultados históricos de referencia se incluyen con sus muestras y el recuento de bytes. fb_test y ref_score son controles locales de las rondas anteriores. Las implementaciones históricas y los datos de las referencias se conservan en los paquetes de las rondas 6 y 7.

Para regenerar la compresión, fijar SMALL al directorio con mix.e8, BIG al de fit.e8 y SMALL_HF al directorio con config.json y model.safetensors originales de Qwen2.5‑0.5B. En SMALL, fb.e8 es opcional, solo para repetir la referencia multilingüe de cuatro bits con extras.py ref. Se obtiene del modelo de cuatro bits de la ronda previa, SHA‑256 8e28c415ae82aa2ded3765a6abe3841af1b8ca28f2a78a716ebc11ff50858394. Para 1.5B, fetch9.py toma segmentos de los pesos BF16 de Hugging Face, preserva las 1.435 filas y permite a lab.py liberar los temporales de descarga tras guardar cada bloque. En esta ejecución las huellas de las 28 descargas por rango coincidieron en dos lecturas independientes. Usar un directorio temporal nuevo y no cambiar los hiperparámetros al retomar. Por defecto es /tmp/pre9.

```bash
mkdir -p /tmp/pre9
python fetch9.py utf
python lab.py s
python -u fetch9.py > descargas.log &
fetch_pid=$!
python lab.py b
wait "$fetch_pid"
diff ranges9first.log descargas.log
python batch.py s limited wiki
python batch.py s compact wiki
python batch.py s poolutf wiki
python batch.py b pickutf wiki
python batch.py b utf wiki
python batch.py b poolutf wiki
python statistics9.py
```

Comprobar el estado del productor en caso de interrupción de red. Para ejecutar la ruta sin proceso productor, resume9.py contiene una segunda implementación de recuperación de 1.5B con fit.e8 en el directorio actual. Se comprobó su sintaxis, pero la ruta probada de principio a fin es lab.py con batch.py. No sobrescribir informes que se deseen conservar. Los resultados de la ronda se obtuvieron con un hilo de BLAS para codificar y uno o dos para evaluar.

## Transferencia multilingüe y segundo bloque de 7B

Las fuentes son corpus de prueba Universal Dependencies r2.15, cada uno con sus condiciones de uso y atribución en el repositorio de origen. Se incluyen URL en ud.sh y transfer.sh, huellas y puntos de inicio en ud9.json. Se omiten el texto y sus identificadores tokenizados del ZIP. Se usan las primeras y últimas 129 posiciones de cada flujo. Las dos ventanas de cada lengua se agrupan para el remuestreo. Comprobar las huellas de los textos contra el JSON original.

```bash
cp ud9.json fuente_esperada.json
bash ud.sh ../datos1
bash transfer.sh ../datos2
python sample9.py ../datos1 ../datos2
diff fuente_esperada.json ud9.json
python batch.py s base ud
python batch.py s limited ud
python batch.py s pick ud
python replay.py s compact ud
python batch.py b base ud
python replay.py b utf ud
python statistics9.py
```

replay.py reutiliza el estado final solo en ventanas donde no hay ninguna fila modificada en la entrada y el cuerpo comprimido es idéntico. Recalcula los estados de las demás y vuelve a calcular la distribución de salida completa de todas. Para contrastarlo se puede usar directamente deploy.py eval con ud9.npy.

La prueba de 7B se reproduce por separado con los programas de deeper en el orden indicado. Usa rangos del primer fragmento del modelo Qwen2.5‑7B original. Los identificadores de WikiText se heredaron de la ronda 8. Son ventanas de 32 tokens filtradas para contener identificadores menores de 20.000. El ensayo usa las ventanas pares, ocho de calibración y ocho de prueba. Los archivos manifest registran las huellas de los pesos y estados. Esta evaluación local no mide perplejidad.

```bash
python deeper/check.py
python deeper/run.py
python deeper/matched.py
```

## Hipótesis y decisiones

La transferencia universal de la mejora local de la primera proyección de 7B queda refutada para estos controles y datos. Sigue abierta la hipótesis de que la protección de algunas filas aporte una mejora multilingüe con un coste muy pequeño. Se debe comparar con una selección aleatoria de igual tamaño, una basada en frecuencia y una validación independiente sobre tareas. El criterio de capas por error y la supresión de las constantes son exploratorios. La memoria de inferencia, la latencia por token, el consumo y la velocidad frente a motores industriales quedan sin comparar.

## Contrastes añadidos después de la prueba principal

Para el modelo grande se ofrece también el archivo autónomo Qwen15-all.qo ya reconstruido en el ZIP Qwen15_Todas. Es opcional si se dispone de las variantes. Las ventanas extra se seleccionaron después de conocer la dirección del efecto principal, sin modificar los pesos. El protocolo se conserva en extra_protocol.md y los identificadores en extra.npy. Usar los archivos de estado recién generados en la sección anterior antes de ejecutar head9.py. El programa comprueba que la pérdida inicial coincide con la evaluación guardada. No se asigna a un cambio exclusivo de la salida una mejora que requiere cambiar también la entrada.

```bash
python batch.py b poolutf ud
python head9.py s compact
python head9.py b utf
python batch.py b base extra
python batch.py b poolutf extra
python statistics9.py
python check_final.py
```

Para regenerar extra.npy a partir del fichero histórico de texto se puede usar python extra9.py /ruta/wikitext-test.txt. Para reconstruir las variantes y comprobar el primer ejemplo directamente desde el flujo autónomo, ejecutar python validate_eval.py ../pesos. Las cifras de tiempos de los ensayos incluyen interferencias por ejecución concurrente. El indicador start representa el número de bloques que ya estaban guardados al iniciar el proceso. Los tiempos no se presentan como una prueba comercial de rendimiento.

## Contenido del paquete y alcance

- El informe de resultados es WeightLab_9_Orbitas.md. TeoriaRobust.md y PriorRobust.md amplían las demostraciones y los antecedentes.
- comparison.csv, layers.csv y summary.json reúnen los cálculos. Los archivos con nombres terminados en _wiki.json y _ud.json contienen las observaciones emparejadas. En todas las tablas, s designa el modelo de 494 millones y b el de 1.544 millones. base conserva la codificación anterior, utf o compact protegen el vocabulario, poolutf cambia todas las proyecciones y pickutf o limited solo las seleccionadas. pick omite la protección.
- threshold.js contrasta los umbrales sobre los registros redondeados. statistics9.py trabaja con los registros originales. contrast12.json resume una rama paralela y contiene la huella del archivo de procedencia.
- PLAN.md recoge la regla previa. extra_protocol.md separa la extensión posterior. La primera ejecución se interrumpió por falta de recursos y se repitió. No se asignó ningún resultado de calidad a las ejecuciones interrumpidas. Los dos registros históricos de las 27 primeras proyecciones se conservan para comparar con la repetición. Los mensajes de ejecución que mencionan rutas locales se refieren al ordenador de trabajo, sin dependencia de esas rutas para el lector.
- Los archivos de tiempos y los resultados negativos se conservan por transparencia. No son un estudio de velocidad. Las métricas nuevas se efectuaron bajo carga concurrente.
