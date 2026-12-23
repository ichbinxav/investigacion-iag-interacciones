# Interacciones IV · Qué información hace falta para decidir

Estudio del 21 de diciembre de 2026. Borrador con asistencia de IA, sin revisión por pares ni pretensión de prioridad. El informe interactivo se abre localmente en un navegador y contiene el clasificador completo y las 360 imágenes de prueba. La nota de siete páginas contiene las pruebas matemáticas. Ambos archivos están en la carpeta output. Las cifras del documento corresponden a la ejecución archivada.

## Tres afirmaciones con alcances distintos

- La puntuación de disponibilidad es la fracción de recorridos cuya lista completa de píxeles está incluida en una selección. La distribución de recorridos se fija para una colección de imágenes y árboles. El orden al 95 % es 11 en las dos colecciones. Al eliminar contribuciones de orden superior, la pérdida uniforme exacta es la proporción de recorridos eliminados. La unidad son puntos de la fracción de recorridos, sin ninguna traducción automática a aciertos.
- El voto final se protege para cada imagen con un comprobante distinto. La suma de los votos seguros del ganador y los techos individuales de los rivales garantizan el resultado sin leer las posiciones restantes. Los modelos emiten un voto duro por árbol con desempate por el índice menor. La referencia es nuestra implementación explícita de ese voto, no la media de probabilidades que usa el método predict de RandomForestClassifier.
- En la red neuronal, sustituir píxeles por su media y absorber la contribución en el sesgo ahorra parámetros. El acuerdo del 99,55 % con la red original es un resultado medido en ocho modelos que comparten imágenes. No hay demostración de ese porcentaje para futuras entradas.

## Auditabilidad

Ejecutar en el directorio descomprimido con Python 3.12 y NumPy. Mantener activas las aserciones. El fichero de sumas permite revisar el paquete original antes de regenerar datos.

```bash
sha256sum -c SHA256SUMS
python3 auditar.py
python3 olor.py
```

El auditor carga rutas y modelos congelados. Recorre de nuevo todos los árboles, verifica los conjuntos de píxeles, comprueba los 2.880 registros de ocho reglas del bosque y reconstruye los 360 certificados de la variante más restrictiva leyendo solo sus píxeles registrados. Verifica los conteos de la recuperación y las bandas de incertidumbre contra las rutas reales y comprueba tres redes archivadas de la primera semilla.

## Reproducción completa

Probado en Linux con Python 3.12, g++ con C++17 y las versiones de requirements.txt. La recopilación de tiempos usa CLOCK_THREAD_CPUTIME_ID en Linux. Para conservar las mediciones de referencia, hacer la reproducción en una copia. Instalar dependencias solo si no están disponibles en el entorno.

```bash
python3 -m pip install -r requirements.txt
python3 clasificar.py
python3 bosque.py
python3 recuperar.py
python3 intervalos.py
python3 ahorro.py
python3 olor.py
python3 auditar.py
python3 generar.py
python3 compilar.py
```

La versión de Typst de referencia usa Libertinus Serif y DejaVu Sans. El HTML se alimenta de las matrices y de los modelos guardados. Las cifras narrativas y el PDF identifican el estudio original. Si cambia el experimento hay que revisar esos textos, especialmente los tiempos. Los ejecutables de C++ se compilan en carpetas temporales. Las entradas de los programas se generan localmente.

## Guía de scripts y resultados

| Programa | Qué hace |
|---|---|
| clasificar.py | Ajusta redes 64–128–128–10 con semillas 140 a 147. Compara 99 selecciones válidas del estudio anterior, 99 aleatorias, varianza, ajuste a las predicciones y variantes reentrenadas. La selección por ajuste elimina un píxel por vez, minimizando la entropía cruzada con la red original en las 216 imágenes de calibración. |
| bosque.py | Entrena 101 árboles con semilla 20261221. Guarda la estructura, los recorridos y los votos por árbol. Se comprueba cada voto frente al estimador original. |
| recuperar.py y prefijos.cpp | Un oráculo simulado entrega el número entero de rutas contenidas en una máscara. Solo el oráculo accede a las rutas completas durante la identificación. Las consultas distintas y sus respuestas quedan en los CSV terminados en queries. Los ficheros steps incluyen el contador acumulado real, con caché. Los CSV learned se verifican contra el recuento directo. |
| intervalos.py | Deduce las cotas usando la masa conocida y la suma de las incidencias de las posiciones restantes. Comprueba los extremos contra 27.180 casos enteros pequeños y calcula intervalos binomiales para recorridos individuales. Los resultados se calculan sobre la traza de la ejecución completa. Cada paso solo usa su propio estado y las incidencias iniciales. |
| ahorro.py e inferir.cpp | Miden ocho estrategias de lectura de píxeles, con caché por imagen, y guardan sus máscaras. El orden por incidencia y el de eliminación sucesiva usan exclusivamente los pesos recuperados en calibración. El método adaptativo por demanda funciona sin reconstruir esos pesos. |
| rapido.cpp | Implementa cuatro estrategias con estructuras más compactas y colas de árboles bloqueados por píxel. Las predicciones, máscaras, decisiones y recuentos se contrastan con la implementación inicial. La tabla principal utiliza la mediana de 12 rondas de CPU, con dos de calentamiento. Los tiempos de pared de la implementación inicial se conservan aparte. |
| olor.py | Comprueba descriptivamente la monotonía de las intensidades medias de mezclas, sin atribuir causalidad o significación a las diferencias. |
| generar.py y compilar.py | Montan el informe HTML y componen la nota matemática. |

## Datos

El archivo datos/digitos.npz se construye con [load_digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html), copia de las 1.797 imágenes de prueba del conjunto de E. Alpaydin y C. Kaynak de 1998, [UCI](https://doi.org/10.24432/C50P49), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Se han convertido los valores a enteros, se han calculado máscaras y se representan las imágenes en gris. La partición con semillas 21 y 22 y la tabla de 99 soluciones proceden de Interacciones III. El grupo de prueba ya se había utilizado en esta serie. No hay validación externa. Los índices de imágenes y bits son de base cero. Las posiciones enumeradas en las tablas de selección son de base uno.

El fichero datos/ma_medias.csv reproduce la extracción de siete columnas de la segunda hoja del conjunto de Ma, Tang, Xu y Thomas-Danguin (2021), [versión 2](https://doi.org/10.15454/51OVY6), procedente de [Pyrfume](https://github.com/pyrfume/pyrfume-data/tree/main/ma_2021) y del paquete Interacciones II. Véase [el artículo del conjunto de datos](https://pmc.ncbi.nlm.nih.gov/articles/PMC8144660/). Hay 222 ensayos y 198 parejas únicas, con repeticiones. Son promedios en la escala original.

## Límites de aplicación

Una consulta al oráculo sobre una selección agrega muchas rutas. No debe contarse como si fuera una sola lectura física. Si se conocen los árboles y las imágenes completas, es más eficiente contar las rutas directamente. Las muestras aleatorias de 128, 512 y 2.048 rutas son prefijos de una misma secuencia por muestra. Cada cobertura nominal se refiere al tamaño elegido de antemano y a la distribución empírica congelada. No hay cobertura simultánea declarada para todos los tamaños de muestra.

El método de recuperación es una adaptación del estudio de [funciones de cobertura](https://arxiv.org/abs/1205.1587). La parada por votos tiene antecedentes en [evaluación parcial de conjuntos de árboles](https://www.mdpi.com/2227-7390/14/13/2343). Las cotas del documento se han derivado y comprobado para este modelo. Su originalidad no está establecida. Deben distinguirse de un algoritmo universal, de una reducción energética medida y de una validación de compresión de modelos lingüísticos grandes.
