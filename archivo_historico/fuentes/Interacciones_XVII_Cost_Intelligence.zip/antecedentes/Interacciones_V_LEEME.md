# Interacciones V · Qué podemos dejar de medir

Estudio exploratorio del 21 de diciembre de 2026. Abre **output/Interacciones_V.html** en un navegador con JavaScript o consulta **output/pdf/Interacciones_V.pdf**. No necesitan servidor. No se ha remitido el trabajo a ninguna publicación.

## Uso inmediato

- En **Seis modelos**, mueve el margen. La central incluye una consulta interactiva al modelo reducido de 36 celdas. La tabla numérica independiente está en resultados/central_reducida.csv. En las cuatro primeras columnas, un límite en blanco indica que ese intervalo se extiende hasta el extremo de la escala. Los extremos inferiores se excluyen y los superiores se incluyen. AT se mide en °C y V en cm Hg.
- En **Tu tabla**, pega columnas de entrada y una última columna de salida numérica. Las filas representan todos los casos sobre los que se pide una garantía. Usa valores de entrada discretos escritos de manera coherente. La aplicación calcula el mínimo coste entre todos los subconjuntos, con el tratamiento de fallos que elijas. Las entradas son texto y la salida se convierte en enteros de una millonésima. Dos filas con las mismas lecturas pero salidas incompatibles hacen imposible un margen demasiado pequeño.
- En **Sensores y bits**, varía los recursos de la vivienda. El caso con un fallo admite una sustitución de una temperatura o una inversión de un bit, en total. Los bits corresponden a la etiqueta de la habitación. La medición de referencia tiene su propio coste. El margen de 4,5 °C se escogió para ilustrar la teoría con estos datos, sin prerregistro.

## Verificación rápida

Con Python 3.12 y NumPy, ejecuta desde la carpeta descomprimida, antes de modificar los archivos.

```sh
sha256sum -c SHA256SUMS
python3 auditar.py
```

La primera orden es opcional y requiere la utilidad sha256sum. La segunda verifica la totalidad de las 3.344 amplitudes de los modelos frente a otro recorrido matricial, las 477 parejas de imposibilidad, los costes mínimos por cortes, los errores medios, la cota de los diseños y la imposibilidad de cinco sensores y dos bits bajo un fallo compartido. El código usa aserciones. No actives la opción de Python que las deshabilita.

## Reproducción del análisis

Las siete tablas tratadas se incluyen en datos/. Para reproducir los experimentos sin descargar datos, crea un entorno con los paquetes de requirements.txt. Las versiones indicadas son las empleadas con Python 3.12.16.

```sh
python3 -m pip install -r requirements.txt
python3 seis_campos.py
python3 separar.py
python3 separar.py --sin-ajuste
python3 habitaciones.py
python3 diseno.py
python3 contraste.py
python3 auditar.py
python3 generar.py
python3 compilar.py
```

La variante sin ajuste de los contraejemplos tarda más. Para reconstruir las tablas desde internet, ejecuta previamente `python3 datos_reales.py` y `python3 habitaciones.py --preparar`. Estos scripts cotejan las huellas SHA-256 de los ZIP de UCI con la versión analizada. El optimizador usa las funciones milp y linprog de SciPy. Con otras versiones podría variar el desempate de soluciones equivalentes y, por tanto, el error de prueba de una solución particular. Recompilar un PDF también puede cambiar sus metadatos.

## Interpretación de los archivos

- resultados/*.npz son los modelos discretizados completos y sus matrices de control. full almacena predicciones en unidades de 0,0001. reconstruction es la suma de ambos extremos de una celda reducida, con las dimensiones ocultas de tamaño uno. Se divide por 20.000 para obtener la predicción. inputs contiene intervalos numerados desde cero. train y test contienen índices de fila desde cero.
- width, missing1, corrupt1 y observed son diámetros indexados por máscaras. El bit de menor peso representa la primera entrada. Dividir por 20.000 da el error máximo minimizado. observed usa todas las respuestas reales redondeadas y las agrupa según sus entradas discretizadas. No es una evaluación prospectiva.
- resultados/fronteras.csv guarda el mejor error por cardinalidad y condición. resultados/testigos.csv da una pareja para cada selección con una variable menos que el mínimo. Los JSON individuales contienen cortes, métricas y conteos de diferencias mixtas en unidades enteras.
- resultados/cortes.json y separacion.json guardan las búsquedas con y sin ajuste. Una evaluación completa es comprobar un subconjunto contra la tabla. El optimizador puede examinar otras asignaciones internamente. Acortar una pareja usa además secciones de la tabla. 44 es el número de verificaciones completas en seis búsquedas, no el número de evaluaciones originales de los bosques.
- resultados/habitaciones.json y habitaciones_perfiles.csv estudian etiquetas fiables. Se comparan 4.140 particiones y los grupos de sensores posibles. En cada hora de consulta se usan lecturas simultáneas, sin predecir la siguiente hora. En una consulta que identifica sin incertidumbre una referencia exacta y sin averías se devuelve su propia lectura.
- resultados/conjunto.json admite el fallo compartido. Se resolvió un problema entero sobre ocho posibles referencias y 127 particiones binarias no triviales, admitiendo bits repetidos como canales separados. Para cada presupuesto de sensores se minimiza la longitud de etiqueta y después la cota. Los fallos simulados se evalúan consulta por consulta. Las lecturas de prueba originales no llevan anotaciones de avería.
- resultados/contraste.json contiene el control sintético separado de las pruebas con datos reales. Dos copias de un sistema de desigualdades dan la diferencia extrema sin usar la fórmula cerrada. Se comparan todas las parejas de patrones de error y un subconjunto de programas lineales. Los ensayos aleatorios no sustituyen la demostración.
- Interacciones_V.typ es el original editable del informe. informe.html es una plantilla, la versión para abrir se genera dentro de output/.

## Qué no se desprende de las pruebas

Asegurar una respuesta escalar concreta no conserva automáticamente otra, ni garantiza una acción cerca de un umbral. Eliminar una entrada de un cálculo tampoco equivale a intervenir sobre una causa física. No extrapoles el mínimo de una tabla a situaciones nuevas sin comprobar las hipótesis. Las cotas dirigidas de la vivienda se superaron en 346 perfiles posteriores. El teorema presupone que cualquier combinación de observaciones sanas dentro de sus conjuntos admisibles es posible y que todas las funciones permitidas por las desigualdades están en la clase. Las lecturas con errores comunes requieren especificar qué conjuntos pueden fallar juntos.

Consulta FUENTES.md para las citas de los datos, los cambios y las restricciones señaladas por sus autores.
