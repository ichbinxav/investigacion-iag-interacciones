# Interacciones III · Qué información es imprescindible

21 de diciembre de 2026. Nota de investigación preparada con asistencia de IA, sin revisión por pares ni atribución de prioridad. Los PDF se encuentran en `output/pdf/`. La explicación en español ocupa cuatro páginas. El borrador en inglés incluye las demostraciones y las referencias.

## Pregunta y supuestos

Fijamos el número máximo de piezas que podemos conservar, una medida del comportamiento y un umbral de éxito. Una pieza es obligatoria si aparece en todas las soluciones aceptables. El teorema presupone que existe al menos una solución. El verificador también detecta cuándo ninguna sirve.

El modelo principal suma pesos no negativos de grupos contenidos por completo en la selección. Se conocen el total de pesos de cada tamaño de grupo y las puntuaciones de todas las selecciones de ciertos tamaños. Una consulta devuelve una puntuación escalar exacta. La complejidad cuenta consultas adicionales en el peor caso sobre umbrales y pesos compatibles con el perfil. El tratamiento de un umbral fijo aparece en las secciones 1 y 5. El coste computacional posterior puede ser exponencial.

## Verificación mínima

Usar Python sin la opción de desactivar las aserciones. Los dos comandos siguientes necesitan solo la biblioteca estándar y los archivos incluidos. Ejecutarlos desde la carpeta que contiene este documento.

```bash
python3 check_certificate.py
python3 comparar.py
```

El primer programa verifica los tres certificados con aritmética entera. Vuelve a crear las listas de selecciones y el informe de verificación. Comprueba cobertura, ausencia de solapamiento, cotas de descarte, puntuaciones de los casos válidos, uniones e intersecciones. El segundo comprueba por separado las 715 maneras de completar los 32 píxeles obligatorios dentro de los 45 posibles, y calcula el resultado simultáneo en las tres muestras. La reducción a esas 715 opciones procede del primer certificado.

| Píxeles | Soluciones en 1.221 imágenes | Píxeles comunes | Ramas finales |
|---|---:|---:|---:|
| 40 | 0 | Inviable | 33 |
| 41 | 99 | 32 | 242 |
| 42 | 2.377 | 28 | 1.360 |

Las 99 selecciones de 41 píxeles conservan un mínimo del 95 % de la suma de las entradas de la matriz de covarianza elevadas al cuadrado. El bloque común conserva por sí solo el 83,7222 %. De esas 99 selecciones, 66 cumplen el criterio en 360 imágenes adicionales, 55 en 216 y 49 en las tres muestras. Estas últimas comparten 35 píxeles. Es una comprobación interna, sin inferencia sobre poblaciones nuevas, clasificación ni percepción humana.

## Replicación completa

Entorno probado con Python 3.12.16 en Linux. Una instalación con las dependencias del archivo de versiones permite regenerar las tablas. Los comandos de validación pueden tardar varios minutos. Los datos se leen del paquete local de scikit-learn. No se necesita una clave.

```bash
python3 -m pip install -r requirements.txt
python3 rank_check.py 8
python3 profiles.py 8
python3 algorithm.py
python3 design_general.py
python3 solver.py
python3 mixto.py
python3 direct_mixed.py
python3 verificar_mixto.py
python3 digits_cov.py --prepare
python3 check_certificate.py
python3 comparar.py
python3 espanol.py
python3 extra/render.py
```

Para trabajar con las matrices suministradas se puede ejecutar `python3 digits_cov.py` sin `--prepare`. El comando con esa opción comprueba la partición de índices y regenera las matrices. El PDF en inglés usa las fuentes de Typst y DejaVu Sans. El programa en español incluye DM Sans y Lora en `fuentes/` con sus licencias OFL. Los PDF pueden cambiar de metadatos al regenerarse. Para revisar el contenido original antes de regenerar archivos se puede ejecutar `sha256sum -c SHA256SUMS`.

## Guía del código

| Archivo | Función |
|---|---|
| `profiles.py` | Fórmulas para órdenes arbitrarios y capas observadas. Compara los dos rangos con matrices explícitas en 13.842 configuraciones, de las que 11.260 usan eliminaciones consecutivas y 2.582 usan tamaños de observación elegidos con semilla fija. |
| `rank_check.py` | Comprobación adicional de 588 casos de órdenes consecutivos. Estas comprobaciones se solapan con la tabla general. |
| `algorithm.py` | Diseño recursivo para órdenes consecutivos, interpolación y búsqueda acotada. Incluye 138 cotejos exhaustivos pequeños, dos ejemplos de 30 piezas y otro de 14. |
| `design_general.py` | Selección de consultas para los órdenes armónicos pertinentes mediante sumas condicionales. Incluye 252 pruebas de interpolación. |
| `solver.py` | Resuelve el caso general con capas suministradas. Hace 224 cotejos pequeños de puntuaciones y decisiones. |
| `mixto.py` | Ejemplo con grupos de 2 y 3 piezas, 20 piezas en total, 5 plazas y todas las eliminaciones simples y dobles conocidas. Las consultas y las respuestas se guardan en `resultados/caso_mixto.json`. El script `verificar_mixto.py` las coteja con los pesos originales usando solo la biblioteca estándar. |
| `digits_cov.py` | Reconstrucción del ejemplo de píxeles mediante eliminaciones de uno y dos píxeles simuladas sobre las matrices. Búsqueda certificada con cotas de pérdida. |
| `check_certificate.py`, `comparar.py` | Segundo programa para auditar el ejemplo y calcular frecuencias sin módulos de cálculo externo. |

El script `direct_mixed.py` ofrece una segunda vía para el ejemplo de 20 piezas. Las pérdidas individuales permiten conocer la suma de las masas incidentes de parejas y tríos en cada pieza. Las pérdidas de dos piezas permiten contar dos veces cada trío incidente y una vez cada pareja. Al restar ambas mediciones se separan los dos órdenes. La interpolación eleva las parejas a grado tres y sustituye 20 filas por las 20 restricciones incidentes. Así obtiene 1.120 consultas adicionales. Ambos diseños usan la misma cantidad de mediciones y pueden visitar cantidades distintas de ramas.

## Usar el solucionador general

La función `solve(n,k,totals,layers,oracle,tau,one=False)` de `solver.py` admite masas enteras exactas y un umbral en las mismas unidades. Los subconjuntos se codifican con máscaras binarias. El bit menos significativo representa la pieza 1 y el bit más significativo la pieza n. El modo `one=True` evalúa si la última pieza es obligatoria. Se puede renumerar cualquier pieza para colocarla al final. Las capas conocidas se proporcionan como diccionarios completos de puntuaciones por máscara.

```python
from solver import solve
from design_general import at

# Tres piezas con masas individuales 5, 3 y 2, y una pareja de valor 4.
w = {1: 5, 2: 3, 4: 2, 6: 4}
respuesta, polinomio = solve(3, 2, {1: 10, 2: 4}, {}, lambda S: at(w, S), 8)
assert respuesta["valid"] == 2 and respuesta["core"] == 2
```

Las selecciones que pasan son {1, 2} y {2, 3}. La pieza 2 es la única obligatoria. Con archivos de resultados de experimentos específicos los índices empiezan en uno, salvo cuando se guardan máscaras binarias, índices de filas en NumPy o el registro de pruebas internas de `algorithm.py`.

## Datos y límites

- Fuente de los dígitos en [UCI Machine Learning Repository](https://doi.org/10.24432/C50P49), E. Alpaydin y C. Kaynak (1998), Optical Recognition of Handwritten Digits, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Se utiliza la copia de prueba de 1.797 imágenes incluida en [scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html).
- La partición estratificada con semillas 21 y 22 reproduce la utilizada en Interacciones II. Las 360 imágenes ya se habían usado en experimentos previos. Los archivos suministrados son transformaciones que contienen índices y matrices de covarianzas al cuadrado sin normalizar. No se incluyen imágenes individuales.
- La cifra de 2.080 eliminaciones simuladas en los dígitos es una demostración de reconstrucción con normalización conocida. La imagen estadística completa estaba disponible. Las decisiones se toman antes de redondear las proporciones.
- El ejemplo de 434 consultas se construyó con pesos elegidos para conocer la respuesta. Los casos difíciles de 77.558.759 consultas son una cota demostrada para otra familia. Ningún programa hizo decenas de millones de mediciones para inferir la cota.
- El archivo `Antecedentes.md` documenta el cotejo bibliográfico. El borrador no se ha enviado a ninguna revista ni se ha depositado públicamente.
