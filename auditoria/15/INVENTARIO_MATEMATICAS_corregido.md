# Inventario matemático: qué es conocido, qué es nuestro y qué falta (23-12-2026)

> **Copia corregida por la auditoría 15 (23-12-2026).** El original no se ha tocado. Los cambios están en `corrige.py`.

Clasifica las 70 fórmulas y las 11 «fronteras» del texto pegado hoy. Las filas citadas son las de `MATRIZ_INTERACCIONES.csv` abierta como hoja de cálculo (la cabecera es la fila 1).

**Cómo leerlo.** *Conocida*: está en la bibliografía o es de manual. *Propia comprobada*: trabajo del proyecto que hemos repetido; no significa que sea nueva. *Abierta*: sin demostrar. *Objetivo*: es lo que se quiere, no un resultado. *Sin fuente*: solo la cita ChatGPT.

## 1. Lo que puede tener aportación propia

| Resultado | Estado | Qué falta |
|---|---|---|
| **Cancelar dos lecturas de grupo contradictorias y repetir una**: Q = C(f+1) + f con grupos que se solapan | Propia comprobada. Sin antecedente encontrado para la parte de arriba | Revisión de un especialista |
| **Si no hay estrella completa, se ahorra al menos una consulta** (f ≥ 1, preguntas de un canal) | Propia comprobada. Sin antecedente encontrado | Igual |
| **Fórmula de ventanas** G = d(1+q) + min(d, max(0, r−2)) | **Demostrada hoy para cualquier longitud, ancho y umbral intermedio**, y también que ningún algoritmo determinista exacto lo mejora ([prueba](../../ventanas/DEMOSTRACION.md)). Era la conjetura que XXVIII y XXIX dejaron abierta. Dos búsquedas no la encuentran publicada | Que la lea un matemático de fuera. El caso de una sola ventana ya era conocido |
| **Mínimo de 27 lecturas en la familia Walsh** (256 posiciones, tres cambios, cuatro fallos) | Repetida la enumeración: 26 no se puede | Verificador independiente. Depende de un resultado externo sobre códigos |
| **78 lecturas para hasta 15 cambios** (256 posiciones, cuatro fallos, riesgo 0,000892) | Cota recalculada | Revisión externa y antecedentes |
| **Descubrir frente a certificar: estabilización en 1/(f+1)** y valores exactos (XLIV) | Doce valores repetidos con otro método. La prueba, leída sin encontrar fallo. **Ampliada:** el descenso como 1/(f+1) vale para todo problema finito; la constante exacta, no ([prueba](../../nucleo_comun/investigacion/ventanas_certificado/INFORME.md)) | Revisión de un especialista; tiene antecedentes directos del planteamiento |
| **Error arrastrado por cada camino dentro del grupo de 128** (WeightLab) | Funciona, pero no gana a EXL3 | Una ventaja medida |
| **Decisiones certificadas al generar texto sin volver a sortear** | Demostrada y medida hoy: [resultado](../../precision_certificada/RESULTADO.md) | Antecedentes a fondo y tiempo real |

## 2. Cosas que el texto da por perdidas y sí tenemos

- **Qué es G y cuándo vale.** Es el peor número de lecturas de más que hace la regla «leer de derecha a izquierda» sobre el certificado mínimo. Ventanas consecutivas de ancho w, umbral k con 1 < k < w, bits exactos (filas 306, 308, 312 y 315).
- **La «estabilización 1/(f+1)» de XLIV.** Recuperada entera hoy, con su demostración. Para cada tamaño, a partir de cierto número de fallos el sobrecoste de descubrir frente a certificar es una constante dividida por f+1. Vale para el problema de XLIV; en general hay contraejemplo. He repetido los doce valores exactos para 2, 3 y 4 posiciones. Detalle en [lo recuperado](../../interacciones_recuperadas/RESUMEN.md).
- **26 − 2√57 = 10,9003** (fila 328). Tenemos la matriz y la prueba, y hoy la he rehecho a mano:
  - 48 filas de ±1 en 16 columnas: tres bases de Walsh de 16 filas. FᵀF = 48·I. Dos filas de la misma base son ortogonales; de bases distintas, su producto es ±4.
  - Al quitar ocho filas (cuatro fallos en cada una de dos fechas), el autovalor mínimo es 48 − (16 + 4t), con t el mayor autovalor de un grafo con signos entre tres grupos de x + y + z = 8 filas.
  - El peor reparto es 3, 3, 2, y t cumple t³ − 21t − 36 = (t+3)(t² − 3t − 12) = 0. Sale t = (3+√57)/2.
  - 32 − 4t = **26 − 2√57**. Comprobado con el caso que lo alcanza y con 60.000 borrados al azar: ninguno baja de ahí. La cota tiene prueba corta: los signos no pueden superar al grafo sin signos (Perron-Frobenius), y de los repartos de 8 filas el mayor es 3, 3, 2.
  - Baja el umbral suficiente a 8,818·ε. Mejora la prueba, no el sensor; dos cambios opuestos en la misma clase siguen sin verse. El umbral óptimo está entre √24 = 4,899 y 8,818.
- **Cinco niveles por signo** (fila 333). Es el primer número de niveles que baja del umbral **con ese diseño**. No descarta cuatro niveles con otro.

## 3. Lo nuevo del texto, comprobado hoy

- **Fórmula de XXXV:** mínimo = P + Σ⌈L/B⌉. *Demostrada*, con P el número de positivos, L cada tramo de ceros y B = 16, el máximo de posiciones seguidas por prueba (confirmado después con el original). Cada positivo exige una prueba donde sea el único. Cada cero exige una prueba que dé cero, y esas caben en un solo tramo. 258 casos por fuerza bruta, 0 fallos. Es una variante de la de XXIX y una prueba de pocas líneas.
- **Sus cifras:** 19.773 lecturas son un 28,4 % más que el mínimo de 15.398. El 51,25 % es contra leer una a una; frente al mejor método por grupos ajustado es un 18,98 %.
- **V6, pasar de α > 1 a α > ½:** la identidad es exacta con coeficientes **reales**. Con complejos la norma al cuadrado puede ser el doble; el umbral α > ½ se mantiene. Es una propiedad de manual de los operadores que anticonmutan. No tenemos el archivo de esa V6.
- **Cuentas:** tamaños de grupo (168, 20.160, 9.999.360, 20.158.709.760), 181.725 = 3 × 60.575, consultas de paridad y reparto de bits. Todas bien.

## 4. Las 70 fórmulas

| Nº | Tema | Clasificación |
|---|---|---|
| 1, 3, 4 | Certificación residual y certificados | Conocidas |
| 2 | Adquisición compartida | Objetivo. Problema estudiado como evaluación estocástica de funciones booleanas |
| 5, 6 | Periodicidad y fórmula de ventanas | Propias; **demostradas** para todo ancho, con la optimalidad ([prueba](../../ventanas/DEMOSTRACION.md)) |
| 7, 8 | Cancelación y cotas diferenciales | Conocidas |
| 9 | Elegir por separación | Conocida (prueba de grupo, separación de pares) |
| 10 | Cota de información | Conocida |
| 11 | Bloques, XXXV | Demostrada; original recuperado |
| 12 | Cuatro bits por consulta, XXXVI | Cuenta directa; original recuperado |
| 13 | Reparación con log₂(n+1) | Conocida (código de Hamming) |
| 14 | Tres vías | La mayoría es conocida. El protocolo que ahorra lecturas es propio y comprobado, pero con algunos fallos cuesta más que la doble lectura |
| 15 | Hedge, XXXVII | Conocida; original recuperado |
| 16, 17, 24 | Objetivos de WeightLab | Objetivos |
| 18, 26 | Perplejidad y tamaño | Conocidas |
| 19 | Distorsión a·2^(−2r) | Conocida; exponente 2,0402 sin contrastar |
| 20 | Compensar errores | Identidad correcta y conocida. Sus porcentajes, sin contrastar |
| 21, 22 | Sensibilidad y reparto de bits | Conocidas. Ya están en un programa gratuito (llama.cpp) |
| 23 | Base de 2 bits y residuos según la consulta | Objetivo; sin fuente. La medida de hoy es un caso pequeño |
| 25 | Diccionarios condicionales | Piezas conocidas; frente a EXL3 no ganamos |
| 27–30, 32 | Paridades, restricciones, mundos posibles | Conocidas |
| 31 | Elegir representación y algoritmo | Objetivo |
| 33, 34, 50 | Arquitectura de PHI | Objetivos. No se ha encontrado ningún programa original de PHI |
| 35–41, 46–49 | Clausura, equivalencia, recurrencias, circuitos XOR | Conocidas |
| 42–44 | Rentabilidad y protección del inventor | Cuentas correctas; condiciones contables, no descubrimientos |
| 45 | Factorizar evaluaciones | Conocida (rango bajo); la búsqueda automática es objetivo |
| 51–53, 58, 59, 61 | Insuficiencia, estados, BIC, variable oculta, residuo | Conocidas |
| 54 | Descubrir por residuos | Conocida (Matching Pursuit). Ampliar solo la biblioteca es objetivo |
| 55–57 | Hénon, redes y campos | Dinámicas conocidas; cifras de PHI sin su código |
| 60 | Experimento que más discrimina | Conocida (diseño óptimo de experimentos) |
| 62, 63 | TRACE | Objetivos |
| 64, 65, 67, 70 | Formulación común de CAMBRA | Objetivos |
| 66 | Precisión residual certificada | Idea conocida; **medida hoy por primera vez aquí** |
| 68, 69 | Ahorro global y coste por acierto | Conocidas (ley de Amdahl) o métricas |

## 5. Cifras que no se deben usar solas

| Cifra | Frente a un buen rival |
|---|---|
| 92,69 % menos consultas (XXX) | **3,74 %** frente al mejor plan fijo |
| 89,03 % con redundancia | **24,94 %** frente a doble lectura |
| 50,80 % menos tokens | Cierto en 150 preguntas. En la prueba grande, un filtro sencillo (BM25) costó menos |
| 812 → 579 puertas | **0 %** con 3 bits: un buen Gauss también da 579. Con 4 y 5 bits, 2,4 y 6,3 % |
| 435 frente a 3.020 | **13 %** (435 frente a 500) |

## 6. Datos sueltos del texto de las «fronteras» (23-12)

- **LIX, «445 de 450 y cinco abstenciones»:** **sí tiene fuente**: `INICIO.md` de Interacciones_LIX, en el ZIP del traspaso. Recontado en su `extra.csv`: 445 resueltos, 5 abstenciones y 0 soportes falsos, con 78 lecturas. Las cinco son con 15 cambios y signos invertidos. Es un arreglo hecho **después** de ver los fallos y sobre los mismos casos (antes, 438), así que no confirma nada. Aparte están las 450 pruebas de LX, con 0 errores y **0 abstenciones** (fila 255). La variante de LIX que sí se abstiene aceptó 770 de 1.500 (fila 252).
- **Compute, 66,61 % de ahorro:** sigue sin aparecer. LIX sí trae su ensayo de Compute (`compute.csv`, 1.440 filas) y reconoce que no supera a Freivalds, pero no da esa cifra. El propio texto lo atribuye a evitar copias de memoria.
- **sin(4δ) y el «olvido local»:** sin archivo. Las cotas k = O(log(T/ε)) y k = O(√log(T/ε)) son consecuencia directa de sumar la cola de cada decaimiento; son de manual.

## 7. Las nueve secciones de DEMOSTRACIONES.md (OneDrive, 23-12)

Repetidas hoy con un programa aparte. **Todas las cuentas son correctas.** El propio documento dice que no acreditan novedad.

| Sección | Comprobación | Para qué sirve |
|---|---|---|
| 1. Cambio exacto de pérdida al tocar filas de la salida | 400 casos; error máximo 3·10⁻¹⁵ | **La más útil:** puntúa cambios de filas sin volver a ejecutar el modelo. Solo vale si la tabla de salida está separada de la de entrada, como en el 7B |
| 2. Cota de la interacción entre filas | Se cumple en los 400 casos | Con la cuerda del logaritmo daría una prueba de lo cerca que está un reparto del óptimo. Esa parte la he leído, no probado |
| 3. Reparar una fila puede empeorar | log cosh ½ = 0,1201145 | Aviso real para WeightLab |
| 4. Límite de 24 rescates | 24 y 60,288 % | Solo describe ese banco de pruebas |
| 5. Hacen falta 2f+1 lecturas que separen | Prueba leída, sin fallo | Resultado clásico de códigos |
| 6. Seis lecturas mínimas para cuatro posiciones | Las seis bastan; ninguna de cinco | Ejemplo pequeño, resultado clásico |
| 7. Paridad y parada prematura | Correcta | Ejemplo de manual |
| 8. Casos necesarios con cero errores | 299, 2.995 y 29.956 | De manual |
| 9. Hipótesis | — | Sin medir. La primera ya está respondida: WL28 (337 MB) cumplió los cuatro criterios frente a Q5_K (375 MB) |

## 8. Lo que no tenemos

Interacciones XXXIII (solo su tabla), XLIII y el código de LV. XXXIV–XLII y XLIV aparecieron el 23-12 en el ZIP de OneDrive. **En ese mismo ZIP están también X a XX, XXIII, XXIV, LI, LVIII y LIX**, con huellas correctas y sin auditar; faltan en esta edición algunos registros y datos grandes.
