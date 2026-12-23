# Interacciones LXIX — investigación CPU y ampliación de Leonardo
22 diciembre de 2026. Expediente incremental, no sustituye LXVIII. No se ha conectado Leonardo ni ejecutado GPU en LXIX.

## Resultados reproducidos en CPU
Mismas 3.205 preguntas históricas de HotpotQA (1.205) y 2WikiMultiHopQA (2.000). Total de referencia: 3.713.627 tokens del prompt histórico con el tokenizador de Qwen. Esto no es el prompt chat exacto de la campaña GPU, que se contabilizará nuevamente. No son resultados de generación ni facturas.

| Política | Ahorro de entrada | Evidencia anotada completa | Faltantes |
|---|---:|---:|---:|
| B de LXVIII | 60,215% | 3.154 | 51 |
| E. Nuevo selector híbrido | 60,598% | 3.168 | 37 |
| F. Híbrido agresivo | 63,818% | 3.143 | 62 |
| G. Combinación de selectores por cinco particiones | 60,221% | 3.165 | 40 |
| H. Híbrido conservador | 59,268% | 3.176 | 29 |
| I. Híbrido aún más agresivo | 66,794% | 3.084 | 121 |
| J. Selector de todos los documentos | 62,807% | 3.103 | 102 |
| K. Rescate, elegido retrospectivamente | 60,039% | 3.174 | 31 |
| L. Rescate, selección por cinco particiones | 60,127% | 3.172 | 33 |

E combina 112 características léxicas, de posición y de relación con regresión logística de interacciones dispersas. El entrenamiento y calibración usan primeros tramos de los datasets y documentos de soporte conocidos; en prueba, la selección documental previa. J aprende sobre todos los documentos candidatos; solo pierde frente al filtro previo en este banco. K/L reutilizan las frases que detecta J. K se eligió después de la cuadrícula; L escoge cada ajuste con las otras cuatro particiones, pero las 3.205 preguntas ya forman parte del banco histórico de desarrollo. Ni siquiera L es una evaluación externa nueva. E recupera 26 preguntas que B perdía y pierde 12 que B conservaba. Diferencia neta: 14. No significa que E preserve todos los aciertos anteriores.

## Límites matemáticos exactos en esta familia finita
Se examinaron 165 políticas de frases (más contexto completo), con combinaciones, uniones, intersecciones y distintos umbrales. Si un oráculo indicara qué política conserva todas las frases de soporte anotadas para cada pregunta, el coste mínimo de esa familia sería 1.001.765 tokens: **73,0246%** de reducción. Demostración: cada pregunta tiene un conjunto finito de políticas factibles, los costes suman sin restricciones acopladas; escoger la de menor coste factible en cada pregunta alcanza la cota. Para permitir r pérdidas, ordenar los incrementos de coste mínimo por pregunta entre seleccionar cualquier política y seleccionar una que cubra la evidencia es óptimo, puesto que cada incremento logra una pregunta completa más. Este resultado depende de etiquetas de prueba; no es un algoritmo operativo ni demuestra una cota universal. El coste mínimo de cualquier política sin restricción de cobertura es 937.799 tokens (74,75%). El oráculo no modela la exactitud generativa.

Corrección ideal con una segunda llamada de contexto completo, únicamente cuando falta evidencia y facturando ambas llamadas de entrada:
- B: 58,154% de ahorro; D: 60,477%.
- F: 61,529%; I: 62,299%. F tiene 62 preguntas incompletas e I 121; la detección perfecta de esas preguntas es un supuesto.
- E: 59,165%; K: 58,803%; L: 58,798%.
El margen de I es mayor, pero puede haber regresiones sin pérdida de evidencia. Para la ejecución real medir tokens de salida, repetición, riesgo de error, caché y coste de predicción. Si la recuperación se hace antes de llamar al generador (solo un contexto ampliado), los costes ideales son menores. La regla de escalado dinámica basada en los modelos de riesgo entrenados por cinco particiones no consigue cero pérdidas en simulación: no se afirma que la tarea esté resuelta.

## Campaña adicional GPU (8 nuevas configuraciones)
Se han congelado E–L sin modificar los resultados ni archivos de LXVIII. Los scripts de preparación y el evaluador ampliado pasaron una validación de 3.205 filas y 22 métodos. La campaña extra compara las ocho políticas y una referencia completa en Qwen2.5-7B, Mistral-7B y Qwen2.5-14B: 27 trabajos de generación, 86.535 respuestas completas más los pilotos opcionales. Se añade a las 73 tareas completas previstas de LXVIII. No se han enviado trabajos a Leonardo. Requiere que el usuario tenga acceso, proyecto autorizado, cuota y entorno CUDA funcionando; no utilizar el nodo de login para inferencia.

Descomprimir este archivo en una carpeta nueva. Preparar una copia de evaluación totalmente separada, después de que los modelos de LXVIII estén disponibles:
```bash
python prepare_extra.py /ruta/Leonardo_LXVIII /ruta/LXIX_pilot --models /ruta/ix68_models --stage pilot
python prepare_extra.py /ruta/Leonardo_LXVIII /ruta/LXIX_full --models /ruta/ix68_models --stage full
cd /ruta/LXIX_pilot
export IX_ACCOUNT="CUENTA_AUTORIZADA"
export IX_PYTHON="/ruta/al/python_CUDA"
export IX_PARALLEL=8
export IX_WALL=02:00:00
export IX_MANIFEST="$PWD/campaign.tsv"
bash campaign_submit.sh
```
Revisar el piloto y las salidas. Solo después, en la carpeta LXIX_full, repetir la exportación del manifiesto con la nueva ruta y enviar la campaña completa. Evitar lanzar dos tareas sobre el mismo resultado. Límite máximo solicitado para la campaña completa adicional: 54 GPU-horas, sujeto a tiempos reales y disponibilidad. Coordinar con LXVIII para no exceder asignación o concurrencia total.

```bash
python evaluate.py score --out results/full/Qwen2.5-7B-Instruct
python /ruta/Leonardo_Extra_LXIX/final_frontier.py results/full/Qwen2.5-7B-Instruct --input 1 --output 1
```
final_frontier.py utiliza las respuestas efectivamente generadas cuando estén disponibles: cuenta pérdidas y victorias emparejadas; calcula el límite retrospectivo para elegir una sola política sin pérdida de aciertos; calcula el coste de repetir llamadas y calibra umbrales de recuperación sobre el 40% separado por hash, evaluando el 60% restante. Los umbrales emplean un score de confianza; la interpretación probabilística de calibración exige intercambiabilidad y política fija. Cero regresiones observadas no garantiza cero futuras. El coste es paramétrico (pesos input/output) o tokens totales con ambos iguales a 1. Se probaron las funciones con datos de juguete; no se ha ejecutado sobre las 3.205 respuestas 7B porque aún no están disponibles.

## Reproducción
Los datos experimentales congelados están en archivos CSV comprimidos, con todos los resultados desfavorables. Dependencias CPU: Python, numpy, pandas, pyarrow, scikit-learn, scipy y tokenizers. learn.py y all_docs.py requieren los parquet originales (ver rutas en código) y el paquete LXVIII. ensemble.py requiere el bridge.csv.gz histórico de LXVII, incluido en este paquete como copia. Los scripts fueron ejecutados en las rutas locales originales; modificar solo las rutas para reproducir en otra máquina. Los resultados de la matriz finita se pueden verificar con frontier_oracle.py sin reentrenar. prepare_extra.py verifica hashes del paquete LXVIII antes de añadir configuraciones. No se modifica la versión principal.

El objetivo comercial sigue pendiente: más del 60% de ahorro incluyendo ambas llamadas y sin perder aciertos en modelos generativos 7B o superiores, comparado con mecanismos competitivos modernos, con contabilización real de caché, latencia y costes. No se ha demostrado una ventaja propietaria ni propiedad intelectual.
