# Interacciones LX · Informe privado

## Dictamen

La mejor evidencia de valor adicional es la recuperación por enlaces en HotpotQA frente a BM25 y la regla de parada por tamaño de salida para señales. La compresión de contexto pierde evidencia. La consulta estructurada sí conserva decisiones de umbral. El ganador para datos centralizados con índice es SQL directo. No hay prueba de ahorro neto comercial ni de superioridad general. Los ensayos propios son nuevos y no reproducen las cifras de los resúmenes externos.

## WeightLab

Se reejecutó audit20.py sobre pérdidas históricas, no la inferencia completa del cuerpo. Se recuperaron los 19 tramos BF16 de la cabeza de Qwen2.5-7B-Instruct y el tramo de normalización final. head.py comprueba sus hashes con extra.log antes de calcular. Se reutilizan 984 estados finales de WeightLab 20. Se recalculan logits de todo el vocabulario de 152.064 clases y pérdidas para nueve variantes. La capa contiene 544.997.376 de 7.615.616.512 parámetros, cerca del 7,16 %. La divergencia absoluta máxima de las pérdidas BF16 respecto al archivo previo es 0,00000181. La CPU usa AVX512 BF16. No se ejecutó en GPU. No se ha comprimido el resto ni se midió velocidad de inferencia del modelo cuantizado.

Se usan grupos de 128 con extremos min/max por grupo. near redondea al vecino. sum asciende tantos restos mayores como indica la suma redondeada de fracciones. Para joint, con s suma de fracciones y k=floor(s), entre k y k+1 ascensos el segundo mejora si s−k>1−p_{k+1}. Esto procede de comparar defecto en k con exceso en k+1, conforme al argumento de Base_redondeo.md. select elige para cada fila de salida la opción de menor error cuadrático frente a los logits originales en las primeras 216 posiciones. Se puede almacenar el resultado en la misma rejilla. No se ha empaquetado. Los bits nominales excluyen escalas y mínimos.

Perplejidad sin reescalado sobre las mismas 22 ventanas de 24 posiciones de WeightLab 20 tras eliminar solapamientos según su protocolo. Menor es mejor. BF16 da 70,225.

| Bits | Vecino | Suma | Conjunto | Selector |
|---|---:|---:|---:|---:|
|3|84,507|84,782|84,838|83,630|
|4|79,195|76,951|78,404|77,234|

En 3 bits, el intervalo bootstrap de la variación del selector frente al vecino abarca −2,63 a +0,61 %. En 4 bits gana suma. En las otras 144 posiciones históricas a 3 bits gana vecino, como documenta head.log. Evaluación exploratoria con reutilización de datos y múltiples comparaciones. No se puede comparar la cabeza aislada con la compresión integral de otros trabajos. No se ejecutaron AdaRound, DiscQuant, GPTQ ni AWQ nuevos en igualdad de condiciones.

## Evidencia para IA

Se leyeron preguntas reales de HotpotQA distractor, con documentos candidatos suministrados. La unidad de evaluación es si todos los títulos anotados permanecen, no la exactitud de la respuesta generada. Se mide con el tokenizador de FLAN-T5 local, sin generar texto ni emplear un servicio externo de inferencia. Entrarían en juego límites de contexto y costes diferentes en un modelo real.

En las primeras 300, link conserva 262 preguntas completas frente a 189 de BM25. Se congeló la regla para las siguientes 1000, incorporando como control la puntuación con títulos antes de propagar enlaces. El control title computa también bonificaciones que descarta, por lo que su tiempo no es óptimo. BM25 se calcula por pregunta entre sus propios documentos. link bonifica coincidencias de títulos en la pregunta y menciones desde los dos documentos más puntuados. Todos los selectores parciales usan como máximo la mitad del texto tokenizado, incluida la pregunta.

| Método | Tokens de entrada | Casos con evidencia completa |
|---|---:|---:|
| Todo |1.412.338|1000|
| BM25 |665.094|676|
| Con títulos |663.891|753|
| Con enlaces |663.139|912|

Entre link y BM25 hay 251 mejoras, 15 retrocesos y 734 empates. No se estimó la calidad de un LLM, ni se hizo una comparación ejecutada contra LLMLingua-2 o Adaptive-RAG. Las respuestas y los títulos anotados no intervienen en el ranking. Las preguntas pueden compartir documentos. El p de stats.log supone independencia entre preguntas. No extrapolar a corpus generales.

## Decisiones exactas

Para datos fragmentados, usar mínimos y máximos fiables para excluir fragmentos. En los restantes, sumar los recuentos conocidos. Restar los f mayores recuentos no fiables para obtener el límite inferior. Para el superior añadir los tamaños de las particiones pendientes y los f mayores déficits de las respuestas no verificadas. Cada extremo es alcanzable si un fragmento admite cualquier recuento entre cero y su capacidad. Fijar a cero o a capacidad las f respuestas de mayor impacto basta. Si se conocen más restricciones, el intervalo sigue siendo conservador. El motor responde cuando el inferior alcanza la cuota o el superior queda estrictamente por debajo. Si persiste ambigüedad, consulta una fuente fiable y descuenta una corrupción cuando hay discrepancia. Requiere instantánea común, cobertura sin solapamiento, metadatos exactos y respaldo fiable. check.py contrasta 3240 intervalos por enumeración.

Wine, Digits y Diabetes se reparten aleatoriamente en 16 fragmentos. Para cada uno de 420 umbrales se cruzan tres presupuestos y dos perturbaciones, 2520 escenarios por política. Se repiten los limpios. No son observaciones independientes. Se prueban cinco políticas, 12.600 registros. Coste entero aleatorio de 1 a 10 por consulta. Relectura fiable triple. Ausencia de errores con respaldo en todos los ensayos. La estrategia barata usa 83.694 unidades incluyendo 330 verificaciones frente a 179.232 de consultar todo lo incierto y verificar después. La política adaptativa y la de tamaño por precio igualan el coste de la barata. La fija cuesta 111.177. No son tarifas ni servidores reales.

## SQLite y dinero

sql.py crea una base en memoria con las 73.700 longitudes de pasajes del conjunto HotpotQA. Se evalúan 36 preguntas, cinco repeticiones por configuración. Dos campañas locales, la primera solapada con otras tareas. No hay latencia remota. Todas las decisiones coinciden con la comprobación completa. Segunda pasada con índice, 180 decisiones por método, tiempo agregado de ejecución y orquestación, excluye preparar datos, índices y tokenización.

| Método | Tiempo ms | Llamadas |
|---|---:|---:|
| Todas las particiones |1005,1|2880|
| Parada anticipada |358,4|1135|
| COUNT directo |83,0|180|
| LIMIT y OFFSET directos |41,9|180|

Sin índice el orden entre parada y OFFSET se invierte entre campañas. Si se exige enviar evidencia detallada, sql_min.py minimiza la cantidad de filas entre las consultadas ordenando por contribución a la prueba. Se prueban los dos extremos tras descartar filas. En 36 decisiones el texto baja de 2706 a 1351 tokens frente a los 16 agregados, con esquema y metadatos compartidos. El prefijo simple usa 1356. Solo cinco tokens adicionales evitados por esta mejora retrospectiva. Enviar el resultado directamente es aún más barato. La prueba cubre el contenido matemático y no garantiza que un LLM lo interprete bien.

Para 1000 preguntas HotpotQA, a un precio hipotético de 2 dólares por millón sin caché, el ahorro bruto de entrada contra todo el contexto es 1,498398 dólares. Cualquier sobrecoste mayor por comprobación, recuperación de los 88 casos, CPU, errores o integración elimina ese margen. Frente a BM25 solo hay 1955 tokens menos, unos 0,00391 dólares. Un contrato necesitaría valorar la mejora de evidencia. No hay facturas, ahorro neto demostrado ni compromiso de clientes. Priorizar APIs externas de pago para decisiones de cuota con respaldo, y evitar competir contra una tabla indexada local.

## Sensing, plataforma y reproducción

Ver theory.md para la garantía por señal, IP.md para antecedentes. core.py selecciona planes por coste esperado declarado con restricciones de riesgo y excluye garantías desconocidas. Ofrece intervalos y un adaptador de señales. Los otros bancos se ejecutan como experimentos independientes. Se conserva la separación entre adquisición, inferencia, certificación y optimización. No es un SDK de producción.

Descomprimir en una carpeta LX, ejecutar con Python 3.12 y las versiones de requirements.txt. Para repetir todo usar bash reproduce.sh en una copia limpia con CPU AVX512 BF16, g++, OpenMP, curl, unzip y red. Se genera una carpeta hermana wl. Se incluye el ZIP de WeightLab 20 intacto y los módulos y teoría de LIX necesarios. Las entregas históricas completas siguen aparte. Los pesos públicos y el Parquet se descargan y comprueban por hash. Para examinar resultados sin red ejecutar python stats.py y python check.py. Los registros de descarga muestran incidencias iniciales recuperadas por rangos. Tokenizador de Xenova/flan-t5-small, datos de hotpotqa/hotpot_qa y sklearn, pesos de Qwen/Qwen2.5-7B-Instruct, todos sujetos a los términos de sus proveedores. No se otorga licencia comercial de terceros. Protocolo local con hash, sin registro externo. Los ensayos adicionales de SQLite, segundo lote de preguntas y regla de parada son exploratorios. Investigación y código asistidos por IA.
