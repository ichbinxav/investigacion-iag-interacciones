# WeightLab 12 · Órbitas

Investigación privada de compresión de modelos. Esta edición continúa el barrido de Órbitas 11. El contador de otros experimentos con el mismo prefijo es independiente. Para entender el resultado, leer el informe y protocolo12.md, supplement12.md, Ley12.md e IP12.md. Los anexos son privados. No se ha registrado ni divulgado una invención.

## Comprobar la entrega sin descargar pesos

Usar una copia de trabajo en Linux x86‑64 con Python 3.12. Mantener activas las aserciones. NumPy y SciPy bastan para la comprobación ligera. Los resultados derivados se regeneran en el directorio, por lo que conviene extraer una copia nueva antes de repetir. La carpeta reference contiene las puntuaciones de los tres controles reutilizados y las herramientas históricas de las dos versiones oficiales. Los scripts de referencia son independientes de los de la rama principal.

~~~bash
python -m pip install -r requirements.txt
bash check12.sh
~~~

El verificador comprueba las huellas, la contabilidad por archivo y franja, la posición de las etiquetas y las perplejidades. También se ensayan derivadas por diferencias finitas, casos sintéticos y una etapa de asignación simulada en un directorio temporal. La coincidencia de las huellas es un control de consistencia. La demostración independiente de que los pesos produjeron las pérdidas requeriría repetir la inferencia.

## Reconstrucción completa

Usar **otra extracción limpia**. Se necesitan curl con acceso a Hugging Face, g++ con OpenMP, instrucciones AVX2 y FMA y espacio temporal para los pesos, alternativas, activaciones y gradientes. Reservar por prudencia unos 35 GB de disco libres, más 3,34 GB por candidato exportado. No se incluye el banco de pesos de varios gigabytes. Las cabeceras b1…b4, los intervalos y las huellas fijan el contenido BF16 esperado aun cuando cambie la rama pública. Si cambia un fragmento, se rechaza. Los archivos .npy traen los identificadores de los contextos exactos.

~~~bash
python -m pip install -r requirements.txt
bash run12.sh
~~~

El lanzador conserva los resultados de esta edición en saved12. Descarga primero y codifica después. La ejecución original solapó descarga, preparación de vocabulario, lectura por bloques y compresión temporal **sin pérdida** de algunos rangos BF16 debido a la capacidad de los discos temporales. buffer12.py verifica las huellas tras restaurarlos. La ejecución secuencial ordinaria no necesita esa compresión ni zstandard. R11 es el nombre heredado de la variable que señala el espacio de trabajo. Los informes Markdown corresponden a la ejecución archivada, no se reescriben automáticamente. Se deben comparar los nuevos JSON y CSV. Distintos compiladores, redondeos y tiempos del optimizador entero pueden cambiar las asignaciones. Los ficheros plans12.json y features12.npz permiten separar esos motivos.

Se puede interrumpir y relanzar cada etapa tras ejecutar `source setup.sh`. Ejecutar `python get12.py` para reintentar rangos incompletos y verificar su contenido. Una vez completos, usar `python attest12.py`, `python env12.py`, `python fit12.py`, `bash continue12.sh`, `bash additional.sh`, `python contrast12.py` y `python validate12.py` por orden. Si cambia la configuración o se corrompe una salida, crear una ejecución nueva. No reutilizar un estado de otro plan. En una copia separada, los controles oficiales pueden repetirse con `bash reference/awq/run.sh` y `bash reference/gptq/run.sh`. Los controles GPTQ con vocabulario E8 y BF16 se incluyen como puntuaciones históricas, no como una ejecución nueva de los controles.

## Exportación y lector

Una vez terminado el recorrido completo, ejecutar lo siguiente desde su carpeta de trabajo. G se puede sustituir por F, C, S o P. El lector genera una predicción codiciosa a partir de texto sin plantilla. El corrector exploratorio se calibró con ventanas de 128 posiciones.

~~~bash
source setup.sh
python eval12.py G ejemploG
python reader12.py ejemploG 'The capital of Spain is'
python correct12.py ejemploCV
python reader12.py ejemploCV 'The capital of Spain is'
~~~

El formato selecciona un solo flujo por franja. La longitud y el orden bastan para reconstruirlo. Las máscaras del banco, los flujos descartados y los gradientes no se usan al exportar. Los pesos densos se reconstruyen por matriz y la aritmética es FP32. Los archivos resultantes requieren el lector específico. No se aporta un motor CUDA, una aceleración medida ni una medición de memoria de producción.

## Archivos de evidencia

- **ranges12.tsv** identifica los intervalos de origen con final excluido. fetch.log y download.log son los inventarios previos de contraste.
- **features12.npz** guarda la referencia a la matriz, profundidad, franja, número de pesos, amplitud, estadísticas, objetivo orientativo, suma de cuadrados y suma con signo por coordenada. stats tiene columnas de bytes reales, energía del error de pesos, de salida de calibración, de salida reservada y de proyección en ocho modos. Para la tasa se emplean siempre los bytes físicos. La columna guide contiene las consignas previas a ordenar por longitud.
- **bytes12.json**, **plans12.json** y **manifest12.json** describen costes, alternativas, certificados y huellas de los flujos escogidos. **bound12.json** añade la cota conjunta y las diferencias entre máscaras. La cota denominada certificate_separable para C en plans12 solo corresponde al componente G.
- **scores12.npz** registra NLL por token, etiqueta, predicción, acierto y confianza máxima. **windows12.csv** contiene NLL por ventana. **comparacion12.csv** recoge los resultados por variante y por lote. **results12.json** contiene las reglas de decisión y su incertidumbre.
- **law12.json** y **contrast12.json** describen las pruebas locales y de dirección. La puntuación de orden local de C en law12 reproduce el componente G. bound12 añade el marginal con término cruzado evaluado con todas las franjas a la tasa baja. Son diagnósticos diferentes.
- **factorial12** y **cv12**, en formatos JSON y NPZ, registran las ablaciones secundarias. **more12.json** incluye sus resultados. **delta12.bin** es el corrector, sin los pesos de base. **logs** documenta la ejecución principal.
- **reference/ControlMuestras.md** documenta la procedencia histórica de cal7, test7 y extra. reserve_source.npy procede de la calibración de la rama paralela WeightLab 17. prepare12.py escoge de ahí los contextos auxiliares sin coincidencias de ocho tokens. Los resultados de calidad de aquella rama usan otro protocolo y no entran como controles.
- **wide12.md**, **wide12.csv** y **wide12.json** documentan el contraste posterior en el que se varía el salto de tasa. Para regenerarlo desde BF16 en una copia de trabajo se ejecutan `python wide12.py` y `python wide_stats.py`. En una reanudación manual, realizar estos dos pasos además de los indicados arriba. wide_stats.py solo necesita los datos de wide12.csv.
- **transferlaw.md**, **transferlaw.csv** y **transferlaw.json** recogen el ensayo posterior de transferencia de la curva corregida a O y MLP. `python transferlaw.py` requiere los pesos de partida y el banco de candidatos. `python transferstats.py` repite las estimaciones y comparaciones desde los dos CSV de intervención, sin volver a calcular pesos.
- **amendment12.md** indica por qué el contraste primario de interacción de dos bloques era inviable. supplemental_runner.py elige el contraste aplicable. La reproducción de este informe presupone las máscaras archivadas. Si un optimizador distinto cambia los ascensos, verificar la identidad del segundo bloque en factorial12.json antes de interpretar el contraste.

Para solapar el control corrector con la inferencia principal, esta ejecución usó pairedcv12.py, que lee directamente las mismas etiquetas de test7 y extra. La versión secuencial correct12.py lee la copia contenida en scores12.npz. more12.py exige coincidencia exacta. La estimación de las correcciones solo utiliza las filas de calibración.

## Consulta y generación del informe

`WeightLab_12_Orbitas.html` es un lector sin conexión. Cambiar la referencia o tolerancia no vuelve a cuantizar el modelo. Los resultados secundarios de comparación de controles están en effective12.md y effective12.json. Tras regenerar las puntuaciones, `python effective12.py`, `python report12.py` y `python explorer12.py` generan los datos comparativos y las dos vistas. Para verificar de forma opcional la interacción se usan Playwright para Python y Chromium del sistema mediante `python test_explorer12.py WeightLab_12_Orbitas.html`. Estas dependencias opcionales no se necesitan para los cálculos.

## Comprobación adicional del archivo físico

Tras observar la comparación del corrector con su ablación, se exportó la variante sin él. Con el banco ya creado, `STRIPS=1 python replay12.py ejemploBase` reconstruye los 267 archivos, comprueba los bytes y repite las primeras 128 predicciones de cada lote con el lector independiente y una segunda implementación de la normalización de probabilidades. Usar un destino nuevo. El programa necesita 3,34 GB libres para esta exportación. `python replay_check12.py` verifica la concordancia desde las pérdidas guardadas. Se comprobó esa fracción para la lectura física, además de la evaluación principal de la ablación en los 2.048 objetivos.

`python joint12.py` amplía el contraste simultáneo a las cinco opciones, el corrector y su ablación frente a las cuatro referencias. Se realiza después de observar la ablación, por lo que su carácter es exploratorio. Los resultados primarios siguen en results12.json.

La evaluación principal se interrumpió por una terminación del proceso con código 137 tras el bloque 16. Se continuó con el mismo estado guardado y la huella de plans12.json. El programa restart12.sh registra el modo de reanudación. Los pesos no se modificaron.

## Solo reconstruir un candidato

En otra copia limpia y con las dependencias de la ejecución completa, `bash one12.sh base` regenera la variante sin corrector en model12, comprueba los 267 archivos y evita el cálculo de gradientes, la optimización y la evaluación completa. También admite F, C, S, P, G y CV. Utiliza el reparto archivado y vuelve a formar la pareja de codificaciones por franja desde BF16. Se exige que los flujos escogidos tengan las huellas archivadas. Diferencias numéricas de plataforma o de bibliotecas pueden impedir una regeneración idéntica. La ruta corta completa no se ha repetido desde cero en otro equipo.

## Certificación finita y lector de F

`python certify12.py` compara las pérdidas con el umbral en aritmética racional. `python verify_radius12.py` contrasta el cálculo por programación lineal. `STRIPS=1 python replayF12.py` exporta y comprueba físicamente la variante F. En una ejecución completa con las dos exportaciones y el banco de búsqueda, reservar unos 45 GB de disco libres. El resultado de la comprobación física se registra en replayF12.json y replayF12.npz.

## Pesos que se entregan por separado

Se incluyen siete ZIP numerados para F. Extraerlos **todos en un mismo directorio**. No concatenar los archivos. Las partes no repiten rutas y el lector, las instrucciones, la licencia y WEIGHTS.sha256 aparecen en la primera. El manifiesto parts12.tsv contiene nombre, longitud y SHA‑256 de cada contenedor. Usar `sha256sum --quiet -c WEIGHTS.sha256` dentro de la carpeta de extracción. Los tamaños de comparación cuentan el contenido necesario del modelo. Los contenedores incluyen además el lector y la documentación.

Con las siete partes ya extraídas no hace falta volver a descargar BF16 ni ejecutar el barrido para usar el lector. El código de investigación y sus pruebas están en el archivo principal.
