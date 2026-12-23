# WeightLab 11 · Órbitas

Investigación privada, 20 de diciembre de 2026. Esta entrega continúa la rama Órbitas 10. Los nombres de los ficheros de la rama paralela responden a otro contador. Empezar por el informe, la tabla grid.csv y la vista interactiva.

## Auditoría ligera, sin descargar el modelo

Usar una copia de trabajo nueva, Linux x86‑64 y Python 3.12. Para las operaciones de comprobación bastan NumPy, SciPy y threadpoolctl. Las versiones utilizadas están en requirements.txt. La inferencia emplea además g++, OpenMP y un procesador con AVX2 y FMA. El ejemplo de texto libre requiere tokenizers. Con archivos de confianza y sin desactivar las aserciones de Python, en la carpeta descomprimida ejecutar lo siguiente.

~~~bash
sha256sum --quiet -c SHA256SUMS
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python validate11.py
python uncertainty.py
python awq/audit.py
python gptq/audit.py
python analyze11.py
python exact11.py
python autovalidate.py
python integrity11.py
python contrast_check.py
python refine_summary.py
python pooled11.py
python report11.py
python page.py
~~~

El verificador valida las cabeceras, la cobertura de 264 rangos BF16, el inventario de archivos y la selección por presupuesto. Los resúmenes y pérdidas permiten recalcular tamaños, perplejidad, mínimos, incertidumbre y las decisiones de validación. Verificar de forma independiente que los pesos produjeron esas pérdidas requiere repetir la inferencia. Las huellas de los registros identifican el contenido observado. No son una prueba externa de procedencia.

- protocol.md, schedule.md y confirm.md fijan la regla de decisión, el reparto interno y la extensión. protocol.sha256 detecta cambios locales y no es una inscripción pública con sello de tiempo.
- Los 16 modelos corresponden a índices de 0 a 15 en orden creciente de tope. En sweep_main.npz y sweep_extra.npz, candidates contiene los índices absolutos de las filas. labels son identificadores de los objetivos. loss, pred, acc y conf contienen pérdida en nats, token más probable, indicador de acierto y probabilidad máxima, respectivamente.
- Cada fila aporta 1.024 pérdidas agrupadas en ocho secuencias de 128. No se concatenan los textos entre ventanas. WikiText‑2 raw en inglés, identificadores Qwen ya archivados. ControlMuestras.md describe el origen histórico de las matrices. De extra.npy solo se emplean las primeras ocho ventanas en esta entrega.
- GPTQ.npz es el registro principal de Órbitas 10. score_extra.npz conserva el control histórico de vocabulario E8 del segundo lote. awq y gptq contienen las nuevas mediciones de las dos referencias de cuatro bits nominales. Se puede recalcular cada una con su run.sh. Los ficheros summary.json incluyen recuentos y auditorías.
- index.json consigna tamaños físicos, huellas y todas las decisiones de las 196 proyecciones. Los mismos datos de vocabulario se comparten entre candidatos. Los archivos .pair solo se usan para la búsqueda. Cada modelo desplegado necesita una opción por franja. El formato de archivo se explica en math11.md y reader11.py.
- windows.csv resume la NLL y el acierto por ventana. outcomes.json contiene el barrido, confirmation.json la extensión y resampling.json la enumeración exhaustiva de la ley empírica de remuestreo. La sensibilidad empírica no es la probabilidad de éxito en producción.
- contraste.md y contrast.json aíslan el efecto de la salida mediante un cruce de matrices. cross.npz contiene las pérdidas necesarias para recalcularlo. Este diagnóstico en la muestra principal queda fuera de las 16 configuraciones que compiten.
- supplement.md registra cinco pruebas seleccionadas después de conocer la curva principal y una réplica del extremo superior. extra_plan.json contiene las decisiones de los cinco bloques que pueden cambiar. El resto coincide con 4,0. Los dos refine_*.npz guardan las pérdidas por token. El cálculo de refine.json amplía la familia de contrastes sin invalidar la comparación primaria ni sustituir sus resultados.
- Los anexos de antecedentes son exploratorios. No se ha publicado el trabajo ni solicitado una patente.

## Volver a comprimir desde BF16

El paquete de investigación incluye el código y los datos de las mediciones. Las matrices de varios gigabytes se regeneran desde la fuente pública. En una segunda copia del paquete, en una carpeta con espacio para el banco de candidatos y los temporales (12 GB libres recomendados, más si se exporta un modelo), instalar las dependencias y ejecutar estas órdenes. La regeneración escribe nuevos resultados en la copia. R11 apunta a una carpeta vacía que se crea para esta ejecución.

~~~bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 WORKERS=4 STRIPS=4
export R11="$(mktemp -d "$PWD/trabajo.XXXXXXXX")"
python -u rebuild11.py | tee reconstruccion.log
~~~

El script descarga los fragmentos BF16 y verifica sus huellas guardadas antes de usar los datos. El repositorio público se sirve desde main, de modo que un cambio en el origen puede detener la comprobación. La puntuación de los candidatos se contrasta con los controles ya archivados. Para volver a calcular los controles nominales de forma aislada, ejecutar bash awq/run.sh y bash gptq/run.sh en copias de trabajo. Ambos scripts descargan de repositorios oficiales. El control de coste GPTQ‑E8 es histórico de Órbitas 10. Su puntuación se incluye por posición.

El script secuencial de regeneración usa las mismas rutinas matemáticas que el ensayo, con otra planificación para evitar esperas entre procesos. La ejecución original procesó las matrices en paralelo con la evaluación de prefijos disponibles. El número de hilos, el orden de los productos y la versión de BLAS pueden modificar los últimos decimales y algunas decisiones de redondeo. La regeneración completa desde cero con el script secuencial no se ha repetido en una segunda máquina. La auditoría ligera no incurre en ese coste.

## Exportar y leer un candidato

En la misma sesión de terminal, después de la regeneración, elegir un entero del 25 al 40. Por ejemplo, 35 exporta el modelo cuyo tope es 3,5 bits por parámetro. La carpeta de destino debe ser nueva.

~~~bash
python path11.py 35 "$R11/exportado"
python reader11.py "$R11/exportado" 'The capital of France is'
~~~

Para obtener solo el banco de pesos más sus tamaños, añadir --encode-only al ejecutar rebuild11.py. El lector devuelve un token de texto crudo y procesa una capa cada vez. Es un prototipo de referencia CPU. La aritmética transitoria está en FP32. Los resultados de tamaño no son cifras de RAM o VRAM y no incluyen software común, comprobaciones científicas ni las envolturas de transporte. La implementación no está integrada como modelo nativo de transformers, llama.cpp o vLLM.

## Incidencias y trazabilidad

El primer intento detectó franjas que compartían exactamente el mismo coste porque ambas consignas habían quedado saturadas. Se verificó que el contenido también coincidía. La codificación posterior procesó las filas por lotes tras un agotamiento de memoria en el bloque inicial. Se reanudaron compresión y evaluación desde estados completos para pasar a productos FP32 por filas independientes. En la transición se reservaron temporalmente los ficheros de entrada del bloque siguiente para detener el lector anterior en la frontera entre bloques. De ahí las interrupciones documentadas en los registros de trabajo. No se sustituyeron resultados de calidad ni se filtraron posiciones. El proceso de regeneración unificado evita esa coordinación. Los archivos de control detallan las limitaciones de los lectores propios y las comprobaciones realizadas.

## Exportar una variante de la extensión

Al terminar la regeneración se puede exportar cualquiera de las cinco variantes adicionales usando el nombre exacto de extra_plan.json, por ejemplo con `python extra_run.py export 3.9-att "$R11/reparto"`. Las opciones se reconstruyen con las mismas franjas de pesos y el mismo lector. Para regenerar los planes por separado si se ha ejecutado solo la codificación, usar primero `python extra_plan.py`. En el ensayo original se conservó el estado de la extensión en la salida del bloque 21, mediante prefix11.py watch. La réplica desde cero calcula el mismo prefijo directamente. La réplica del extremo 4,0 permite comprobar la coherencia de los dos caminos.
