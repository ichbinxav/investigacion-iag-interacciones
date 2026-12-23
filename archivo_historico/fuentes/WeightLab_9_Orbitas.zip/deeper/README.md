# Qwen2.5-7B · Prueba local en la segunda proyección de salida de MLP

La prueba recorre los bloques 0 y 1 con los parámetros BF16 públicos y opera en FP32. Usa las activaciones originales a la entrada de la proyección `model.layers.1.mlp.down_proj.weight`. Cada método reconstruye esta matriz de 3.584 × 18.944 y calcula su salida sobre las mismas activaciones. La medida es la suma de errores al cuadrado dividida por la energía de las salidas originales, agregada por conjunto. Cada ventana tiene sus sumas en los JSON. No se estiman la perplejidad, las capacidades del modelo completo ni la velocidad de inferencia del modelo cuantizado.

Se emplea una de cada dos filas de `ids.npy`, desde la primera. Las ocho primeras ventanas resultantes de 32 tokens son para calibrar (validación de WikiText), las ocho restantes de prueba para evaluar. Las ventanas originales se eligieron entre fragmentos con todos los identificadores por debajo de 20.000 para poder descargar solo parte de la tabla de entrada. Esta selección sesga el vocabulario. La prueba reutiliza una parte de las ventanas del estudio del bloque 0. No constituye una validación independiente sobre un corpus nuevo.

## Métodos

- `global7` aplica una escala por entrada, el valor RMS de sus activaciones dividido por la mediana de todos los RMS y elevado a 0,45. La escala se limita a valores entre 0,25 y 5 y se almacena en FP16. Se cuantiza toda la matriz escalada con E8 y un único flujo rANS sin retroalimentación. La escala se incluye en el campo que de otro modo contendría unos.
- `wl7` usa las mismas escalas y divide la matriz en 37 bandas contiguas de 512 entradas con cuotas iguales.
- `plain` usa las bandas contiguas y la retroalimentación E8 con amortiguación 0,12. Se prueba a 2,5 y 4 bits por peso.
- `pooled` ordena las entradas por importancia con contracción hacia la energía media, reparte tasas por banda y usa retroalimentación con amortiguación 2.

- `matched` repite `pooled` con un techo de bytes exactamente igual a los que realmente empleó `global7`. Las ponderaciones, reglas y activaciones se mantienen fijas. Esta comprobación se añadió después del resultado principal para controlar la diferencia de tamaño.

Cada variante cuenta los bytes serializados reales y su cabecera. La matriz global incluye 12 bytes de cabecera y un cuerpo E8. Las variantes por bandas incluyen también la permutación uint16, 2 bytes de cabecera de bandas, 5 bytes de marco y un cuerpo E8 por banda. El programa calcula la huella SHA-256 del flujo y lo decodifica durante la prueba. No conserva los pesos completos.

## Reproducción

Se requieren Python con NumPy y SciPy, Linux x86-64 compatible con AVX2 y FMA, g++ con OpenMP, curl y acceso a Hugging Face. Desde el directorio que contiene esta nota, manteniendo los módulos y fuentes C++ del directorio superior, ejecutar

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MALLOC_MMAP_THRESHOLD_=65536
python -B check.py
python -B run.py
python -B matched.py
python -B check.py
```

El primer control verifica los resultados existentes y compara en datos sintéticos el proceso por lotes con la implementación de referencia. Cada uno de los dos ensayos requiere aproximadamente 1,07 GB de transferencia. La ejecución reescribe los JSON en el directorio de trabajo, por lo que conviene ejecutar en una copia. Las huellas de los rangos del archivo original están en `manifest.json`. La revisión remota es la de la rama principal, que puede cambiar. Un cambio en las bibliotecas de cálculo o en el hardware puede alterar ligeramente las operaciones FP32, incluidas las últimas cifras de los resultados y las huellas derivadas.

Para la sensibilidad descriptiva, `check.py` enumera los 6.435 vectores de frecuencias posibles al seleccionar con reemplazo ocho de las ocho ventanas de prueba y pondera cada una por su multiplicidad entre las 8⁸ secuencias posibles. Informa los percentiles 2,5 y 97,5 de la reducción relativa del error con `pooled` o su control estricto `matched`. Solo varían las ventanas de prueba observadas. No se repite la calibración ni se presupone que ocho ventanas representen el lenguaje en general.
