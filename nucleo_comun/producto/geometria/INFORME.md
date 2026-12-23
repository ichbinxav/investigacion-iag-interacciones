# Ventanas en cuadrículas, árboles y grafos (23-12-2026)

## Respuesta
**Se puede generalizar, pero la forma manda, y en cuadrículas hay un techo.** El problema es saber, de cada ventana de w celdas, si tiene al menos k unos. Sea m = w−k+1 (ceros que bastan para decir «no»), μ = min(k,m) y d = max(k,m)−1 = w−μ.

| Forma | Lo mínimo que hay que leer, con cualquier método exacto y cualquier dato | Consecuencia |
|---|---|---|
| Cuadrícula (ventanas de a×b, lados múltiplos) | μ/w de las celdas; se alcanza si todo es igual | Con mayoría (k = m) **nunca se ahorra el 50 %** de lecturas. Con k pequeño el techo sube a 1−k/w |
| Árbol b-ario (ventanas = caminos hacia abajo de w nodos) | (b^μ−1)/(b^w−1); se alcanza si todo es igual | Techo mucho más alto: mayoría, b = 2, w = 5 → basta el 22,6 % |
| Grafo cualquiera | La cota que dé un programa lineal, comprobable por un tercero | No hay fórmula única ni garantía de que la cota sea exacta |

- **En el peor caso, elegir bien el orden apenas sirve en cuadrículas:** el mejor exceso posible está, por celda, entre d/((a+1)(b+1)) y d/(ab), y *leerlo todo* ya cumple lo segundo. En árboles sí sirve: dejar las hojas para el final limita el exceso a los nodos internos, menos de 1/b del total.
- **Medido en imágenes:** el mejor método lee entre el 53 % y el 62 % de las celdas del examen. Leerlo todo es el 100 %. **Mi plan por colores perdió los 16 casos** frente al mejor rival (0,6 % a 9 % más lecturas).
- Son **lecturas**, no tiempo, dinero ni energía.

## Qué certificado se da
- **Suficiencia, exacta y sin riesgo:** en cada ventana se muestran k unos o m ceros leídos.
- **Minimalidad para la entrada concreta:** una lista de ventanas disjuntas, o pesos (Teorema 1), que prueba que ningún método exacto podía leer menos de cierto número. Es exacta en caminos de árbol; en cuadrículas es una cota que puede quedar por debajo del mínimo.
- **Hipótesis:** bits sin error, coste igual por celda y respuesta obligatoria para *todas* las ventanas. Si se admite error o basta con parte de las ventanas, estas cotas inferiores no valen.

Q = lecturas; C(x) = certificado mínimo de la entrada x; exceso = Q−C(x); R = menor peor exceso posible de un algoritmo determinista exacto; N = celdas.

## Teorema 1. Certificado de minimalidad en cualquier grafo — DEMOSTRADO
Cada ventana e tiene su umbral; a_e es la necesidad de su valor ganador (k_e o m_e). Sean y_e, z_v ≥ 0 tales que, para cada celda v, la suma de y_e sobre las ventanas que contienen v y cuyo ganador es x_v no pasa de 1+z_v. Entonces **C(x) ≥ Σ y_e a_e − Σ z_v**.

*Prueba.* Sea S un certificado. Cada e tiene al menos a_e celdas ganadoras en S. Luego Σ y_e a_e ≤ Σ_{v∈S} Σ_{e∋v, gana x_v} y_e ≤ |S| + Σ z_v. ∎

- Caso simple: ventanas disjuntas con y = 1, z = 0. Sin mirar x, se usa μ_e en vez de a_e.
- Quien verifica solo suma; no necesita fiarse del programa que halló los pesos.
- **Caminos verticales de un árbol: la cota óptima es exacta.** Orientando las aristas, cada ventana es un camino dirigido y la matriz es de red, por tanto totalmente unimodular (CONOCIDO); quitar las celdas del otro valor y añadir los límites 0–1 lo conserva. El programa lineal tiene solución entera y su dual vale C(x). DEDUCIDO.
- En cuadrículas no lo afirmo. Cubrir cuadrados unidad en el plano es NP-difícil (visto solo en el buscador), pero no he demostrado que lo sea *este* caso.

## Teorema 2. Suelo en cuadrículas — DEMOSTRADO
Cuadrícula n₁×n₂ con todas las ventanas a×b. Entonces C(x) ≥ μ·⌊n₁/a⌋·⌊n₂/b⌋ para todo x. Si a|n₁ y b|n₂ es μN/w, y se alcanza.

*Prueba.* Cota: ventanas disjuntas en el Teorema 1. Se alcanza: a la celda (i,j) se le da el color (i + a·j) mod ab. En una ventana, i recorre a valores seguidos y a·j avanza de a en a b veces: salen los ab colores una vez cada uno. Con todo unos y k ≤ m, k colores dan k unos por ventana. La cuadrícula se parte en N/w ventanas, así que son kN/w celdas. Si m < k, igual con todo ceros. ∎

Con k = m = (w+1)/2 el suelo es (w+1)/(2w) > 1/2. **Es una imposibilidad, no una falta de ingenio.** Con más dimensiones la prueba es la misma. El color no es nuestro: para cualquier forma que tesele un grupo abeliano hay |S| colores, todos en cada copia ([Axenovich y otros, teorema 14](https://ar5iv.arxiv.org/html/1704.00042), leído).

## Teorema 3. Plan por colores: garantía según el dato — DEMOSTRADO
Se leen los colores por turnos 1…w, saltando las celdas cuyas ventanas ya están todas decididas. Sea s_e el número de celdas perdedoras de e. **Una celda del turno c solo se lee si alguna ventana suya cumple a_e + s_e ≥ c.**

*Prueba.* Si e sigue sin decidir al empezar el turno c, no se ha saltado ninguna de sus celdas: se conocen c−1. Hay como mucho a_e−1 ganadoras y s_e perdedoras entre ellas, luego c−1 ≤ a_e−1+s_e. ∎

Si k = m y todas las ventanas tienen como mucho s celdas minoritarias, se lee como mucho (k+s)/w, y nadie puede bajar de k/w: el sobrante es s/w. Vale igual en árboles, con color = nivel mod w.

## Teorema 4. Peor exceso en cuadrículas — DEMOSTRADO
> **d·⌊(n₁+1)/(a+1)⌋·⌊(n₂+1)/(b+1)⌋ ≤ R ≤ N − μ·⌊n₁/a⌋·⌊n₂/b⌋**, con a, b ≥ 1 y 1 ≤ k ≤ w.

*Superior.* Q ≤ N y Teorema 2. Lo cumple cualquier algoritmo, incluso leerlo todo.

*Inferior.* Extiende a más dimensiones los bloques de "ventanas/DEMOSTRACION.md" (Pasos 5 y 6). Se puede suponer k ≤ m (si no, se cambian ceros por unos): d = m−1.
1. Dentro de la caja a×b se elige I: las m primeras celdas por filas. Las filas que usa son un intervalo que empieza en 1, y las columnas también.
2. Se repite I con periodo a+1 y b+1 en cada caja que cabe entera. Esas celdas son *libres*; en las demás el adversario contesta siempre 1.
3. *Una ventana cualquiera contiene un solo I completo y ninguna otra libre, o como mucho d libres.* En cada eje ve todos los restos del periodo menos uno. Si en algún eje el resto que falta lo usa I, pierde al menos una de las m celdas del patrón: quedan ≤ m−1 = d. Si en ambos ejes falta un resto no usado, los restos usados aparecen seguidos, en un mismo bloque.
4. En una celda libre se contesta 0 si toda ventana que la contiene tiene menos de d ceros conocidos; si no, 1. Ninguna ventana pasa de d ceros.
5. Si se contesta 1 en p ∈ I, una ventana tenía ya d ceros y además contiene p: al menos d+1 libres. Por 3 contiene I y sus d ceros están en I.
6. La ventana que ocupa la caja de I solo tiene k−1 celdas fijas. No puede llegar a m ceros, así que para decidirse necesita un 1 de I. Por 5, antes se han leído d ceros en I.
7. Todas las ventanas acaban en «sí» con k unos conocidos. Los unos leídos son un certificado, luego el exceso es al menos el número de ceros leídos: d por bloque. ∎

Para cuadrículas grandes las dos cotas difieren en (1+1/a)(1+1/b): 1,44 en 5×5 y 1,31 en 7×7. **El valor exacto en dos dimensiones queda abierto.** Con una dimensión la inferior da d/(w+1), el valor ya demostrado por el proyecto. También allí leerlo todo solo es peor en un factor (w+1)/w a la larga: el *peor exceso* es mala cifra de venta.

## Teorema 5. Dejar celdas para el final, en cualquier grafo — DEMOSTRADO
Sea S un conjunto de celdas con como mucho una en cada ventana. Se leen primero las de fuera de S (saltando las inútiles) y después las de S que sigan en alguna ventana sin decidir. **El exceso no pasa de N−|S|**, con los umbrales que sean.

*Prueba.* Si s ∈ S se lee por la ventana e, el resto de e está leído (nada de una ventana sin decidir se salta). Con w_e−1 celdas y sin decidir hay justo k_e−1 unos y m_e−1 ceros. El ganador de e tiene justo las celdas que necesita y s es una de ellas: s está en *todo* certificado. Solo pueden sobrar celdas de fuera de S. ∎

**Árboles:** S = hojas. En un árbol b-ario completo el exceso es como mucho (N−1)/b. En ventanas de la cuadrícula este teorema no mejora el 4.

## Teorema 6. Suelo en árboles — DEMOSTRADO
Árbol b-ario completo (b ≥ 2) con H niveles, H múltiplo de w, y ventanas = caminos descendentes de w nodos. Para todo x, C(x) ≥ N(b^μ−1)/(b^w−1), y se alcanza con entradas constantes.

*Prueba.* Se parte el árbol en subárboles disjuntos de w niveles. En cada uno, todo camino de raíz a hoja necesita al menos μ celdas. Sea f(w,μ) el mínimo de celdas para lograrlo. Si se toma la raíz, 1 + b·f(w−1,μ−1); si no, b·f(w−1,μ). Por inducción f(w,μ) = (b^μ−1)/(b−1): la primera opción da justo eso y la segunda, b veces eso; con μ = w hay que tomarlo todo y también da eso. Tamaño del subárbol: (b^w−1)/(b−1). Se alcanza leyendo los μ niveles superiores de cada subárbol: cualquier camino de w nodos ve cada nivel mod w una vez. ∎

Ejemplo, mayoría 3 de 5: b = 2 → 7/31 = 22,6 %; b = 4 → 21/341 = 6,2 %. **El rival cuenta:** leer de la raíz hacia abajo en cada tramo ya es lo natural y logra lo mismo. El ahorro es frente a leerlo todo o empezar por las hojas (28/31 = 90,3 % con b = 2), no frente a un buen ingeniero. Si las ventanas fueran bolas y no caminos, este resultado no se aplica.

## Pruebas
Criterio escrito antes: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md).

**Juegos exactos — MEDIDO.** Mejor algoritmo posible por fuerza bruta, 49 casos de hasta 13 celdas ([juego.cpp](juego.cpp), [juego.txt](juego.txt)): 0 fallos del Teorema 4; los 10 casos de árbol respetan además el Teorema 5.
- En 2×6 con ventanas 2×3 y k = 2…5, R es la cota superior: **leerlo todo es óptimo** en peor exceso.
- En 3×4 con 2×2 y k = 2, R = 6 entre cotas 2 y 8: en cuadrículas pequeñas la inferior es floja.
- Árbol ternario de 13 nodos, w = 2: R = 3 frente a 10 de leerlo todo.
- En los 49, un adversario obliga a leer todas las celdas. **Garantía de ahorro en el peor caso: ninguna** en esos tamaños; para cualquier tamaño es CONJETURA.

**Imágenes — MEDIDO.** 210×210 bits, dos fotos de scikit-learn y mapas sintéticos con 0, 2 y 10 % de ruido; ventanas 3×3, 5×5 y 7×7 ([lee.cpp](lee.cpp), [lee.txt](lee.txt), [resumen_examen.txt](resumen_examen.txt)). Examen, 16 casos:

| Método | Celdas leídas |
|---|---|
| Leer todo | 100 % |
| Regla de la derecha por filas (esquina inferior derecha primero): la mejor en los 16 | 53,2 %–62,4 % |
| Voraz, celda en más ventanas sin decidir | 53,4 %–63,8 % |
| Mi plan por colores | 54,2 %–67,0 % |
| Suelo certificado para cada imagen | 47,3 %–55,1 % |

- **Criterio de éxito (≤ 0,95 del mejor rival): no cumplido en ninguno.** El plan por colores solo aporta una cota previa y w turnos en paralelo.
- La regla de la derecha queda entre un 2 % y un 32 % por encima del suelo certificado. Ese hueco mezcla lecturas de más y suelo flojo; no sé cuánto es de cada.
- El Teorema 3 no tuvo ninguna violación en 32 casos × 2 órdenes.
- El umbral de binarizar fue la mediana de cada imagen; otras imágenes darán otras cifras.

## Ahorro defendible y dónde no lo hay
- **Sí:** 38 %–47 % menos lecturas que leerlo todo, en estas 16 pruebas, con respuesta exacta. Lo da la regla de la derecha, no mi plan.
- **No es ahorro neto.** Cada lectura actualiza hasta w contadores (25 en 5×5), y sumar por ventanas deslizantes cuesta unas pocas operaciones por celda. Con la imagen ya en memoria, espero que esto sea **más lento** (DEDUCIDO, sin cronometrar). Solo tiene sentido si leer una celda cuesta mucho más que esas cuentas: sensor remoto, consulta de pago, inferencia por zona.
- **Cámaras:** si el sensor se lee por filas, saltar celdas sueltas no ahorra; habría que saltar filas enteras.
- **Producto:** lo vendible aquí es el diagnóstico previo: «con tu forma y tu umbral, el techo es X %», más el certificado por entrada. Sirve también para decir que no antes de gastar.

## Qué existe ya
- Lecturas frente al certificado de cada entrada: [Liu y Mande](https://arxiv.org/abs/2309.15026) (leído el resumen). Usan el cociente.
- k de n con costes y probabilidades: [Nielsen y otros](https://arxiv.org/abs/2507.05877) (solo buscador).
- Sistemas «k dentro de r×s» en dos dimensiones: existen en fiabilidad, para calcular la probabilidad de fallo ([ejemplo](https://ideas.repec.org/a/wly/navres/v48y2001i7p625-637.html), solo buscador).
- Consultas mínimas en hipergrafos con incertidumbre: [Bampis y otros](https://arxiv.org/abs/2107.00572) (solo buscador); otro objetivo, hallar el mínimo de cada conjunto.
- Dualidad y matrices de red son de manual. Los Teoremas 1, 2 y 6 son aplicaciones sencillas. No he encontrado los Teoremas 4 y 5 en cinco búsquedas; **eso no prueba que sean nuevos**.

## Abierto
1. Valor exacto de R en cuadrículas: entre d/((a+1)(b+1)) y d/(ab) por celda.
2. Demostrar que siempre se puede obligar a leerlo todo.
3. Árboles: hueco grande entre la cota superior (N−1)/b y las inferiores conocidas.
4. Peor exceso de la regla de la derecha en dos dimensiones.
5. Coste real en un aparato donde leer sea caro. Falta también una revisión externa de las pruebas.
