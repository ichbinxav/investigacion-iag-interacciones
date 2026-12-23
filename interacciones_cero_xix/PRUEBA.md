# Cero XIX: cierre de las garantías y recuperación de la vía nativa

## 1. Qué se certifica

Orden top-3 de productos escalares **reales** entre filas binary32 ya reconstruidas de WeightLab y estados binary32, desempate por identificador menor. No certifica el resto de las capas ni recupera los pesos anteriores a la compresión WeightLab. No modifica los pesos. La vía nativa de III ya conservaba los enteros E8 y la corrección escalar, sin respaldo FP32; XIX recupera esa identidad, la cruza con XI y XVIII, y añade representación exacta de seis bits más excepciones, construcción por bloques, mmap, cotas de redondeo explícitas y transporte multirreferencia. No se afirma novedad mundial.

## 2. Identidad de la reconstrucción nativa

Dominio P(E8) de WeightLab 7: dimensión 512, un solo vector u binary32 finito con |u_j|≤1, centro desactivado, escalas de columnas exactamente 1, escalas de fila r binary16 finitas en [0,1], enteros q=2λ∈[-64,63] donde λ es el punto E8 recuperado; corrección k binary32 finita con |k|≤32. Se comprueba todo lo anterior al construir. El archivo comprimido ha de permanecer inmutable, mismo BLAS FP32 IEEE y operaciones que el lector de referencia.

La base del decodificador es

    b_i = q_i r_i/2
    k_i = fl(a_i − fl(b_i·u))
    W_ij = fl(b_ij + fl(k_i u_j)).

El producto q*r/2 es representable exactamente en binary32: q ocupa como máximo 7 bits y el significando binary16 de r tiene 11; tampoco desborda ni llega al rango subnormal binary32. La corrección k se calcula con el mismo producto matricial FP32 y forma de bloque que pack.unpack. Se conserva **el valor realmente calculado**, no se exige que sea una proyección exacta. La matriz externa de dimensión interna 1 equivale al producto FP32, y la suma se realiza aparte (sin FMA). Para cada fila reconstruida se usan esas dos operaciones. El contrato se corroboró sobre los 25.755.648 componentes reales con comparación de bits, no solo de tolerancia. La igualdad bit a bit para otra BLAS no se presupone sin verificar; se puede preparar una sidecar con ese entorno.

## 3. Seis bits por símbolo, reconstrucción algebraicamente exacta

Para cada q defínase c=clip(q,−32,31), d=q−c, v=c+32. Se almacenan dos planos:

    H=floor(v/4) ∈ [0,15]
    L=v mod 4 ∈ [0,3]
    q0=4H−30
    q=q0+L−2+d.

El primer plano de 4 bits aproxima; el segundo de 2 bits completa c. Solo si d≠0 se guarda la excepción (coordenada, lane, diferencia). No se pierde ningún símbolo: la fórmula es una identidad entera. La representación nativa anterior de 4+4 bits (nativo.cpp) también es exacta, pero el plano bajo ocupa el doble. En la matriz real hubo 4.081 excepciones de 25.755.648 (0,01585 %). Se conservan r, k, u y la identidad de fila.

Para z integer signed int8, se evalúan exactamente mediante VNNI

    q0·z = 4(H·z) − 30 Σz
    q·z = q0·z + L·z − 2 Σz + Σ_{t excepción} d_t z_t.

Las sumas parciales con nibbles/2 bits y productos no saturados caben en int32; |q·z|≤512·64·127<2^22, convertible exactamente a binary32. El almacenamiento transpuesto lee bloques de 16 filas. Los contadores cargan las 16, incluso si solo un lane sigue activo. El comparador exacto XI reconstruye únicamente las filas ofrecidas (semillas y no descartadas); nunca lee una matriz W expandida.

## 4. Cotas de respuesta

Sea W*=b+k u la expresión real ideal y ε=W−W*. Con e=2^-24 (unit roundoff FP32), componente a componente el error de dos operaciones cumple

    |ε_j| ≤ e |b_j| +(2e+e²)|k u_j| + margen subnormal.

Así, E=2^-22(||b||+2|k| ||u||)+2^-100, redondeado hacia arriba, es una cota sobre ||ε||. El margen subnormal supera la suma/norma de 512 errores absolutos menores que unos pocos 2^-149. Este bound no requiere estimar el error de la multiplicación matricial previa de k: k es el valor almacenado, recuperado de la misma decodificación.

Elíjase h binary32 (no necesita ser exacto), v=x−hu. Sea P_i un intervalo de b_i·u+k_i||u||²; O una cota de max|k| |u·v|, X≥||x||. En reales,

    W_i·x = h(W*_i·u) + k_i(u·v) + b_i·v + ε_i·x.

Si z entero y t≥0 representa v, con N≥||v||, e_v≥||v−tz||,
para cualquiera p=q0 o q:

    W_i·x ≤ max(hP_lo,hP_hi)+O
            + s_i t(p·z)
            + ||b_i−s_i p|| N + ||s_i p|| e_v + E_i X,

donde s_i=r_i/2. Al abrir el segundo plano y excepciones se recupera q y ||b−s q||=0. El primer y segundo techo son válidos independientemente; su mínimo también. Se descarta solo con techo estrictamente inferior a la cota inferior del tercero de los candidatos exactos verificados. Las igualdades pasan a XI. Una exclusión no vuelve a ser inválida cuando se agregan candidatos. Las semillas de referencias anteriores son IDs únicamente, se reconstruyen con el estado actual y no se ofrecen duplicadas al comparador.

Familia F: sustituir proyecciones por max/min de extremos y E por max E; para cuatro grupos g usar S_g≥max_i ||b_ig||. El mínimo de la cota global de norma, Σ_g S_g||v_g|| y tres cotas conjuntas J_λ=max_i(P_hi+λR_i) de XVIII es seguro. En J_λ se usa el propio R_i almacenado y su máximo o mínimo según signo de N−λh. No se presume independencia de grupos, ni se abren los miembros si el techo colectivo ya basta.

## 5. Garantía numérica de la implementación rápida

Binary32/binary64 IEEE RN, sin FTZ/DAZ, fast-math ni contracción. CPU AVX512-VNNI, GCC, BLAS FP32 del lector con el contrato anterior. Se comprueba |x_j|,|h|≤1024, finitud, escala y rangos de formato. Para x finito arbitrario fuera del dominio, no se usa el filtro; la referencia entera de X admite cualquier dimensión. La garantía es condicional al contrato, no una prueba formal del compilador, hardware o NumPy.

En binary64 la unidad es 2^-53, γ_512<2^-43 (productos exactos) y γ_1024<2^-42 (cuadrados y suma). Las sumas b·u y ||u||² usan productos exactos representables; |b_j|≤32, |k|≤32, suma absoluta de cada aporte ≤16384, por lo que el error total incluido multiplicar k por la norma cuadrática es <2^-25. Se expanden P_lo/hi hacia fuera después de sumar/restar 2^-25. La norma se calcula con factor 1+2^-40 y padding absoluto 2^-24, suficiente para 512 términos, restas y redondeos. El producto u_j h es exacto en binary64; v_j se calcula con error ≤2^-41 en este dominio. El producto u·v tiene error <2^-18; O añade dicha cota antes de multiplicar por max|k|. La cuantización usa el t binary32 efectivamente elegido; se calcula el error de v−tz, con el mismo padding.

La cota escalar final se implementa en float32. La suma de módulos mag incluye O, |h| max|P|, maxR N, maxError N, maxQ e_v, maxE X y 2·512·64·127·|t| maxs, más 1. Cada ruta de operaciones FP32 está por debajo de 64 redondeos; γ_64<2^-17, y se añade mag·2^-17+2^-20, con redondeo hacia arriba. El término absoluto cubre subnormales. El suelo del tercero se convierte hacia abajo. Las cotas familiares en FP64 reutilizan la holgura, así como el margen 2^-25 de J_λ. No se ha calibrado ningún margen con las etiquetas.

## 6. Transporte multi-referencia y composición

Para referencia anterior x_j y certificado U_F(x_j) de todas las filas de F, cualquier α≥0 da, con Δ=x−αx_j:

    U_F(x) ≤ α U_F(x_j) + max|k| |u·Δ|
              + Σ_g S_g ||Δ_g|| + maxE ||Δ||.

La identidad W·x=αW·x_j+W·Δ y Cauchy justifican la fórmula. El mismo resumen se almacena para familias de 64 y bloques de 16. Los U anteriores guardados como FP32 se redondean hacia arriba. El historial de 64 referencias en la vía nativa selecciona tres próximas por distancia de consulta normalizada (solo un heurístico para eficiencia, no afecta validez), α restringido a [1/2,2]. El cálculo de Δ en FP64 para el α elegido tiene error por coordenada <2^-38; las holguras de O y norma lo cubren, más 2^-40 de suma de módulos para operaciones escalares de transporte. La cota estática, todas las transportadas y las de planos se intersectan. Si se omite una familia se asigna a sus hojas la misma cota, que también las cubre. El registro de cada consulta se actualiza al terminar; no se usa el mismo objeto simultáneamente desde varios hilos. No se entrenan parámetros.

Generalización exacta (no implementada como núcleo): si x=Σ_j α_j x_j+Δ con α_j≥0, la misma demostración da Σ_j α_j U_F(x_j)+U_F(Δ). Para α negativos se necesitaría una cota inferior sobre todas las filas en x_j. No se puede sumar/ restar techos arbitrariamente sin respetar el signo. Tampoco se garantiza que encontrar la mejor combinación sea barato. Las dependencias entre residuos, filas o consultas no invalidan estas cotas.

## 7. Construcción y acceso persistente

flujo.cpp/flujo.py preparan códigos y resúmenes para cada bloque E8 directamente durante su decodificación. No guardan una matriz q global ni W completa; al finalizar se ordenan familias/semillas mediante metadatos. La variante ordenada globalmente (persistente.cpp) mantiene q int8 temporal para ordenar por proyección, pero nunca materializa W. Se genera una sidecar de planos+metadatos, ligada por manifiesto SHA-256 al checkpoint. El formato IC19P201 es local (misma ABI/little endian), no pretende ser portátil.

Al abrir una sidecar se lee la cabecera y se realiza mmap de solo lectura; se salta por fseek a los metadatos posteriores, sin bucle que lea los planos. El sistema operativo puede prefetchear páginas. Se validan forma/índices/tamaños básicos y se cargan los metadatos, se inicializan referencias vacías. La verificación criptográfica de archivo completo cuesta una pasada; load_bound verifica por defecto. verify=False solo en un artefacto inmutable previamente verificado y de confianza. Alterar/truncar un archivo mapeado durante uso rompe el contrato; el parser no es un cargador de contenido no confiable arbitrario. La preparación y creación del índice no son gratis, se cobran al producirlo. No se afirma que la primera consulta pueda evitar el coste de todas las páginas si debe abrir casi todas las familias.

## 8. Límite del mínimo absoluto y certificado óptimo condicionado

Sea f(x) la respuesta, y S las consultas cuyos valores son conocidos. S es certificado si todas las entradas compatibles con las observaciones dan la misma respuesta. Para cada entrada alternativa y con resultado distinto, defínase D(y)={i: consulta_i(y)≠consulta_i(x)}. S certifica **si y solo si** intersecta cada D(y). Por ello el problema de certificado mínimo offline es un hitting set. El solver certificado.py añade solo las restricciones necesarias: resuelve exactamente el conjunto mínimo que corta los contraejemplos conocidos, pide a un oráculo exacto verificarlo y, si falla, añade el nuevo conjunto diferenciador. Cuando el oráculo acepta, el candidato es factible y su cardinalidad mínima para el problema completo: cualquier certificado válido satisface todos los conjuntos ya encontrados. Si hay número finito de consultas y entradas distinguibles, cada contraejemplo invalida el candidato anterior; el procedimiento termina, sin enumerar de antemano todas las entradas. El coste del oráculo y la búsqueda combinatoria pueden ser exponenciales. Para dependencias arbitrarias el oráculo ha de conocerlas y verificar con exactitud. La prueba sintética usa enumeración pequeña solo como auditoría, no como algoritmo de despliegue. En línea no se conocen aún todos los valores de la entrada.

No existe un algoritmo que siempre consulte exactamente el mínimo certificado de cada entrada sin información previa: OR de n bits es contraejemplo. En la ejecución en que todas las observaciones recibidas son cero, cualquier algoritmo exacto debe seguir hasta consultar el último bit. Se puede fijar la entrada con ese último bit igual a uno y los demás cero: la traza anterior es indistinguible hasta el final, el algoritmo utiliza n consultas pero el certificado mínimo de esa entrada es una sola (ese uno). La aleatoriedad no garantiza mínimo en todas las ejecuciones, pues cada orden tiene una última posición. Para top-k arbitrario, con x=e_j, una fila no inspeccionada puede cambiar de 0 a 1 y alterar el ganador. Y XVII certificó rango afín 512 del cabezal real; no hay proyección lineal fija que preserve todas las diferencias en menos dimensiones.

Conclusión: se puede certificar exactitud, encontrar mínimos bajo restricciones/oráculos válidos y evitar información redundante. No se puede convertir por decreto todo problema arbitrario en búsqueda online con mínimo absoluto, cero coste de construcción, o velocidad universal. La prueba de imposibilidad **cierra** esa exigencia general, no demuestra que las lecturas concretas de XIX sean ya mínimas.

## 9. Interfaz final y salida del dominio acelerado

Para x binary32 finito fuera de los límites del filtro, ask_exact reconstruye una fila por vez en buffers y compara con acumulación exacta entera, sin matriz W expandida. Se compara el valor real del producto escalar, no una suma FP32 dependiente de orden. El vector cero devuelve los tres IDs mínimos sin abrir sidecar. La clave de dirección convierte cada coordenada FP32 a un entero en unidades de 2^-149 y divide el vector por su MCD positivo; clave igual implica proporcionalidad positiva exacta, que conserva orden y empates. Solo se memoriza la última respuesta. El ensayo adversarial final incluye escala extrema y estos atajos. El benchmark principal no carga este coste de clave ni mide sus aceleraciones.
