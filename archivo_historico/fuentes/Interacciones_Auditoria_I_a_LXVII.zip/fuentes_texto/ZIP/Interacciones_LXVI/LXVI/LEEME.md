# Interacciones LXVI | Auditoría y control de regresiones

La pregunta es si una opción barata puede reemplazar la respuesta de referencia sin perder aciertos concretos. Los ensayos reutilizan los mismos datos de LXV. No se ha hecho inferencia libre nueva ni se han usado APIs comerciales, GPU o el entorno ONNX bloqueado por posible telemetría.

## Regla y demostración
Fijar modelos, política y medida de confianza T≥0 antes de calibrar. Sea B el indicador de que la referencia es correcta y la opción económica incorrecta. Para cada ejemplo de calibración registrar S=T·B. Con n ejemplos y riesgo elegido α, tomar k=techo((n+1)(1−α)) y el k-ésimo menor S como umbral q. Si k>n, q es infinito. Elegir la opción barata solo cuando T>q. Para márgenes no finitos volver al resultado completo.

Una pérdida atribuible a la sustitución ocurre exactamente cuando B=1 y T>q, equivalente a S>q dado que q≥0. Si las n+1 puntuaciones son intercambiables, el rango aleatorizado del nuevo ejemplo es uniforme sobre los n+1 puestos. Con empates, la desigualdad estricta solo puede reducir la probabilidad. Por tanto P(pérdida) ≤ (n+1−k)/(n+1) ≤ α. Para n=1000 y α=0,001, k=1000 y el límite es 1/1001. La demostración supone que la referencia de respaldo es reproducible. Una nueva generación estocástica puede exigir un modelo de riesgo distinto.

Es una garantía marginal sobre calibración y ejemplo futuro. No certifica que la respuesta sea verdadera, ni que cada lote, clase o cliente cumpla la tasa. Si se elige el mejor método tras inspeccionar los resultados, se necesita calibración independiente o corrección por selección. La tasa del 0,1% no representa el porcentaje de errores totales. No equivale al intervalo de confianza para una tasa fija estimada a partir de cero fallos. El conjunto estratificado de palabras y sus permutaciones permite estudiar rangos dentro del banco. Su transferencia a tráfico real queda abierta.

El verificador agota 39348 combinaciones de valores discretos y niveles de riesgo con 2–8 puestos. Se comprobó también el corte en 998/999 ejemplos, los empates, el respaldo y 21000 filas de reanálisis de ridge correspondientes a 30 particiones solapadas de 700 entradas. Los ensayos no sustituyen la prueba de rango.

## Investigación léxica sobre Qwen cuantizado
Se reutilizaron estados finales del 7B de LXV. Los clasificadores son nuevos y específicos. Para las primeras 50 particiones se entrenaron con 300 palabras y se calibraron con 100, dejando 1600 para medir. La política de residuos sobre ridge dio 8,16% de ahorro medio en los 30 repartos con semilla 6602. Ninguno cumplió la meta doble. No comparar esta cifra como si se usara la misma partición y riesgo del siguiente ensayo.

Extensión exploratoria con 300 ejemplos de entrenamiento, 1000 de calibración y 700 de prueba, 30 particiones correlacionadas con semilla 6603. El clasificador largo usa regresión logística. Una regresión ridge estima su margen a partir de los estados sin ejemplos. Cada consulta comienza con 21 tokens y cada respaldo suma 117. Son recuentos reconstruidos sobre estados archivados. No miden el coste de acceso interno o entrenamiento, ni el consumo de un chat.

| Política, α=0,001 | Ahorro medio | Pérdidas medias /700 | Repartos >50% y cero pérdidas |
|---|---:|---:|---:|
| Clasificador directo | 49,60% | 0,90 | 4/30 |
| Regresión ridge | 51,69% | 0,60 | 11/30 |
| Acuerdo entre estimadores | 54,32% | 0,90 | 10/30 |
| Media de márgenes | 53,77% | 0,87 | 9/30 |

Ridge conserva todos los aciertos en 22/30 repartos. Media de aciertos 658,87 frente a 652,07. Máximo 4 pérdidas en un reparto. Ahorro entre 1,48% y 72,91%. Con descuento hipotético del 90% en prefijos idénticos a partir de la segunda llamada de cada modalidad, media 45,09% y 9/30 éxitos dobles, sin costes de escritura, expiración ni umbrales de proveedor. El total de 18 pérdidas en 21000 filas solapadas no demuestra un riesgo poblacional. Ninguna variante resuelve la meta de forma estable. La diferencia respecto a LXV incluye un cambio de protocolo y referencia.

## Documentos y generación
En 3205 registros archivados se estudió el riesgo de perder títulos relevantes. 30 repartos con 1000 de calibración y 2205 de prueba. Con confianza en el origen y riesgo 0,1% se ahorra 20,03% con 2,27 omisiones de media. Al 0,5% se ahorra 45,84% y al 1% 53,08%. Son ensayos sobre dos colecciones históricas. La confianza de dominio no implica corrección de la respuesta. Los repartos son dependientes y sus medias pueden superar el riesgo nominal.

En las 100 preguntas con salidas de FLAN archivadas se comparan selección y truncamiento a 512 con la opción completa. 30 repartos de 50 para calibrar y 50 para evaluar. Al 0,1% el umbral es infinito, de modo que no se comprime nada. Al 5% la selección con señal de ahorro relativo da 48,72% de ahorro de entrada, 15,2 aciertos frente a 10,77 de media y 1,07 pérdidas de media. Ninguna de las reglas alcanzó el objetivo doble en un reparto. No hay certificación de generación libre 7B ni reducción de facturas acreditada.

## Reproducción
Descomprimir el ZIP de LXV anidado junto a la carpeta LXVI, de modo que ../LXV/x63.npy sea accesible. Instalar los requisitos de LXV en un entorno aislado. Ejecutar desde LXVI con OPENBLAS_NUM_THREADS=1 y OMP_NUM_THREADS=1, python experiment.py, python extend.py, python verify.py, python qa.py y python docs.py. Los archivos .log y .csv contienen salidas de esta corrida. Los protocolos y hashes son locales sin sello temporal externo. La errata inicial de numeración en protocolo.md queda preservada para no invalidar su huella. La clase Guard se aplica a una única decisión binaria predefinida. Conservar por separado el material histórico de LXIV.

## Antecedentes y alcance
La regla usa predicción conformal y se relaciona con Conformal Risk Control (https://arxiv.org/abs/2208.02814) y Fast yet Safe (https://arxiv.org/abs/2405.20915). No se reivindica originalidad general. Falta comparar con implementaciones externas y completar evaluación independiente. Las ramas de sensores e imagen no se reejecutaron.
