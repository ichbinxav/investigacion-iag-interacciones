# Interacciones Cero III · entrega para Claude · 23 de diciembre de 2026

El objetivo es decidir con error adicional cero. Esta versión estudia tres situaciones distintas. Se separan las lecturas baratas, las revelaciones exactas, el tiempo de ejecución y el espacio ocupado. El motor de selección no necesita entrenamiento. La comparación de heurísticas en electricidad sí empleó resultados históricos.

## Reproducción y datos

Desde la raíz, en una copia de trabajo, ejecutar `bash interacciones_cero_iii/reproducir.sh`. La opción `--sin-pesos` permite ejecutar los experimentos que no requieren AVX-512 VNNI. Entorno del ensayo Linux x86-64, Python 3.12, NumPy 2.3.5, SciPy 1.17, Matplotlib 3.10.8, Pillow, zstandard 0.25, unzip, sha256sum y g++ con OpenMP. No desactivar las aserciones. Los programas regeneran las tablas JSON. Los tiempos dependen del equipo. No se necesitan credenciales ni red.

- Interacciones IX contiene la serie UCI de consumo doméstico y los momentos verificados en Cero II. Interacciones XI incluye estaciones.npz del Max Planck Institute for Biogeochemistry, Beutenberg y Saaleaue, series 2017–2025 procesadas en XI, CC BY 4.0. Ver LEEME.md en el ZIP para atribución, transformaciones y procedencia.
- Las muestras de Matplotlib son la matriz de elevación jacksboro_fault_dem y la fotografía grace_hopper convertida a luminancia. Las pruebas nuevas de top-k usan bloques consecutivos, no días naturales ni regiones semánticas. Se omite la cola incompleta.
- Se emplean los bloques wl7_00 a wl7_09 de Cero II. Mantener NOTICE.txt de ese paquete y LICENSE-Pythia. El ZIP de origen se conserva. Los cuatro ficheros parte_00 a parte_03 concatenados forman salida.ic03, SHA-256 044d2ba76f324538c370c874bb73a3cffaa0c798c83f51fd2931b7a872532701. Es una representación experimental modificada de la cabeza de salida de la referencia safe de WeightLab 7, derivada de EleutherAI Pythia-70M bajo Apache 2.0. No constituye un modelo independiente.

## 1. Selección de los k mayores con error cero

En topk.py la salida es el conjunto sin ordenar de índices de los k mayores. Se conocen intervalos independientes [Lᵢ,Uᵢ]. Una revelación fija una coordenada y cuesta una unidad. Las comparaciones utilizan (valor,−índice), incluidos los extremos. Para los enteros del ensayo se codifica como n·valor−índice. No hay empates entre índices distintos.

**Proposición.** Sean C el certificado retrospectivo mínimo y Q las revelaciones efectuadas. Para 0<k<n se cumple

    C ≤ Q ≤ C + min(k,n−k).

Si k supera n/2 se buscan los n−k menores invirtiendo el orden completo y se devuelve el complemento. Se descartan quienes nunca pueden entrar y se reservan quienes siempre entran. Para ello basta comparar cada máximo con el k-ésimo mayor mínimo y cada mínimo con el (k+1)-ésimo mayor máximo. Se reitera en el subproblema. La pertenencia de las posiciones retiradas es fija y, por independencia, conocerlas no elimina opciones del resto. El nuevo mínimo es el mismo y no aumenta el menor de los dos tamaños.

En el núcleo restante se consulta en orden de extremo superior descendente, omitiendo valores ya exactos. Se detiene cuando los k mínimos más altos superan a los extremos superiores del resto. Sea t el peor valor ganador real. Si se llegara a una consulta con extremo superior menor que t, todos los ganadores ya serían exactos y los perdedores restantes estarían por debajo de t. La parada habría ocurrido antes. Por tanto cada perdedor consultado podría desplazar al último ganador si se dejase oculto. Es obligatorio en cualquier certificado. Solo pueden sobrar ganadores, como máximo k en la orientación elegida. Esto demuestra la cota. El criterio no se aplica a intervalos correlacionados con restricciones adicionales ni a costes arbitrarios.

**Mínimo independiente para auditar.** Sean A los ganadores reales, B los demás. Elegir un corte t estrictamente mayor que el mejor valor de B y como máximo el peor valor de A. Para ese corte hay que abrir todos los i de A con Lᵢ<t y todos los j de B con Uⱼ≥t. Abrirlos basta para certificar la separación. Todo certificado tiene un corte así tomando el menor mínimo ganador tras las aperturas. Entre los cortes solo se necesita probar los mínimos ganadores factibles y el peor valor ganador, pues al subir el corte hasta la próxima frontera de ganador no aumenta el coste. cert calcula este mínimo después de la decisión.

**Por qué no siempre se alcanza C.** Dos valores reales independientes en [0,1] con desempate a favor del primero bastan. Si se empieza por el primero y vale 0,5, el segundo podría ganar o perder. Si el segundo resulta ser 0, la consulta del segundo sola bastaba. Si se empieza por el segundo y vale 0,5, basta que el primero resulte ser 1. Ninguna primera elección garantiza el mínimo en ambas situaciones.

**Controles.** Para cuatro posiciones se enumeraron todas las ternas ordenadas de extremo, valor y extremo en {0,1,2} y k de 1 a 3. El mínimo se volvió a calcular por subconjuntos. De 30.000 casos, 27.344 alcanzan C, 2.457 alcanzan C+1 y 199 alcanzan C+2. Ninguna decisión errónea.

## 2. Sistemas reales y coste de adquisición

Se simula que la fuente transmite previamente una lectura gruesa por posición. Si la anchura es b, se conoce el intervalo entero desde b·floor(x/b) hasta b·floor(x/b)+b−1. Se contabilizan únicamente los accesos posteriores a la lectura exacta. La lectura gruesa también cuesta recursos. No es un ahorro físico medido.

| Serie | Registros | n, k, b | Q | C | Bloques óptimos |
|---|---:|---|---:|---:|---:|
| Beutenberg | 473.328 | 144, 5, 10 | 15.420 | 15.392 | 3.262/3.287 |
| Saaleaue | 471.456 | 144, 5, 10 | 12.309 | 12.265 | 3.235/3.274 |
| Relieve | 138.496 | 256, 8, 10 | 1.042 | 1.032 | 531/541 |
| Fotografía | 307.200 | 256, 8, 16 | 27.422 | 27.419 | 1.198/1.200 |

En total 1.390.480 valores. Se recuperaron los conjuntos exactos en 8.302 de 8.302 bloques. 8.226 alcanzaron C. Hubo 85 lecturas de exceso sobre 56.108, un 0,152 %. En fotografía se localizan píxeles brillantes, no se reconstruye la imagen. Se trata de tareas nuevas para este motor sobre datos públicos, sin validación industrial externa.

## 3. Electricidad sin usar el bloque futuro

continuidad.py conserva como frontera izquierda la última lectura del bloque anterior si ya se consultó. Si sigue oculta se usa la media de los elementos que quedan tras restar las consultas. Sin historial se usa la media actual. El orden se obtiene interpolando hacia las posibles excepciones. El criterio de parada depende solo de los momentos exactos de IX. No se usa un valor interpolado como etiqueta. Se dispone del resumen del bloque cerrado, no es predicción en tiempo real antes de cerrarlo.

| W | Cero II sin futuro | III | Mínimo posterior | II y III en segunda mitad |
|---|---:|---:|---:|---:|
| 7.000 | 19.656 | 19.277 | 10.952 | 7.355 y 7.220 |
| 8.000 | 8.986 | 8.865 | 4.971 | 3.147 y 3.122 |
| 9.000 | 3.957 | 3.877 | 2.152 | 1.373 y 1.358 |

Cero discrepancias entre 2.049.280 registros válidos por umbral. La comparación es con la versión de Cero II que recibe la misma información. Cero II con acceso al resumen siguiente usaba 8.862 en 8.000 W. El coste de generar momentos queda fuera. sensores.py conserva también el ensayo exploratorio de 14 órdenes, con varios que dan resultados idénticos. Elegir el mejor en la primera mitad empeoró los dos primeros umbrales en la segunda. La regla de continuidad se exploró después de ver esos resultados. Esta serie no es una prueba ciega.

## 4. WeightLab sin copia FP32 de respaldo durante la selección

En formato.py el archivo IC03 comparte un vector de proyección u y una cabecera E8 idénticos en todos los bloques. Guarda por bloque dos longitudes, coeficientes de proyección y el resto de la carga E8. Al decodificar se representa una fila como wᵢ = sᵢqᵢ + dᵢu + eᵢ, con qᵢ entero de ocho bits, sᵢ media escala de la fila y dᵢ la corrección escalar original. El término eᵢ es el residuo del redondeo de la reconstrucción FP32. Se mide su norma al preparar el índice. La reconstrucción completa de los 25.755.648 pesos se cotejó por SHA-256 con la referencia safe decodificada, huella 33af236a0cdc8a027684b0e5153ee3f7a0e877cd986b7e6bd817ca19428a865a. No se recuperan los pesos previos a WeightLab.

Para el estado x se utiliza una aproximación entera escalada y. El centro es sᵢ qᵢ·y + dᵢ u·x. Por Cauchy-Schwarz, el error queda acotado en aritmética real por

    ||x||₂ ||eᵢ||₂ + ||x−y||₂ ||sᵢqᵢ||₂.

Los productos de códigos se acumulan mediante AVX-512 VNNI, separando y en dos o tres bytes y corrigiendo el desplazamiento con la suma de cada fila. Se calcula u·x una sola vez. Se descartan candidatos dominados y se reconstruyen únicamente filas todavía dudosas. El margen adicional de 0,0001 para redondeo fue comprobado numéricamente en los estados históricos. No es una prueba general de todas las plataformas o entradas. Se usa el índice menor para empates. El ensayo se limita a la cabeza, una consulta por estado, sin softmax ni generación de texto.

| Método | Refinamientos exactos | Mínimo en sus intervalos | Ganadores erróneos |
|---|---:|---:|---:|
| II | 148.662 | 148.662 | 0 |
| III dos bytes | 81 | 80 | 0 |
| III tres bytes | 1 | 1 | 0 |

Cada método realiza 77.266.944 puntuaciones iniciales. La variante de tres bytes paga más trabajo por puntuación inicial. El único refinamiento necesario se suma a esa primera pasada. auditar.py recalcula las cotas y el mínimo por separado. La versión de dos bytes tuvo una discrepancia antes de corregir. En la de tres bytes no cambió ningún ganador al verificar. neto.py añade un control de 128 estados sintéticos con un empate completo, fuera del cronometraje.

**Tamaño.** El archivo de salida ocupa 12.638.019 bytes frente a 12.788.838 de los bloques de WL7, un 1,18 % menos incluso sin contar el índice externo de WL7. Los arrays necesarios en régimen estable suman 27.568.640 bytes frente a la matriz FP32 desplegada de 103.022.592 bytes. Esta comparación del 73,24 % no mide el pico de RAM, la memoria del resto de la IA ni el ahorro en disco. La carga crea temporales. Algunos programas de auditoría mantienen la referencia completa para comprobar la respuesta. neto.py carga cada alternativa por separado.

**Tiempo.** En esta CPU, un hilo y 1.536 estados históricos, neto.json registra 6,465 s de referencia directa, 1,929 s de dos bytes y 1,890 s de tres bytes. Se incluye leer y preparar la cabeza, la pasada inicial y los refinamientos. Se excluyen compilación, empaquetado inicial, carga de estados común, generación de estados y comprobación posterior. Es una pasada por variante con posible efecto de caché. Los archivos compacto.json y preciso.json conservan además seis repeticiones alternando el orden sobre 64 estados con índice preparado. Medianas por estado de 0,869 y 0,957 ms respectivamente, frente a 3,897 y 4,192 ms de su control directo FP64. No se ha comparado contra GPU, producto matricial por lotes, ni todas las bibliotecas especializadas. El indicador no equivale a acelerar el modelo entero.

## 5. Qué revisar antes de reivindicar novedad

- [Erlebach, Hoffmann y de Lima, STACS 2021](https://doi.org/10.4230/LIPIcs.STACS.2021.27) revisan selección con incertidumbre, incluidas las investigaciones de Kahan de 1991. Hay que distinguir decidir el conjunto sin orden, recuperar el valor de rango k y optimizar rondas o consultas. La prioridad de la cota aditiva de esta entrega no se ha establecido.
- [FEXIPRO, SIGMOD 2017](https://www.comp.hkbu.edu.hk/~edisonchan/publication/FEXIPRO.pdf) ya usa cotas enteras para búsqueda exacta por producto interno. No reivindicar la idea general.
- [US20190065594A1, reivindicaciones 1, 3 y 4](https://patents.google.com/patent/US20190065594A1/en) describe productos parciales y descarte por cotas para similitud. Aquí se usa una proyección compartida y una aproximación sobre todas las componentes, seguida de reconstrucción selectiva. Esa diferencia descriptiva no determina alcance jurídico ni libertad de operación.
- [Oficina Europea de Patentes](https://www.epo.org/en/news-events/in-focus/digital-innovations/patentability-digital-inventions). Para sostener un posible efecto técnico, documentar específicamente el almacenamiento E8, la corrección compartida, el acceso a memoria y el tratamiento del redondeo. La búsqueda es preliminar. No hay dictamen de patentabilidad ni autorización de explotación.

## 6. Relevo

Conservar la variante compacta para comparar latencia con índice preparado y la precisa para estudiar el mínimo de refinamientos. Repetir con otra matriz que no se haya usado para diseñar IC03. Verificar los supuestos de formato, hardware, escala y redondeo antes de extrapolar. En sensores, mantener un tramo independiente nuevo y cobrar la transmisión de las estadísticas. Los exámenes reservados del repositorio no intervienen.

### Segundo recorrido desde la copia de reproducción

neto_repeticion.json conserva el segundo recorrido en directorio limpio. Se obtuvieron 6,150 s en directo, 1,640 s con dos bytes y 1,939 s con tres. La relación directo frente a tres bytes varió entre 3,17 y 3,42. Son dos ensayos locales, sin intervalo estadístico. No elegir una variante solo por una de las dos pasadas. La preparación se incluye para cada una y se ha excluido la fabricación inicial del archivo IC03, que fue inferior a 0,01 s en compacto.json.
