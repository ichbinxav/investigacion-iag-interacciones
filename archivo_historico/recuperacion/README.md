# Segunda recuperación para Claude

El objetivo histórico cambia según qué información esté disponible y qué salida se quiera conservar. Empezar por III para imágenes, V para el diseño general, VII para las cadenas, IX y XI para sensores, XXXVIII y XLIV para las consultas robustas, y WeightLab 23 para la cuantización conjunta.

## Cobertura comprobada

Se calcularon las huellas SHA-256 de los 209 ficheros localizados (14.457.036.201 bytes). leidos.tsv identifica cada uno. inventario.tsv contiene 9.854 entradas de primer nivel de los ZIP, con nombre del paquete, ruta, tamaño sin comprimir y CRC32. Los archivos pesados de pesos se conservan en Biblioteca. Los enlaces privados requieren acceso del titular.

Se restauraron 2.113 contenidos del primer lote y 52 del segundo, con 8 comunes, en total 2.157 anexos distintos entre los dos ZIP. Hay duplicados respecto a otros paquetes originales. Se comparó el ZIP reconstruido de WL23 con el de Biblioteca y se ejecutaron sha256sum -c MANIFEST.sha256, la compilación indicada en reproducir.sh y verificar.py data desde la copia restaurada. Véase WL23.out. No se repitió el entrenamiento ni la búsqueda completa.

## Cómo usar los archivos

Desde la raíz del repositorio con Python 3.9 o posterior, elegir rutas nuevas.

```sh
python3 archivo_historico/restaura.py --destino /tmp/fuentes_originales
python3 archivo_historico/recuperacion/restaurar_anexos.py /tmp/evidencia_original
```

El segundo programa verifica y ensambla dos ZIP divididos para el transporte. Reconstruye las rutas de los anexos en /tmp/evidencia_original/anexos y deja WeightLab_23_Interacciones.zip intacto para su extracción aparte. Los anexos complementan las fuentes, no las sustituyen. Si se necesitan conjuntamente, copiar las carpetas correspondientes a una tercera carpeta de trabajo. Los PDF tienen ecuaciones gráficas que pueden perderse en los extractos .txt. Consultar el PDF o el Typst antes de transcribir fórmulas. Los tres archivos .bundle de Documentos conservan la historia Git de XLIV, XLV y XLVI. El último contiene los tres commits 316ce46, b52c6ed y d8a589a.

lectura647.tsv registra por archivo la huella, las líneas, los símbolos Python y extractos numerados sobre fórmulas, garantías y pruebas. Se verificaron 366 programas Python mediante análisis sintáctico, 129 Markdown, 128 textos, 16 C++ y 8 HTML mediante lectura completa por programa y cotejo de bytes. Esta operación no demuestra la corrección de todo el contenido. Las repeticiones siguientes son pruebas seleccionadas sobre datos históricos.

## Qué se recuperó y cómo comprobarlo

### I a IV. Qué es imprescindible

El paquete fundacional carece de ordinal. En III, una posición es obligatoria si al exigir el objetivo y el tamaño permitido ninguna solución la excluye. Hay que distinguir la intersección de las soluciones mínimas, su tamaño y una selección concreta.

En originales/Interacciones_III.zip ejecutar digits_cov.py y después check_certificate.py con NumPy. Para los 1.221 dígitos de ajuste, la matriz entera es Qᵢⱼ = (n Σₖ xₖᵢxₖⱼ − Σₖ xₖᵢ Σₖ xₖⱼ)². La prueba exige que 20 veces la suma en S×S alcance 19 veces la suma completa. Hay cero selecciones válidas de tamaño 40 y 99 de tamaño 41, con 32 posiciones comunes. Por no negatividad, descartar 40 descarta todos los tamaños menores. De las 99, solo 66 pasan en prueba y 55 en calibración. Es una garantía sobre una estadística de la matriz de ajuste. No equivale a reconstruir cada imagen. Ver III.out y teoria/Interacciones_III.pdf.txt.

En IV, para una suma de interacciones no negativas de peso total W, el error uniforme al truncar al orden d coincide con la fracción H_d del peso omitido. Ningún subconjunto puede perder más que el conjunto entero, que alcanza la cota. El primer d con H_d ≤ ε es mínimo dentro de esa familia de truncamientos. Ver Interacciones_IV.typ y Budgeted_Necessity.typ para el modelo de observación y los límites de identificación.

### V a VIII. Tolerancia, fallos y estructura

V contiene un criterio más general que el del punto medio. En la clase definida por cotas dirigidas D, cada canal de estado sano admite símbolos Vᵢ(x). Sea s(x,y) el número de canales de estado elegidos cuyos conjuntos de símbolos son disjuntos. Una referencia a con error ηₐ da gₐ(x,y)=D(x,a)+2ηₐ+D(a,y). El punto fijo infalible o da gₒ=D(x,o)+D(o,y), infinito si falta.

Para cada par ordenado con gₒ>2ε, incluidos pares iguales, el teorema 2 de Interacciones_V.typ exige y basta que

    s(x,y) + Σₐ 1[gₐ(x,y) ≤ 2ε] ≥ 2t+1.

Esto permite hasta t canales arbitrariamente erróneos bajo las hipótesis del documento. Elegir el diseño mínimo significa minimizar el número de canales que satisface todas las filas. El diseño se fija antes de medir. En VII se explota la estructura de cadena para evitar la enumeración, como explica la guía superior. VIII cambia a una condición sobre una fracción de contextos históricos. No transferir la garantía uniforme a ese ensayo.

### IX a XI. Sensores y parada

IX usa recuento, suma y suma de cuadrados disponibles por bloque. Para ocultar r valores del mismo lado del umbral T, sean A=Σ|xᵢ−T| y B=Σ|xᵢ−T|². Se requiere A²>(r−1)B por debajo y A²≥(r−1)B por encima o en T. El teorema 2 busca la mayor ventana admisible de distancias ordenadas. El verificador independiente confirmó 2.049.280 minutos válidos, 4.971 valores revelados, 367 positivos y 25.979 huecos. Acepta los resúmenes suministrados. No cuenta el coste de producirlos.

X compara recuentos en particiones. Con hasta H conversiones de cero a uno y orden fijo, el coste adicional de un nodo puro es cero. En uno mixto Fᵥ(h)=c+max sobre i+j=h de Fₐ(i)+Fᵦ(j), para repartos factibles. XI usa puntajes z y tolerancia r. Si q es el máximo puntaje negativo y p el mínimo positivo, el umbral compatible cumple q−r<θ≤p+r. Para la lista compatible completa, el certificado mínimo retrospectivo contiene exactamente q−2r<zᵢ<p+2r. Consultar las hipótesis y casos de frontera en Interacciones_XI.typ.

En los ZIP originales IX y XI ejecutar verificar.py en la carpeta extraída. XI.out reproduce los dos sitios y tres umbrales con 23 a 135 consultas al campo objetivo por prueba y cero falsos positivos y negativos. El ensayo usa tres campos auxiliares por fila. Estas seis verificaciones no excluyen excepciones futuras.

### XXVII a XLVI. Descubrimiento y confirmación

En XXX, para la política de la derecha, n−w=q(w+1)+r, d=max(w−k,k−1). El informe da G=d(1+q)+min(d,max(0,r−2)) para 3≤w≤10 y umbrales interiores mediante cálculo. G mide el peor exceso sobre el certificado retrospectivo de esa política. La igualdad con el mínimo entre todas las políticas no se deduce. Consultar también revision_ventanas/REVISION.md antes de ampliar el enunciado.

XXXI permite consultas ponderadas exactas. Para n≤128, con c positivos y t=min(c,n−c), el recuento y t momentos de la clase minoritaria sobre F₁₃₁ permiten recuperar sus posiciones mediante las identidades de Newton. Es una interfaz física más exigente que una lectura binaria. De XXXIII se encontró interacciones33.csv, no su programa independiente.

XXXVIII y XLIV permiten OR en intervalos de ancho máximo B. Con f respuestas falsas en total, cada posición necesita f+1 testigos en una transcripción limpia. Si cᵢ son los ya disponibles, la deuda es aᵢ=max(0,f+1−cᵢ). Cada uno se refuerza individualmente. En cada racha de ceros se calcula E(j)=max(E(j−1),aⱼ+E(j−B)) con E(j)=0 para j≤0. La cota se alcanza añadiendo E(j)−E(j−1) intervalos desde j, truncados al final. Es el mínimo adicional condicionado a ese historial y a respuestas concordantes. Una discrepancia activa recuperación.

En Interacciones_XXXVIII.zip restaurado ejecutar check.py y optimal.py. XXXVIII.out registra 155.049 ejecuciones exploradas para tamaños 1 a 7 con uno o dos fallos permitidos, y 378 comparaciones del refuerzo con cobertura exacta para tamaños 1 a 6 y un fallo. El informe XLIV separa el coste de hallar la respuesta del de certificarla. Para 128 posiciones, B=16 y f=2 comunica un exceso minimax entre 12,92 % y 37,50 %. No se repitió aquí la prueba de esas cotas.

### WeightLab. Qué puede certificarse

- WL7, Certificado7.md. 50 bloques, ocho opciones por bloque. Para el cambio de logits δ y la distribución original p, la divergencia por posición se expresa como log(Σ p exp δ) − Σ pδ. El certificado se refiere a las tablas congeladas del menú.
- WL10, Certificado.md. Cota de pérdida para una mezcla común de cinco variantes con coeficientes no negativos de suma ≤2. No excluye otras cuantizaciones.
- WL12, certificado12.md. Para diferencias de pérdida media dᵢⱼ respecto al control j y pesos comunes pᵢ de las ventanas, el cociente de perplejidad frente al mejor control es exp(maxⱼ Σᵢ pᵢdᵢⱼ). El objetivo estricto exige que todas esas sumas sean menores que log(1,02). El certificado usa las pérdidas archivadas.
- WL23. El ZIP de esta entrega permite comprobar el formato, los dos binarios, los estados y las referencias. Leer WL23/README.md y reproducir.sh. El incremento conjunto al cambiar el residuo de un grupo en Δ es 2⟨Σ r,Δ⟩+||Δ||². Se aprovechan compensaciones entre grupos. Con 1.146.512 bytes por variante, el MSE de salida pasa de 0,23323129 a 0,20524105 en la comparación compacta. El 12 % corresponde a menos error al mismo tamaño. No demuestra equivalencia de un modelo entero a cuatro bits.
- WL24R y WL27 continúan la comparación limitada a las opciones ensayadas. Los nuevos anexos incluyen mediciones de las salidas Qwen. Distinguir las métricas de la capa de salida, la perplejidad y los bytes del modelo entero.

## Límites de la recuperación

El índice de auditoría histórico identifica I sin ordinal, XXIII, XXIV, XXXIII, XLIII, LV y LXVII sin ZIP nominal. Se recuperó la tabla de XXXIII y el historial CPU de LXVII desde LXVIII. No renombrar otros prototipos para cubrir huecos. Los anexos incluyen informes, certificados y resultados seleccionados por extensión y tamaño. No se ha replicado cada conjunto de datos ni cada archivo de pesos de Biblioteca. Los exámenes reservados permanecen cerrados.
