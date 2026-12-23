# Reproducción privada

## Comprobar el resultado
Linux x86-64 AVX2/FMA, GCC con OpenMP, Python 3.12, numpy 2.3.5, scipy 1.17.0, zstandard 0.25.0. Las operaciones de inferencia experimental descodifican bloques en RAM. Trabajar en una copia de confianza. No utilizar el lector binario con archivos no verificados.

- Con NumPy, ejecutar `python allstats.py` para regenerar los cuadros a partir de las pérdidas por ventana. Las líneas que preceden a Final scalar son las versiones anteriores a la calibración final.
- Ejecutar `bash replay.sh` para compilar los lectores, probar ambas variantes, verificar la normalización y contrastar con pérdidas guardadas. Se requieren los cinco archivos de la variante adaptativa (70_frozen.bin, groups.fix, tokens.fix, scale.fix y adaptive.fix). No se necesitan los pesos del profesor para consultar el candidato. Los bits por peso incluyen las cinco piezas. El tokenizador y el código son comunes.
- En Python, después de compilar, usar `from reader import Reader` y `Reader().next_token(ids)`, donde ids es una matriz entera de secuencias de igual longitud. La respuesta son log probabilidades en el orden original del tokenizador. El argumento adaptive=False selecciona la escala global. No es un servidor optimizado.

## Repetir la evaluación de 70M
Usar los archivos de tokens incluidos. Conservar los resultados antes de ejecutar scripts que vuelvan a generarlos. En el directorio descomprimido y tras compilar

```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python validate.py
python fresh.py
python blind.py
python pick.py
python lock.py
python locked.py
python adaptive.py
python audit.py
python allstats.py
```

Antes de pick.py deben estar stats7.npy y more.log. Si se quieren regenerar desde los pesos, ejecutar groups.py, refine.py y more.py (redirigiendo la salida del último a more.log) antes de validate.py. El script fresh.py calcula las predicciones y la referencia de 32 ventanas y blind.py las de 63. audit.py evalúa las 31 adicionales y vuelve a calcular las métricas de los tres bloques anteriores a partir de los estados. Las puntuaciones safe70.npy y g4scores.npy de hold se reutilizan de experimentos anteriores. Para recomputarlas basta con evaluar Model(70,'safe') y Model(70,'g4') sobre hold.npy por lotes de siete con model.py. La aritmética de coma flotante puede variar ligeramente con la CPU y el lote. Repetir audit.py con lotes de 128 posiciones de salida reduce el uso de memoria. Los ensayos originales usaron lotes de 128 o 256. Si se desea regenerar las ventanas hacen falta WikiText-2 raw test y validation y el tokenizador de Pythia. No se requiere esa descarga para evaluar.

## Experimentos auxiliares
La base de 70M se creó con el catálogo de WeightLab 6. menu7.py usa sus carpetas bank y menus, las entradas 70_in*.bin y 70_level3.bin. No se incluye todo el catálogo. Las decisiones m0 a m3 se registran en JSON. Se entrega directamente el candidato, con el vector compartido consolidado y las correcciones intermedias. Las dependencias externas solo son necesarias para reconstruir desde cero. Para repetir la generación completa se necesitan dichos catálogos y los pesos de partida de WeightLab 6. No sustituir el cálculo final por Frozen.eval, que omite las tablas posteriores.

Las fuentes de los modelos mayores y las tablas de pesos originales se identifican en NOTICE.txt y hashes. Los pesos 1000_mix.bin, 1000_ref.bin y los .e8 de SmolLM2 se dejan fuera del paquete por tamaño. Usar sus versiones exactas de WeightLab 6, o regenerarlas con billion.py y los scripts originales de WeightLab 6. Ejecutar big.py 1000, laws.py 1000, hybrid.py, partial.py y count.py. count.py --write genera 1000_partial.bin a partir de las dos fuentes. Ejecutar smol/experiment.py dentro de smol con los pesos en su subcarpeta s. La referencia de 1B se toma de las primeras ocho pérdidas correspondientes del archivo original. La salida de count.py se transmite al cálculo de la huella sin escribir una segunda copia de 347 MB. Se comprobó el contenido por evaluación con las mismas matrices seleccionadas, no se midió velocidad del formato mixto serializado. El ensayo externo LAMBADA usa la muestra previa de WeightLab y el modelo escalar. Las pérdidas externas se entregan sin redistribuir el texto.
