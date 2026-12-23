# Agrupar consultas que comparten lecturas

## Respuesta

**Sí se ahorran lecturas, y se puede certificar cuánto queda por ganar. Pero el ahorro viene de agrupar, algo ya conocido. Mi algoritmo casi no mejora a un buen método sencillo.**

1. **Techo.** Si cada lectura sirve como mucho a B consultas a la vez, nunca se ahorra más de 1 − 1/B de las lecturas. Con B = 2, el 50 % es el máximo absoluto. Para llegar al 50 %, como mucho (B−2)/(2(B−1)) de las lecturas pueden ser de datos que solo quiere una consulta: el 33 % con B = 4 y el 43 % con B = 8. DEMOSTRADO.
2. **Certificado de «con menos no se puede».** Dos cotas que se calculan sin resolver el problema. En el examen, el plan queda entre un 0,4 % (prefijos) y un 57 % (temas solapados) por encima de la cota. Donde el hueco es grande no se sabe si falla el plan o la cota.
3. **Algoritmo con garantía.** Emparejar lee como mucho ⌈B/2⌉ veces el óptimo y consigue al menos 1/(2⌈B/2⌉−1) del ahorro óptimo. Si las consultas son ventanas de igual longitud o prefijos, basta ordenar y cortar: como mucho 2 − 1/B veces el óptimo. DEMOSTRADO.
4. **Frente al mejor rival sencillo, el criterio previo no se cumple.** Pedía ganar un 3 % en dos familias; sale 0 % en ventanas, 1,0 % en prefijos, 2,96 % en temas y 2,91 % al azar. MEDIDO en datos sintéticos.
5. **Si caben en memoria los datos leídos, la caché suele ganar.** Con ventanas y B = 4, ordenar y usar caché lee el 14,9 % de lo que leerían las consultas sueltas; los lotes, el 30,2 %.

**Para el producto:** ordenar y cortar cuando haya ventanas o prefijos, voraz por solape en lo demás, y la cota como certificado. El emparejamiento solo compensa si cada lectura es muy lenta (8 ms o más en estas pruebas).

## 1. Problema e hipótesis

Hay n consultas. La consulta j necesita el conjunto de bloques S_j; el bloque u cuesta w_u > 0 y lo piden d_u consultas. W = Σ_j w(S_j) es el coste de hacerlas sueltas.

- **H1, necesidad.** S_j es necesario: cambiar un bloque de S_j sin leerlo podría cambiar la respuesta j (por ejemplo, una suma). Sin H1, las cotas valen para este plan de lecturas, no para el problema. Una consulta del tipo «¿hay alguno?» puede parar antes.
- **H2, capacidad.** Hay como mucho B consultas abiertas a la vez, por memoria de trabajo o por plazo.
- **H3, sin memoria de bloques.** Un bloque leído solo sirve a las consultas abiertas en ese momento.
- **H4, plan por lotes** (solo donde se cita). Las consultas se parten en lotes de tamaño ≤ B y cada lote lee su unión una vez.

Coste de un plan por lotes: Σ_G w(∪_{j∈G} S_j). Ahorro: W menos ese coste. **Unidad: lecturas ponderadas.** No son energía, tiempo ni dinero.

**Suficiencia:** exacta, sin riesgo; cada consulta recibe todo su S_j y responde lo mismo que sola. **Minimalidad:** la dan las cotas; es exacta cuando coste y cota coinciden, y si no, deja un hueco conocido.

## 2. Resultados

### T1. Cota por bloque y techo del ahorro — DEMOSTRADO
*Con H1-H3, entren y salgan las consultas como quieran, se lee al menos L₁ = Σ_u w_u ⌈d_u/B⌉. El ahorro no pasa de (1−1/B)·W.*

Por H1, cada una de las d_u consultas tiene que recibir u. Por H2 y H3, una lectura de u sirve a B como mucho. Hacen falta ⌈d_u/B⌉. Se suma en u, y ⌈d/B⌉ ≥ d/B da el techo. ∎

*Corolario.* Sea f la fracción de W que está en bloques pedidos por una sola consulta. Ahí no se ahorra nada, así que ahorro/W ≤ (1−f)(1−1/B). Llegar a 1/2 exige f ≤ (B−2)/(2(B−1)). Es condición necesaria, no suficiente. ∎

### T2. Cota por consulta — DEMOSTRADO
*Con H1-H4, sea p_j = w(S_j) y s_j la suma de los B−1 mayores solapes w(S_j∩S_k), k≠j. Todo plan cuesta al menos L₂ = Σ_j y_j, con*

y_j = máx{ p_j/B , máx_{1≤t≤B−1} [ p_j(1/t + 1/(t+1)) − (p_j+s_j)/(t(t+1)) ] }.

1. En un lote G, repartimos cada bloque a partes iguales entre las m_u consultas del lote que lo usan. La parte de j es c_j = Σ_{u∈S_j} w_u/m_u, y Σ_{j∈G} c_j es el coste de G.
2. m_u ≤ B da c_j ≥ p_j/B.
3. Para enteros m, t ≥ 1: 1/m − [1/t + 1/(t+1) − m/(t(t+1))] = (m−t)(m−t−1)/(m·t(t+1)) ≥ 0, porque es un producto de dos enteros consecutivos.
4. Σ_{u∈S_j} w_u m_u = p_j + Σ_{k∈G, k≠j} w(S_j∩S_k) ≤ p_j + s_j. Al aplicar el paso 3 y sumar en u sale c_j ≥ y_j, sea cual sea el lote. Se suma en j. ∎

Ninguna de las dos cotas domina: la segunda ganó en 129 de 375 casos pequeños. Se usa la mayor.

### T3. Emparejar — DEMOSTRADO
*Con H4 y h = ⌈B/2⌉, un emparejamiento de peso máximo con pesos w(S_i∩S_j) cumple: coste ≤ h·óptimo, y ahorro ≥ ahorro óptimo/(2h−1). Con B = 2 es óptimo.*

1. Con B = 2 el ahorro de un plan es justo el peso de su emparejamiento.
2. Tomamos un lote óptimo G y lo completamos con consultas vacías hasta 2h. Elegimos al azar un emparejamiento perfecto entre los 2h. Cada pareja sale con probabilidad 1/(2h−1).
3. Un bloque con multiplicidad m en G (1 ≤ m ≤ B) ahorra de media a(m) = m(m−1)/(2(2h−1)) lecturas.
4. *Ahorro.* El lote ahorraba m−1. Para m ≥ 2, a(m)/(m−1) = m/(2(2h−1)) ≥ 1/(2h−1).
5. *Coste.* Quedan m − a(m) lecturas frente a 1. Es una función cóncava de m con el mismo valor, h, en m = 2h−1 y m = 2h. Por tanto, en enteros nunca pasa de h.
6. La unión de los emparejamientos de los lotes óptimos es un emparejamiento de todas las consultas. El de peso máximo ahorra al menos lo mismo que la media. ∎

Ambas constantes son ajustadas para emparejar solo, con B par: B consultas iguales dan razón B/2; si cada pareja comparte un bloque propio, el ahorro es 1/(B−1) del óptimo (comprobado: 2 de 6 con B = 4 y 3 de 15 con B = 6).

Después se unen lotes que quepan y compartan algo. Eso nunca sube el coste, así que la garantía se conserva. En los casos pequeños la peor razón baja de 2,00 a 1,29 (B = 4). Que la unión mejore la garantía en general es una CONJETURA.

### T4. Ventanas y prefijos: ordenar y cortar — DEMOSTRADO
*Con H4, si hay un orden en el que las consultas que piden cada bloque son consecutivas, el mejor corte en tramos de ≤ B cuesta como mucho Σ_u w_u(1 + (d_u−1)/B) ≤ (2−1/B)·L₁.*

1. Cortamos cada B posiciones, con desfase al azar entre los B posibles. Cada frontera entre vecinas se corta con probabilidad 1/B.
2. Las d_u consultas de u tienen d_u−1 fronteras internas, así que caen de media en 1 + (d_u−1)/B tramos.
3. Algún desfase no supera la media, y la programación dinámica (n·B pasos) es al menos igual de buena.
4. Si d = kB + r con 1 ≤ r ≤ B, la razón con ⌈d/B⌉ = k+1 es 1 + (r−1)/(B(k+1)) ≤ 2 − 1/B. ∎

Cumplen la condición las ventanas de igual longitud ordenadas por inicio (las que contienen el punto x son las que empiezan en [x−L+1, x]) y los prefijos en orden de árbol. Ventanas de longitudes distintas, en general, no. La garantía nunca pasa de 2, por grande que sea B; la de T3 crece con B.

### T5. Dónde no se puede llegar — DEMOSTRADO, salvo lo citado
- **B = 3 es NP-difícil.** Con consultas = aristas de un grafo y bloques = vértices, es el reparto de aristas SONET, NP-difícil para todo k ≥ 3 (CONOCIDO [1]). Prueba directa para B = 3 al revés: consultas = vértices, bloques = aristas incidentes. Un trío ahorra una lectura por arista interna, tres como mucho. El ahorro llega a n si y solo si el grafo se parte en triángulos.
- **También con prefijos, si B es parte de la entrada.** Reducción desde 3-partición, con 3m números a_i que suman mB y B/4 < a_i < B/2, escritos en unario. Una raíz común y una rama por número, con a_i consultas iguales. L₁ = m + 3m se alcanza si y solo si hay m lotes y ninguna rama se parte, es decir, si existe la 3-partición. ∎
- **L₁ no siempre se alcanza.** Ramas de 3, 3 y 2 consultas con B = 4: L₁ = 5, óptimo 6.
- **Los lotes cerrados no son lo mínimo.** Con B = 2, una consulta pide {1..n} y otras n piden un bloque cada una. En lotes: 2n−1 lecturas. Dejando la larga abierta mientras entran y salen las cortas: n. La razón tiende a 2, el máximo posible con B = 2, porque todo plan por lotes cuesta ≤ W ≤ B·L₁. Así, **L₂ no vale si las consultas entran y salen; L₁ sí**.
- **Con caché de bloques fallan L₁ y L₂** (se rompe H3). Solo queda el mínimo de leer cada bloque distinto una vez.

## 3. Pruebas

Criterio escrito antes en [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md). Código en [lotes.py](lotes.py) y [prueba.py](prueba.py), con huella tomada antes del examen y comprobada después. Entre desarrollo y examen solo añadí una caché más como rival y silencié avisos numéricos falsos (cotejado con enteros: error 0).

**Teoremas.** 375 casos con n = 8 y óptimo exacto: cero violaciones de T1-T4. Cortar no fue óptimo en 9 de 150 casos contiguos, como permite T4.

**Examen.** n = 120, 10 semillas nuevas por caso, cuatro familias sintéticas. Fracción leída respecto a consultas sueltas (menos es mejor):

| Familia, B | Mi plan | Voraz | Ordenar y cortar | Por llegada | Orden + caché | Cota | Plan / mejor rival |
|---|---|---|---|---|---|---|---|
| Ventanas, 4 | 0,302 | 0,331 | 0,302 | 0,857 | **0,149** | 0,279 | 1,000 |
| Ventanas, 8 | 0,187 | 0,212 | 0,187 | 0,705 | **0,084** | 0,162 | 1,000 |
| Prefijos, 4 | 0,528 | 0,614 | 0,535 | 0,883 | **0,421** | 0,525 | 0,987 |
| Prefijos, 8 | 0,464 | 0,550 | 0,467 | 0,789 | **0,421** | 0,462 | 0,993 |
| Temas, 4 | **0,533** | 0,545 | 0,689 | 0,877 | 0,607 | 0,410 | 0,978 |
| Temas, 8 | **0,376** | 0,391 | 0,565 | 0,741 | 0,544 | 0,239 | 0,962 |
| Al azar, 4 | **0,820** | 0,848 | 0,897 | 0,920 | 0,830 | 0,724 | 0,967 |
| Al azar, 8 | 0,727 | 0,746 | 0,810 | 0,830 | **0,697** | 0,480 | 0,975 |

- *Mejor rival* es el mejor, caso a caso, entre voraz y ordenar y cortar. La cota y la columna de caché no son comparables: la caché rompe H3.
- La caché tiene la memoria del lote medio de mi plan. Usarla con el orden de mi plan da además 0,487 y 0,340 en temas, y 0,751 y 0,614 al azar: **con esa memoria disponible, la caché gana a los lotes en las ocho filas**.
- Mi plan incluye la rama de ordenar y cortar; por eso nunca pierde contra ella, y en ventanas empata. Contra el mejor rival no perdió en ningún caso del examen; en desarrollo perdió uno (razón 1,009).
- El ahorro frente a «por llegada» es grande en ventanas (0,857 a 0,302), pero lo consigue igual ordenar y cortar.

**Lo que cuesta planificar.** Mi plan tarda 280-860 ms en Python para 120 consultas; voraz, 50-81 ms; ordenar y cortar, 6-21 ms. Frente al mejor rival, el tiempo extra solo se recupera si cada lectura tarda más de 8-24 ms en temas y al azar, o 80-167 ms en prefijos; en ventanas nunca. Son tiempos de un solo equipo ocupado e incluyen la cota.

## 4. Qué ya existía

Lo hallado en una búsqueda corta; no haber encontrado algo no lo hace nuevo.

- **El problema.** Con dos bloques por consulta es el reparto de aristas SONET: NP-difícil para k ≥ 3, con aproximación O(log k) y razones 4/3, 4/3 y 3/2 para k = 3, 4 y 5 [1]. **En ese caso, esas razones son mejores que mi ⌈B/2⌉** (2, 2 y 3). Leí el resumen, no el artículo.
- **Lotes de tamaño fijo.** Enumerar todos los lotes posibles y aplicar el voraz clásico de cobertura da razón H_B = 1 + 1/2 + … + 1/B (CONOCIDO, Chvátal 1979, de memoria). Es mejor que ⌈B/2⌉ con B = 3 y desde B = 5; con B = 4, 2 gana a 2,083. El coste de enumerar crece como n^B.
- **Memoria compartida entre máquinas virtuales** [2]: problema cercano, con capacidad en memoria, y razón 3 si los datos forman un árbol.
- **Prefijos en modelos de lenguaje** [3]: recorrer el árbol en profundidad es óptimo si la caché guarda la petición más larga (Teorema 3.1, leído). Con esa caché el problema de prefijos ya está resuelto; T4 solo aporta donde no la hay.
- **Lecturas compartidas en bases de datos** [4, 5]: práctica conocida, incluido que las consultas entren y salgan. Visto solo en el buscador.
- No encontré T2, T3 en esta forma ni T4 enunciados igual. Las técnicas (reparto de coste, emparejamiento medio, desfase al azar) son estándar: **conviene suponer que no son nuevas** hasta una revisión a fondo.

[1] [SONET, 2025](https://ideas.repec.org/a/spr/jcomop/v49y2025i4d10.1007_s10878-025-01308-0.html) y [artículo original](https://s2.smu.edu/~olinick/webarchive/sepp/sepp.html) · [2] [Máquinas virtuales](https://research.google/pubs/sharing-aware-algorithms-for-virtual-machine-colocation/) · [3] [SGLang](https://arxiv.org/pdf/2312.07104) · [4] [Cooperative Scans](https://ir.cwi.nl/pub/12225) · [5] [LifeRaft](https://www.arxiv.org/pdf/0909.1760)

## 5. Ahorro defendible

- **De qué:** lecturas. Nada de energía, dinero ni tiempo total.
- **Frente a atender por orden de llegada, mismo B:** del 11 % al 73 % menos en datos sintéticos (MEDIDO). El mérito es de agrupar por parecido.
- **Frente al mejor método sencillo:** 0-3,8 % menos, y se pierde al contar el tiempo de planificar si las lecturas son rápidas.
- **Coste no medido:** esperar a que se junten consultas añade retraso. Aquí todas estaban presentes desde el principio.

## 6. Abierto

1. Razón garantizada de emparejar y luego unir. En casos pequeños no pasó de 1,29.
2. Una cota mejor para temas solapados, donde el hueco llega al 57 %.
3. Garantías cuando las consultas entran y salen, o llegan con plazos.
4. Prueba con registros reales de consultas; no había en la carpeta y no se descargó nada.

Para repetirlo, desde esta carpeta con `../../turno.sh` delante: `prueba.py c` (casos), `t` (teoremas), `x` (examen) y `resumen.py`. Salidas: [casos.txt](casos.txt), [teoremas.txt](teoremas.txt), [examen.txt](examen.txt), [resumen.txt](resumen.txt).
