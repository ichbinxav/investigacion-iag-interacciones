# Interacciones XXV | Adquisición adaptativa en sistemas de variables diferentes

**Actualización del 21 de diciembre de 2026 con Interacciones_XXI_Comparativa.zip.** Experimentos reproducibles, sujetos a validación externa. Este apartado presenta la versión general con relaciones aprendidas entre pares. El estudio posterior de la cadena espectral conserva el desarrollo matemático y las pruebas preliminares. Las cifras de los dos protocolos deben mantenerse separadas.

## Qué se ha conseguido

En las mismas 80 muestras por tres instrumentos de la comparativa, la versión con cuatro anclas y relaciones entre todos los pares empleó 2.434 lecturas para resolver 168.000 decisiones de umbral. La variante adaptive_cost_4 del archivo de partida empleó 3.861 y la de varianza integrada, 4.116. Las tres reprodujeron las decisiones sin errores en esta prueba. La diferencia es del 36,96 % frente a la variante anterior y del 40,86 % frente a varianza integrada.

La tarea es decidir para cada componente si alcanza el percentil 90 del conjunto de ajuste. Aquí «misma respuesta» significa coincidencia de esas etiquetas frente a las obtenidas leyendo todo. El sistema recibe un conjunto previo de vectores completos para aprender y calibrarse. No infiere leyes causales ni reconstruye todas las magnitudes. Se cuentan lecturas individuales nuevas durante la prueba. No se contabilizan como ahorro los costes de obtención de entrenamiento, cómputo, almacenamiento ni verificación física.

## Algoritmo y uso

La interfaz general está en XXV/general/adquisicion.py. Las entradas son matrices de ajuste y calibración independientes con las mismas columnas y unidades. El lector devuelve solo la coordenada que se le pide. Las decisiones son booleanas y los índices empiezan en cero.

```python
from adquisicion import Adquisicion
modelo = Adquisicion(ajuste, calibracion)
salida = modelo.evaluar(leer_coordenada)
print(salida["indices"], salida["decisiones"])
print(salida["k"], salida["k_estimado"], salida["primera_alarma"])
```

1. Se eligen cuatro anclas equiespaciadas en 64 y 700 variables, dos en 10 y 13. El orden inicial de columnas puede influir en esas anclas. Los pesos de regresión se ajustan solo con entrenamiento.
2. En los residuos de exclusión individual R, se estima la distancia entre i y j mediante el máximo sobre las muestras de |R_i−R_j|. Dos coordenadas con errores parecidos se pueden verificar mutuamente aunque estén lejos en el archivo. Se usa suelo de 10 elevado a −6 fuera de la diagonal. La distancia satisface la desigualdad triangular. Se probó también una variante de árbol de expansión mínima que propaga distancias por caminos.
3. Se calibran simultáneamente los límites de amplitud y de diferencias de residuos mediante la puntuación máxima normalizada de cada vector. Se toma el estadístico de orden techo(0,95(m+1)), limitado a m muestras de calibración. Con 24 o más y muestras intercambiables esto da cobertura marginal de al menos el 95 % para un nuevo vector. Con nueve se obtiene solo el 90 %. El orden adaptativo de lectura no necesita otra corrección para la misma envolvente simultánea. No hay garantía uniforme al elegir la mejor variante después de evaluar varias ni ante cambio de población.
4. Cada lectura contrae los intervalos de las demás coordenadas por desigualdades triangulares. Si se observa una contradicción se mide el resto. Si los intervalos ya determinan todas las etiquetas se para. Si quedan dudas se lee la coordenada ambigua con umbral más cercano al centro de su intervalo en proporción a su anchura.
5. Se ordenan los posibles errores iniciales por distancia relativa al umbral y se aprende k como el máximo de los márgenes de calibración. El motor dispara una alarma cuando una corrección ya forzosa está precedida por más de k aciertos forzosos. También verifica el margen al finalizar. La alarma no reemplaza los intervalos como regla de parada. Se puede fallar en una etiqueta aunque k siga siendo válido.

El modelo completo necesita memoria cuadrática en el número de variables. Las distancias se aprenden de observaciones anteriores. Una excepción que transgreda esas distancias en una coordenada nunca pedida puede pasar inadvertida. La versión de árbol ensayada también materializa la matriz de caminos.

## Comparación auditada y sensibilidad

Se conservaron los cinco pliegues 2026 y el reparto interno del archivo proporcionado, con semilla 202600 más el número de pliegue. Los datos de maíz coinciden por SHA-256. Se volvieron a ejecutar adaptive.py y stress.py y se comprobaron las 1.138 filas de selección, excepto el cuantil auxiliar, y las 960 filas de ruido. Las restantes políticas se comparan con los CSV recibidos, sin afirmar que se hayan reimplementado todas las publicaciones. El archivo pareado.csv incluye todas las variantes de maíz.

| Método en maíz | Media | Mediana | Máximo | FN | FP |
|---|---:|---:|---:|---:|---:|
| XXI empírico | 16,88 | 8 | 449 | 0 | 1 |
| QR empírico | 15,48 | 8 | 513 | 7 | 0 |
| Varianza integrada | 17,15 | 8 | 538 | 0 | 0 |
| Coste adaptativo con 4 anclas | 16,09 | 4 | 700 | 0 | 0 |
| Árbol de relaciones, 4 anclas | 11,27 | 4 | 273 | 0 | 0 |
| Todos los pares, 4 anclas | 10,14 | 4 | 263 | 0 | 0 |

El remuestreo pareado de 10.000 réplicas agrupa los tres instrumentos por muestra. Diferencia de medias frente al coste adaptativo, −5,95 lecturas, intervalo percentil exploratorio del 95 % de −13,06 a −0,55. Frente a varianza integrada, −7,01, intervalo de −11,12 a −3,89. Los modelos comparten entrenamiento y se ha seleccionado una variante tras comparar. El intervalo no demuestra superioridad externa. Frente a la anterior, el nuevo método gana en 9 muestras, empata en 45 y pierde en 26. Las muestras 19, 14 y 34 concentran 1.256 de las 1.427 lecturas netas evitadas. La mejora se concentra en la cola del coste.

| Dominio | Vectores | Variables | Lecturas medias | FN | FP | Fallos de k detectados |
|---|---:|---:|---:|---:|---:|---:|
| Maíz | 240 | 700 | 10,14 | 0 | 0 | 7 de 7 |
| Vino | 178 | 13 | 12,45 | 0 | 0 | 3 de 3 |
| Dígitos | 240 | 64 | 63,50 | 0 | 1 | 1 de 1 |
| Tabla numérica adicional | 442 | 10 | 9,67 | 1 | 0 | 0 de 0 |

En vino la selección por umbral de la comparativa ya hacía 11,80 con cero errores. En dígitos, usar solo el hecho de que los píxeles son no negativos permite resolver directamente los umbrales iguales a cero y medir el resto, 48,00 lecturas de media con cero errores. Esa condición está dada por el dominio. La tabla adicional son los atributos de load_diabetes sin usar la variable clínica objetivo. No es un experimento de diagnóstico.

La interfaz reprodujo las 1.100 filas de la variante seleccionada con un lector por índice. Las 11 alarmas corresponden a violaciones de k verificadas. Siete fueron anticipadas, las siete en maíz. El falso positivo en dígitos y el falso negativo tabular ocurrieron sin violar k. Es evidencia directa de que vigilar k por sí solo resulta insuficiente.

### Transferencia del mismo algoritmo con cuatro anclas

Se reutilizan los cortes de Coffee, Meat y Beef descritos en el estudio espectral. Se contrastan con varianza integrada, cuatro anclas y doce consultas adaptativas antes de la verificación final. En electricidad se toman 440 bloques de 120 observaciones completas consecutivas en el archivo de XV, con comienzos equiespaciados, en orden temporal. Se usan 160 para ajuste, 40 para calibración y 240 para prueba. Son los valores del indicador de tensión e intensidad, no la detección de picos de XXIV. Se cambia de dominio, manteniendo la tarea de identificar umbrales por coordenada.

| Base | Todas | Grafo | Errores | Varianza integrada | Errores |
|---|---:|---:|---:|---:|---:|
| Beef | 14.100 | 5.091 | 0 | 5.362 | 0 |
| Coffee | 8.008 | 6.391 | 1 | 7.573 | 2 |
| Meat | 26.880 | 22.400 | 0 | 17.094 | 0 |
| Electricidad | 28.800 | 28.452 | 0 | 28.690 | 0 |

## Mínimo computable una vez conocida la respuesta

En cualquier métrica, los conjuntos de testigos del apartado matemático siguiente siguen siendo válidos. En un grafo pueden dejar de ser intervalos. Para cada decisión inicialmente ambigua hay que seleccionar al menos un punto que la fuerce. Se minimiza la suma de indicadores binarios de lectura sujeto a esas restricciones. Es cobertura de conjuntos y puede ser costosa. Se mantuvieron fijas las anclas, el ajuste, los umbrales y las cotas. certificado_grafo.py resuelve el problema entero con brecha solicitada cero y verifica la cobertura de la solución.

En los 227 espectros de maíz compatibles con la envolvente, el algoritmo realizó 2.377 lecturas y el mínimo de certificación con el espectro ya conocido sumó 2.067. En vino las cifras son 2.164 y 2.133 en 174 vectores. En dígitos, 14.668 y 14.651 en 231 vectores. En la tabla adicional, 4.080 y 4.038 en 422 vectores. No se incluyen los vectores que incumplen el modelo. En particular, 13 de los 240 espectros de maíz quedaron fuera de los límites aunque sus etiquetas resultasen correctas. Este mínimo describe qué lecturas prueban una respuesta y no el menor coste de descubrirla.

## Ruido y decisiones pendientes

Se reprodujo el ruido gaussiano de la comparativa sobre maíz. Una realización por muestra y nivel, compartida entre instrumentos por identificador. Se usa la verdad sin ruido como referencia. El modo prudente considera un error de hasta 4,5 veces la desviación estándar declarada, amplía los intervalos por el error transmitido desde las anclas y retiene como pendientes las decisiones que siguen ambiguas tras medir. Una gaussiana no está acotada. En esta simulación no se excedió el margen de ruido, pero el supuesto sobre residuos sigue fallando en 13 espectros.

| Desviación | Errores grafo directo | Errores al medir todo con ruido | Lecturas prudentes | Decisiones pendientes | Errores emitidos |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 2.434 | 0 | 0 |
| 0,001 | 7 | 7 | 3.019 | 134 | 0 |
| 0,005 | 61 | 63 | 5.860 | 797 | 0 |
| 0,020 | 274 | 275 | 16.268 | 3.403 | 0 |

Las pendientes requieren una medida de mejor calidad o una decisión explícita de abstención. No equivalen a aciertos ni se han imputado sus costes. La garantía depende simultáneamente de la cota de ruido y de la validez del modelo de residuos.

## Originalidad y decisión de investigación

La adquisición activa de variables ya tiene una [revisión de métodos en IJCAI 2026](https://ijcai.org/proceedings/2026/860). La [selección de longitudes de onda de Huang y Gutierrez-Osuna](https://doi.org/10.1016/j.snb.2014.10.094) y las [políticas de adquisición basadas en ordenación](https://proceedings.mlr.press/v267/guney25a.html) son antecedentes. La comparación empírica no acredita superioridad frente a todas esas técnicas. La vía con más interés es la caracterización del margen de fallo admisible y la distancia al certificado mínimo, acompañadas de una prueba de cuándo las alarmas son insuficientes. El siguiente ensayo confirmatorio debe congelar la variante antes de recoger datos nuevos, analizar la cola del coste, registrar omisiones y abstenciones y preservar los grupos de muestras relacionadas. No hay demostración de prioridad ni de universalidad.

---
